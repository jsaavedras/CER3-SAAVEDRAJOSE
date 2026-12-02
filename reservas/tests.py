from django.test import TestCase

# Create your tests here.
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.urls import reverse
from django.utils import timezone

from experiencias.models import Experiencia
from .models import Reserva

User = get_user_model()


class ReservaTests(TestCase):
    def setUp(self):
        self.ana = User.objects.create_user('ana', password='clave123')
        self.beto = User.objects.create_user('beto', password='clave123')
        self.exp = Experiencia.objects.create(
            nombre='Trekking', descripcion='d', ubicacion='Pucón',
            latitud=-39.28, longitud=-71.97, imagen='x.jpg',
            fecha=timezone.now() + timedelta(days=5), duracion_horas=3,
            precio_por_persona=10000, capacidad_maxima=5, publicada=True)
        self.client.login(username='ana', password='clave123')
        self.url = reverse('reservas:crear', args=[self.exp.pk])

    def test_total_y_cupos(self):
        self.client.post(self.url, {'participantes': 2})
        self.assertEqual(Reserva.objects.get().total, 20000)
        self.assertEqual(self.exp.cupos_disponibles, 3)

    def test_supera_cupos(self):
        self.client.post(self.url, {'participantes': 6})
        self.assertEqual(Reserva.objects.count(), 0)

    def test_cero_participantes(self):
        self.client.post(self.url, {'participantes': 0})
        self.assertEqual(Reserva.objects.count(), 0)

    def test_fecha_pasada(self):
        self.exp.fecha = timezone.now() - timedelta(days=1)
        self.exp.save()
        self.client.post(self.url, {'participantes': 1})
        self.assertEqual(Reserva.objects.count(), 0)

    def test_no_publicada(self):
        self.exp.publicada = False
        self.exp.save()
        resp = self.client.post(self.url, {'participantes': 1})
        self.assertEqual(resp.status_code, 404)

    def test_cancelar_libera_cupos(self):
        r = Reserva.objects.create(usuario=self.ana, experiencia=self.exp, participantes=4)
        self.assertEqual(self.exp.cupos_disponibles, 1)
        self.client.post(reverse('reservas:cancelar', args=[r.pk]))
        self.assertEqual(self.exp.cupos_disponibles, 5)

    def test_no_cancela_ajena(self):
        r = Reserva.objects.create(usuario=self.beto, experiencia=self.exp, participantes=1)
        resp = self.client.post(reverse('reservas:cancelar', args=[r.pk]))
        self.assertEqual(resp.status_code, 404)
        r.refresh_from_db()
        self.assertEqual(r.estado, 'confirmada')

    def test_requiere_login(self):
        self.client.logout()
        resp = self.client.post(self.url, {'participantes': 1})
        self.assertEqual(resp.status_code, 302)
        self.assertIn('/accounts/login/', resp.url)