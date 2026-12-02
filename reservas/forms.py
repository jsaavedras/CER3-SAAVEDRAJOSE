from django import forms
from django.utils import timezone

from .models import Reserva


class ReservaForm(forms.ModelForm):
    class Meta:
        model = Reserva
        fields = ['participantes']

    def __init__(self, *args, experiencia, **kwargs):
        super().__init__(*args, **kwargs)
        self.experiencia = experiencia

    def clean(self):
        datos = super().clean()
        exp = self.experiencia
        if not exp.publicada:
            raise forms.ValidationError('La experiencia no está publicada.')
        if exp.fecha <= timezone.now():
            raise forms.ValidationError('La fecha de esta experiencia ya transcurrió.')
        n = datos.get('participantes')
        if n is not None:
            if n <= 0:
                raise forms.ValidationError('Debes indicar al menos 1 participante.')
            if n > exp.cupos_disponibles:
                raise forms.ValidationError(
                    f'Solo quedan {exp.cupos_disponibles} cupos disponibles.')
        return datos