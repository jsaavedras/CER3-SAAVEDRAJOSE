# Aplicación para Agencia de turismo EZturism

Certamen N°3 · EIN082B Taller Lenguaje de Programación · Ingeniería en Informática · USM

Sitio web en Django que promociona experiencias turísticas, permite a clientes
autenticados reservar cupos, muestra el pronóstico del clima (API externa
Open-Meteo) y expone la oferta mediante una API REST pública con Django REST Framework.

## Integrante

- José Miguel Saavedra, trabajo individual.

## Requisitos

- Python 3.12 o superior
- Git

## Resumen instalación

```
cd $HOME\Desktop
git clone https://github.com/jsaavedras/CER3-SAAVEDRAJOSE.git CER3_JoseSaavedra_Prueba
cd CER3_JoseSaavedra_Prueba
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
Copy-Item .env.example .env

Generar key, debe ser reemplazada en .env:

python -c "from django.core.management.utils import get_random_secret_key as g; print('SECRET_KEY=' + g())"

comandos para manage.py:

python manage.py migrate
python manage.py cargar_demo
python manage.py createsuperuser
python manage.py test
python manage.py runserver


```

## Instalación

```bash
git clone <URL del repositorio>
cd <carpeta del repositorio>
python -m venv venv
```

Activar el entorno:

- Windows (PowerShell): `venv\Scripts\activate`
- Linux/macOS: `source venv/bin/activate`

Instalar dependencias:

```bash
pip install -r requirements.txt
```

## Configuración

Copiar la plantilla de variables de entorno y editarla:

- Windows (PowerShell): `Copy-Item .env.example .env`
- Linux/macOS: `cp .env.example .env`

Editar `.env` y reemplazar `SECRET_KEY` por una clave propia. Para generarla:

```bash
python -c "from django.core.management.utils import get_random_secret_key as g; print(g())"
```

Variables disponibles:

| Variable | Descripción | Ejemplo |
|---|---|---|
| `SECRET_KEY` | Clave secreta de Django | (clave generada) |
| `DEBUG` | Modo de desarrollo | `True` |
| `ALLOWED_HOSTS` | Hosts permitidos, separados por coma | `localhost,127.0.0.1` |

El archivo `.env` no se sube al repositorio.

## Ejecución

```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Sitio: http://127.0.0.1:8000/ · Administración: http://127.0.0.1:8000/admin/

## Datos de demostración

Las imágenes de las experiencias están en `experiencias/demo_imagenes/` y el comando las copia a `media/`.

```bash
python manage.py cargar_demo
```

Crea 2 categorías, 5 experiencias (próximas, a más de 14 días, finalizada y no
publicada) y 2 clientes de prueba:

| Usuario | Contraseña |
|---|---|
| `cliente1` | `demo1234` |
| `cliente2` | `demo1234` |

El comando se puede ejecutar varias veces sin duplicar datos. Las experiencias se
crean con fechas relativas al día de ejecución. Las cuentas de clientes también
pueden crearse desde el Admin (Usuarios), sin marcar "staff".

## Roles

- **Visitante:** consulta el catálogo y el detalle de las experiencias.
- **Cliente:** inicia sesión, reserva cupos, consulta y cancela sus reservas.
- **Administrador:** gestiona experiencias, categorías, reservas y usuarios en `/admin/`.
- **Sistema externo:** consulta la oferta mediante la API REST.

## Tests

```bash
python manage.py test
```

## API REST

API pública, sin autenticación y de solo lectura (Django REST Framework). Responde JSON.

| Endpoint | Método | Parámetros | Respuestas |
|---|---|---|---|
| `/api/experiencias/` | GET | `categoria` (slug, opcional) | 200 con la lista |
| `/api/experiencias/<id>/` | GET | n/a | 200, o 404 si no existe o no está publicada |
| Cualquiera de los anteriores | POST, PUT, PATCH, DELETE, HEAD, OPTIONS | n/a | 405 Method Not Allowed |

Solo se exponen experiencias publicadas. No se exponen reservas ni datos de clientes.

Ejemplos:

```bash
curl -i http://127.0.0.1:8000/api/experiencias/
curl -i "http://127.0.0.1:8000/api/experiencias/?categoria=aventura"
curl -i http://127.0.0.1:8000/api/experiencias/1/
```

(En PowerShell usar `curl.exe`.)

Ejemplo de respuesta de `GET /api/experiencias/1/` (200 OK):

```json
{
  "id": 1,
  "nombre": "Trekking volcán Villarrica",
  "descripcion": "Experiencia guiada en Pucón.",
  "ubicacion": "Pucón",
  "latitud": "-39.282300",
  "longitud": "-71.975500",
  "imagen": "http://127.0.0.1:8000/media/experiencias/trekking-volcan-villarrica.jpg",
  "fecha": "2026-12-05T09:00:00-03:00",
  "duracion_horas": "6.0",
  "precio_por_persona": 45000,
  "capacidad_maxima": 10,
  "cupos_disponibles": 10,
  "categorias": [
    {"id": 1, "nombre": "Aventura", "slug": "aventura"},
    {"id": 2, "nombre": "Paseos", "slug": "paseos"}
  ]
}
```

Ejemplo de error (404 Not Found): `{"detail": "No Experiencia matches the given query."}`

Notas: `latitud`, `longitud` y `duracion_horas` se entregan como texto (así serializa
DRF los decimales) e `imagen` es una URL absoluta.

## Pronóstico del clima

Se consulta la API REST de Open-Meteo (https://open-meteo.com) **desde el servidor**,
solo para experiencias programadas dentro de los próximos 14 días, según sus
coordenadas y fecha. Se muestran temperatura mínima, máxima y condición prevista.
Las respuestas se guardan en caché 30 minutos. Si el servicio no responde o no hay
datos, el sitio sigue funcionando y se indica "Pronóstico no disponible".

## Estructura

| Carpeta | Contenido |
|---|---|
| `core/` | Configuración del proyecto (`settings.py`, `urls.py`) |
| `experiencias/` | Modelos, Admin, catálogo, detalle y servicio de clima |
| `reservas/` | Reservas y sus reglas de negocio |
| `api/` | API REST con Django REST Framework |
| `templates/`, `static/` | Plantillas (herencia desde `base.html`) y estilos |
