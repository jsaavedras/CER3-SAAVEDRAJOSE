from django.shortcuts import render

# Create your views here.

from rest_framework import viewsets
from experiencias.models import Experiencia
from .serializers import ExperienciaSerializer


class ExperienciaViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = ExperienciaSerializer
    http_method_names = ['get']          # cualquier otro método (incl. HEAD/OPTIONS) -> 405

    def get_queryset(self):
        qs = (Experiencia.objects.filter(publicada=True)
              .prefetch_related('categorias').order_by('fecha'))
        categoria = self.request.query_params.get('categoria')
        if self.action == 'list' and categoria:
            qs = qs.filter(categorias__slug=categoria)
        return qs