import logging

import requests
from django.core.cache import cache
from django.utils import timezone

logger = logging.getLogger(__name__)

URL = 'https://api.open-meteo.com/v1/forecast'
TIMEOUT = 5          # segundos: si Open-Meteo no responde, seguimos sin clima

# Códigos WMO que entrega Open-Meteo -> texto en español
CODIGOS = {
    0: 'Despejado', 1: 'Mayormente despejado', 2: 'Parcialmente nublado', 3: 'Nublado',
    45: 'Niebla', 48: 'Niebla con escarcha',
    51: 'Llovizna ligera', 53: 'Llovizna', 55: 'Llovizna intensa',
    56: 'Llovizna helada', 57: 'Llovizna helada intensa',
    61: 'Lluvia ligera', 63: 'Lluvia', 65: 'Lluvia intensa',
    66: 'Lluvia helada', 67: 'Lluvia helada intensa',
    71: 'Nevada ligera', 73: 'Nevada', 75: 'Nevada intensa', 77: 'Granizo fino',
    80: 'Chubascos ligeros', 81: 'Chubascos', 82: 'Chubascos violentos',
    85: 'Chubascos de nieve', 86: 'Chubascos de nieve intensos',
    95: 'Tormenta', 96: 'Tormenta con granizo', 99: 'Tormenta con granizo fuerte',
}


def obtener_pronostico(experiencia):
    """Devuelve {'min', 'max', 'condicion'} o None si no hay datos.

    None significa: fuera de los 14 días, servicio caído o fecha sin información.
    """
    if not experiencia.es_proxima:
        return None                                   # no se consulta ni se muestra

    dia = timezone.localtime(experiencia.fecha).date()
    lat, lon = float(experiencia.latitud), float(experiencia.longitud)
    clave = f'clima-{lat:.4f}-{lon:.4f}-{dia.isoformat()}'

    en_cache = cache.get(clave)
    if en_cache == 'fallo':
        return None
    if en_cache:
        return en_cache

    try:
        resp = requests.get(URL, timeout=TIMEOUT, params={
            'latitude': lat,
            'longitude': lon,
            'daily': 'temperature_2m_max,temperature_2m_min,weather_code',
            'start_date': dia.isoformat(),
            'end_date': dia.isoformat(),
            'timezone': 'auto',
        })
        resp.raise_for_status()                       # 4xx/5xx -> excepción
        diario = resp.json()['daily']
        t_min = diario['temperature_2m_min'][0]
        t_max = diario['temperature_2m_max'][0]
        codigo = diario['weather_code'][0]
        if t_min is None or t_max is None:
            raise ValueError('Sin datos para la fecha')
    except (requests.RequestException, KeyError, IndexError, ValueError) as exc:
        logger.warning('Clima no disponible: %s', exc)
        cache.set(clave, 'fallo', 60)                 # no reintentar durante 1 minuto
        return None

    datos = {'min': t_min, 'max': t_max,
             'condicion': CODIGOS.get(codigo, 'Sin información')}
    cache.set(clave, datos, 60 * 30)                  # 30 minutos
    return datos