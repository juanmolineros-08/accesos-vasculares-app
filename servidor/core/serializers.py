"""
Serializadores: traducen entre el JSON de la app y los objetos de Python.

- AlertaEntradaSerializer: valida lo que ENVÍA la app.
- AlertaRespuestaSerializer: arma lo que el servidor RESPONDE a la app.

El contrato lo fija la app (alerta_model.dart / alerta_sync_service.dart):
envía  { codigo_qr, nivel, fecha_hora_atencion, comentario }
espera { id, codigo_qr, nivel, fecha_hora_atencion } con los mismos valores.
"""
from rest_framework import serializers

from .models import Alerta


class AlertaEntradaSerializer(serializers.Serializer):
    """Valida el cuerpo del POST que manda la app."""

    codigo_qr = serializers.CharField(max_length=50)
    nivel = serializers.ChoiceField(choices=Alerta.Nivel.choices)
    fecha_hora_atencion = serializers.DateTimeField()
    comentario = serializers.CharField(
        required=False, allow_blank=True, default='',
    )

    def validate_codigo_qr(self, valor):
        valor = valor.strip()
        if not valor:
            raise serializers.ValidationError('El código QR no puede ir vacío.')
        return valor


class AlertaRespuestaSerializer(serializers.ModelSerializer):
    """Arma la respuesta que la app usa para confirmar el envío."""

    # La app compara este campo con el código que envió, así que lo sacamos
    # del acceso vascular relacionado.
    codigo_qr = serializers.CharField(source='acceso_vascular.codigo_qr')
    tipo_acceso = serializers.CharField(source='acceso_vascular.tipo')

    class Meta:
        model = Alerta
        fields = [
            'id',
            'codigo_qr',
            'nivel',
            'fecha_hora_atencion',
            'comentario',
            'tipo_acceso',
            'fecha_recepcion',
        ]
