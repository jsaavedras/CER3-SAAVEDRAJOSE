from django.shortcuts import render

# Create your views here.

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect
from django.views.decorators.http import require_POST
from django.views.generic import ListView

from experiencias.models import Experiencia
from .forms import ReservaForm
from .models import Reserva


@login_required
@require_POST
def reservar(request, pk):
    with transaction.atomic():
        exp = get_object_or_404(Experiencia.objects.select_for_update(),
                                pk=pk, publicada=True)
        form = ReservaForm(request.POST, experiencia=exp)
        if form.is_valid():
            reserva = form.save(commit=False)
            reserva.usuario = request.user
            reserva.experiencia = exp
            reserva.save()                   # aquí se calcula el total
            messages.success(request, f'Reserva confirmada. Total: ${reserva.total}.')
            return redirect('reservas:mis_reservas')

    for errores in form.errors.values():
        for error in errores:
            messages.error(request, error)
    return redirect('experiencias:detalle', pk=pk)


class MisReservasView(LoginRequiredMixin, ListView):
    template_name = 'reservas/mis_reservas.html'
    context_object_name = 'reservas'

    def get_queryset(self):
        return (Reserva.objects.filter(usuario=self.request.user)   # solo las propias
                .select_related('experiencia'))


@login_required
@require_POST
def cancelar(request, pk):
    reserva = get_object_or_404(Reserva, pk=pk, usuario=request.user)  # ajena -> 404
    if reserva.estado == Reserva.Estado.CONFIRMADA:
        reserva.cancelar()
        messages.success(request, 'Reserva cancelada. Los cupos fueron liberados.')
    else:
        messages.info(request, 'Esa reserva ya estaba cancelada.')
    return redirect('reservas:mis_reservas')