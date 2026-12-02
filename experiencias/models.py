from django.db import models
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db.models import Sum
from django.utils import timezone

# Create your models here.

from datetime import timedelta


DIAS_PRONOSTICO = 14


class Categoria(models.Model):
    nombre = models.CharField(max_length=80, unique=True)
    slug = models.SlugField(max_length=90, unique=True)

    class Meta:
        ordering = ['nombre']
        verbose_name_plural = 'categorías'

    def __str__(self):
        return self.nombre


class Experiencia(models.Model):
    nombre = models.CharField(max_length=150)
    descripcion = models.TextField()
    ubicacion = models.CharField(max_length=120)
    latitud = models.DecimalField(
        max_digits=9, decimal_places=6,
        validators=[MinValueValidator(-90), MaxValueValidator(90)])
    longitud = models.DecimalField(
        max_digits=9, decimal_places=6,
        validators=[MinValueValidator(-180), MaxValueValidator(180)])
    imagen = models.ImageField(upload_to='experiencias/')
    fecha = models.DateTimeField()
    duracion_horas = models.DecimalField(max_digits=4, decimal_places=1)
    precio_por_persona = models.PositiveIntegerField()          # CLP, sin decimales
    capacidad_maxima = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    publicada = models.BooleanField(default=False)
    categorias = models.ManyToManyField(Categoria, related_name='experiencias', blank=True)

    class Meta:
        ordering = ['fecha']

    def __str__(self):
        return f'{self.nombre} ({self.fecha:%d/%m/%Y})'

    @property
    def cupos_disponibles(self):
        # 'reservas' es el related_name del FK definido en reservas.models.Reserva
        usados = (self.reservas.filter(estado='confirmada')
                  .aggregate(total=Sum('participantes'))['total'] or 0)
        return max(self.capacidad_maxima - usados, 0)

    @property
    def ya_ocurrio(self):
        return self.fecha < timezone.now()

    @property
    def es_proxima(self):
        """True si ocurre dentro de los próximos 14 días (RF06)."""
        ahora = timezone.now()
        return ahora <= self.fecha <= ahora + timedelta(days=DIAS_PRONOSTICO)