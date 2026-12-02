from django.db import models

# Create your models here.

from django.conf import settings
from django.core.validators import MinValueValidator
from experiencias.models import Experiencia


class Reserva(models.Model):
    class Estado(models.TextChoices):
        CONFIRMADA = 'confirmada', 'Confirmada'
        CANCELADA = 'cancelada', 'Cancelada'

    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                                related_name='reservas')
    experiencia = models.ForeignKey(Experiencia, on_delete=models.PROTECT,
                                    related_name='reservas')
    participantes = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    total = models.PositiveIntegerField(editable=False)
    estado = models.CharField(max_length=10, choices=Estado.choices,
                              default=Estado.CONFIRMADA)
    creada = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-creada']

    def __str__(self):
        return f'{self.usuario} → {self.experiencia} ({self.participantes})'

    def save(self, *args, **kwargs):
        if self._state.adding:      # solo al crear: el total queda congelado
            self.total = self.experiencia.precio_por_persona * self.participantes
        super().save(*args, **kwargs)

    def cancelar(self):
        self.estado = self.Estado.CANCELADA
        self.save(update_fields=['estado'])