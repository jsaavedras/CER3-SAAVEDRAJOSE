from django.contrib import admin

# Register your models here.

from .models import Reserva


@admin.register(Reserva)
class ReservaAdmin(admin.ModelAdmin):
    list_display = ('usuario', 'experiencia', 'participantes', 'total', 'estado', 'creada')
    list_filter = ('estado',)
    readonly_fields = ('total', 'creada')