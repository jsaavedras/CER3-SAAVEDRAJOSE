from django.urls import path
from . import views

app_name = 'experiencias'

urlpatterns = [
    path('', views.home, name='home'),
    path('experiencias/', views.ExperienciaListView.as_view(), name='lista'),
    path('experiencias/<int:pk>/', views.ExperienciaDetailView.as_view(), name='detalle'),
]