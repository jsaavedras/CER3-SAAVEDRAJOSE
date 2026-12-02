from django.test import TestCase

# Create your tests here.

from datetime import timedelta

from django.utils import timezone
from rest_framework.test import APITestCase

from experiencias.models import Categoria, Experiencia


class ApiTests(APITestCase):
    def setUp(self):
        cat = Categoria.objects.create(nombre='Trekking', slug='trekking')
        base = dict(descripcion='d', ubicacion='Pucón', latitud=-39.28, longitud=-71.97,
                    imagen='x.jpg', fecha=timezone.now() + timedelta(days=5),
                    duracion_horas=3, precio_por_persona=1000, capacidad_maxima=5)
        self.pub = Experiencia.objects.create(nombre='Pub', publicada=True, **base)
        self.pub.categorias.add(cat)
        self.oculta = Experiencia.objects.create(nombre='Oculta', publicada=False, **base)

    def test_listado_solo_publicadas(self):
        r = self.client.get('/api/experiencias/')
        self.assertEqual(r.status_code, 200)
        self.assertEqual([e['nombre'] for e in r.json()], ['Pub'])

    def test_filtro_categoria(self):
        self.assertEqual(len(self.client.get('/api/experiencias/?categoria=trekking').json()), 1)
        self.assertEqual(len(self.client.get('/api/experiencias/?categoria=otra').json()), 0)

    def test_detalle_y_404(self):
        self.assertEqual(self.client.get(f'/api/experiencias/{self.pub.pk}/').status_code, 200)
        self.assertEqual(self.client.get(f'/api/experiencias/{self.oculta.pk}/').status_code, 404)
        self.assertEqual(self.client.get('/api/experiencias/9999/').status_code, 404)

    def test_metodos_no_permitidos(self):
        for metodo in ('post', 'put', 'patch', 'delete', 'head', 'options'):
            r = getattr(self.client, metodo)(f'/api/experiencias/{self.pub.pk}/')
            self.assertEqual(r.status_code, 405, metodo)

    def test_no_expone_reservas(self):
        datos = self.client.get(f'/api/experiencias/{self.pub.pk}/').json()
        self.assertNotIn('reservas', datos)