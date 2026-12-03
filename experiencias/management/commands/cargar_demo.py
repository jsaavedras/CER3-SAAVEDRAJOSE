from datetime import timedelta
from io import BytesIO
from pathlib import Path

from django.contrib.auth import get_user_model
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from django.utils import timezone
from django.utils.text import slugify
from PIL import Image

from experiencias.models import Categoria, Experiencia

# experiencias/demo_imagenes/ (carpeta versionada en el repositorio)
CARPETA_IMAGENES = Path(__file__).resolve().parents[2] / 'demo_imagenes'


def imagen_para(nombre, color):
    """Usa la imagen real de demo_imagenes si existe; si no, genera una de color."""
    base = slugify(nombre)
    for ruta in CARPETA_IMAGENES.glob(f'{base}.*'):
        return ruta.name, ContentFile(ruta.read_bytes())
    buf = BytesIO()
    Image.new('RGB', (800, 500), color).save(buf, 'JPEG')
    return f'{base}.jpg', ContentFile(buf.getvalue())


class Command(BaseCommand):
    help = 'Carga categorías, experiencias y clientes de demostración'

    def handle(self, *args, **opts):
        User = get_user_model()
        for u in ('cliente1', 'cliente2'):
            if not User.objects.filter(username=u).exists():
                User.objects.create_user(u, password='demo1234')

        cats = {}
        for nombre, slug in [('Aventura', 'aventura'), ('Paseos', 'paseos')]:
            cats[slug], _ = Categoria.objects.get_or_create(slug=slug, defaults={'nombre': nombre})

        ahora = timezone.now()
        datos = [  # nombre, descripción, lugar, lat, lon, días, horas, precio, cap, publicada, cats, color
            ('Trekking volcán Villarrica',
             'Vive una experiencia única en el Volcán Villarrica disfrutando de la naturaleza de este y sus cercanías en nuestra experiencia de Trekking.',
             'Pucón', -39.2823, -71.9755, 3, 6, 45000, 10, True, ['aventura', 'paseos'], 'steelblue'),
            ('Tour por cerros de Valparaíso',
             'Recorre los cerros emblemáticos de Valparaíso y sus paisajes.',
             'Valparaíso', -33.0472, -71.6127, 7, 3, 15000, 15, True, ['paseos'], 'indianred'),
            ('Valle de la Luna al atardecer',
             'Disfruta de un atardecer inolvidable en el Valle de la Luna con unas vistas majestuosas en San Pedro de Atacama.',
             'San Pedro de Atacama', -22.9087, -68.1997, 30, 3, 25000, 12, True, ['paseos'], 'peru'),
            ('Rafting en el Cajón del Maipo',
             'Atrévete a recorrer los ríos en Cajón del Maipo en una experiencia llena de aventura y adrenalina.',
             'San José de Maipo', -33.6411, -70.3500, -5, 4, 35000, 8, True, ['aventura', 'paseos'], 'seagreen'),
            ('Navegación Glaciar Balmaceda',
             'Navegación por los fiordos de Última Esperanza hasta el glaciar Balmaceda.',
             'Puerto Natales', -51.7236, -72.4978, 5, 8, 90000, 20, False, ['paseos'], 'slategray'),
        ]
        for nombre, desc, lugar, lat, lon, dias, horas, precio, cap, pub, cs, color in datos:
            if Experiencia.objects.filter(nombre=nombre).exists():
                continue
            exp = Experiencia(nombre=nombre, descripcion=desc, ubicacion=lugar,
                              latitud=lat, longitud=lon,
                              fecha=ahora + timedelta(days=dias), duracion_horas=horas,
                              precio_por_persona=precio, capacidad_maxima=cap, publicada=pub)
            archivo, contenido = imagen_para(nombre, color)
            exp.imagen.save(archivo, contenido, save=False)
            exp.save()
            exp.categorias.set([cats[c] for c in cs])
        self.stdout.write(self.style.SUCCESS('Datos de demostración cargados.'))