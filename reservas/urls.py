from django.urls import path
from . import views

app_name = 'reservas'

urlpatterns = [
    path('', views.MisReservasView.as_view(), name='mis_reservas'),
    path('experiencia/<int:pk>/reservar/', views.reservar, name='crear'),
    path('<int:pk>/cancelar/', views.cancelar, name='cancelar'),
]