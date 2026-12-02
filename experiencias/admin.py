from django.contrib import admin

# Register your models here.

from .models import Categoria, Experiencia


@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'slug')
    search_fields = ('nombre',)
    prepopulated_fields = {'slug': ('nombre',)}   # el slug se llena solo al escribir el nombre


@admin.register(Experiencia)
class ExperienciaAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'ubicacion', 'fecha', 'precio_por_persona',
                    'capacidad_maxima', 'publicada')
    list_filter = ('publicada', 'categorias', 'fecha')
    list_editable = ('publicada',)               # publicar/despublicar desde la lista
    search_fields = ('nombre', 'ubicacion')
    filter_horizontal = ('categorias',)           # selector doble para el many-to-many
    date_hierarchy = 'fecha'