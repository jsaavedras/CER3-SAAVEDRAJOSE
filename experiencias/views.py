from django.shortcuts import render
from django.db.models import F, Q, Sum
from django.db.models.functions import Coalesce
from django.utils import timezone
from django.utils.dateparse import parse_date
from django.views.generic import DetailView, ListView
# Create your views here.

from datetime import timedelta

from .models import DIAS_PRONOSTICO, Categoria, Experiencia
from .services import obtener_pronostico


def home(request):
    ahora = timezone.now()
    proximas = list(
        Experiencia.objects.filter(
            publicada=True,
            fecha__gte=ahora,
            fecha__lte=ahora + timedelta(days=DIAS_PRONOSTICO),
        ).order_by('fecha')
    )
    for exp in proximas:
        exp.clima = obtener_pronostico(exp)     # atributo temporal para el template
    return render(request, 'home.html', {'proximas': proximas})


class ExperienciaListView(ListView):
    template_name = 'experiencias/lista.html'
    context_object_name = 'experiencias'

    def get_queryset(self):
        qs = Experiencia.objects.filter(publicada=True).prefetch_related('categorias')
        g = self.request.GET

        q = g.get('q', '').strip()
        if q:
            qs = qs.filter(Q(nombre__icontains=q) | Q(descripcion__icontains=q))

        if g.get('categoria'):
            qs = qs.filter(categorias__slug=g['categoria'])

        if g.get('ubicacion', '').strip():
            qs = qs.filter(ubicacion__icontains=g['ubicacion'].strip())

        try:
            fecha = parse_date(g.get('fecha', ''))   # None si viene vacío
        except ValueError:                            # formato correcto pero fecha imposible
            fecha = None
        if fecha:
            qs = qs.filter(fecha__date=fecha)

        if g.get('proximas'):
            ahora = timezone.now()
            qs = qs.filter(fecha__gte=ahora,
                           fecha__lte=ahora + timedelta(days=DIAS_PRONOSTICO))

        # annotate DESPUÉS de los filtros, para que el JOIN no distorsione la suma
        qs = qs.annotate(
            ocupados=Coalesce(
                Sum('reservas__participantes', filter=Q(reservas__estado='confirmada')), 0)
        ).annotate(libres=F('capacidad_maxima') - F('ocupados'))

        if g.get('con_cupos'):
            qs = qs.filter(libres__gt=0)

        return qs.order_by('fecha')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        experiencias = list(ctx['experiencias'])
        for exp in experiencias:
            exp.clima = obtener_pronostico(exp)
        ctx['experiencias'] = experiencias
        ctx['categorias'] = Categoria.objects.all()
        ctx['filtros'] = self.request.GET
        return ctx


class ExperienciaDetailView(DetailView):
    template_name = 'experiencias/detalle.html'
    context_object_name = 'experiencia'

    def get_queryset(self):
        # Una experiencia no publicada no está en el queryset -> 404 automático
        return Experiencia.objects.filter(publicada=True).prefetch_related('categorias')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        self.object.clima = obtener_pronostico(self.object)
        return ctx