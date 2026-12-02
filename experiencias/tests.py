from django.test import TestCase

# Create your tests here.

from datetime import timedelta
from unittest.mock import MagicMock, patch

import requests
from django.core.cache import cache
from django.urls import reverse
from django.utils import timezone

from .models import Categoria, Experiencia
from .services import obtener_pronostico


def crear_experiencia(dias, nombre='X', publicada=True):
    return Experiencia.objects.create(
        nombre=nombre, descripcion='d', ubicacion='Pucón', latitud=-39.28,
        longitud=-71.97, imagen='x.jpg', fecha=timezone.now() + timedelta(days=dias),
        duracion_horas=2, precio_por_persona=1000, capacidad_maxima=5,
        publicada=publicada)


class ClimaTests(TestCase):
    def setUp(self):
        cache.clear()

    @patch('experiencias.services.requests.get')
    def test_fuera_de_14_dias_no_llama_a_la_api(self, get):
        self.assertIsNone(obtener_pronostico(crear_experiencia(30)))
        get.assert_not_called()

    @patch('experiencias.services.requests.get', side_effect=requests.ConnectionError)
    def test_servicio_caido(self, get):
        self.assertIsNone(obtener_pronostico(crear_experiencia(3)))

    @patch('experiencias.services.requests.get')
    def test_respuesta_correcta(self, get):
        resp = MagicMock()
        resp.json.return_value = {'daily': {
            'temperature_2m_min': [5.0], 'temperature_2m_max': [15.0], 'weather_code': [61]}}
        get.return_value = resp
        self.assertEqual(obtener_pronostico(crear_experiencia(3)),
                         {'min': 5.0, 'max': 15.0, 'condicion': 'Lluvia ligera'})


class CatalogoTests(TestCase):
    def setUp(self):
        p = patch('experiencias.views.obtener_pronostico', return_value=None)
        p.start()
        self.addCleanup(p.stop)
        cat = Categoria.objects.create(nombre='Trekking', slug='trekking')
        self.visible = crear_experiencia(5, nombre='Visible')
        self.visible.categorias.add(cat)
        self.oculta = crear_experiencia(5, nombre='Oculta', publicada=False)

    def test_lista_solo_publicadas(self):
        r = self.client.get(reverse('experiencias:lista'))
        self.assertContains(r, 'Visible')
        self.assertNotContains(r, 'Oculta')

    def test_filtro_por_categoria(self):
        r = self.client.get(reverse('experiencias:lista'), {'categoria': 'otra'})
        self.assertNotContains(r, 'Visible')

    def test_fecha_invalida_no_rompe(self):
        r = self.client.get(reverse('experiencias:lista'), {'fecha': '2026-13-45'})
        self.assertEqual(r.status_code, 200)

    def test_detalle_no_publicada_da_404(self):
        r = self.client.get(reverse('experiencias:detalle', args=[self.oculta.pk]))
        self.assertEqual(r.status_code, 404)