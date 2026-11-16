"""
Vistas de la API.

El endpoint principal es POST /api/alertas/. Hace tres cosas:
  1. Valida el JSON que llega de la app.
  2. Busca (o crea) el acceso vascular según el código del QR.
  3. Guarda la alerta, sin duplicarla si ya existía (idempotencia).

La idempotencia es clave: la app reintenta el envío cada minuto hasta recibir
confirmación. Si una alerta ya se guardó, el servidor responde 200 con los
mismos datos en vez de crear un duplicado.
"""
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .models import AccesoVascular, Alerta, tipo_desde_codigo
from .serializers import AlertaEntradaSerializer, AlertaRespuestaSerializer


@api_view(['GET'])
def estado(request):
    """Ruta simple para comprobar que el servidor está vivo."""
    return Response({
        'servicio': 'Servidor de Accesos Vasculares',
        'estado': 'activo',
        'alertas_registradas': Alerta.objects.count(),
    })


@api_view(['GET', 'POST'])
def alertas(request):
    """GET: lista las alertas. POST: registra una alerta nueva (o la repite)."""

    if request.method == 'GET':
        consulta = Alerta.objects.select_related('acceso_vascular').all()
        datos = AlertaRespuestaSerializer(consulta, many=True).data
        return Response(datos)

    # --- POST ---------------------------------------------------------------
    entrada = AlertaEntradaSerializer(data=request.data)
    if not entrada.is_valid():
        return Response(entrada.errors, status=status.HTTP_400_BAD_REQUEST)

    datos = entrada.validated_data
    codigo_qr = datos['codigo_qr']

    # 1. Acceso vascular: se busca por el código; si es nuevo, se crea
    #    deduciendo el tipo del prefijo del QR.
    acceso, _ = AccesoVascular.objects.get_or_create(
        codigo_qr=codigo_qr,
        defaults={'tipo': tipo_desde_codigo(codigo_qr)},
    )

    # 2. Idempotencia: ¿ya existe esta misma valoración?
    alerta = Alerta.objects.filter(
        acceso_vascular=acceso,
        nivel=datos['nivel'],
        fecha_hora_atencion=datos['fecha_hora_atencion'],
    ).first()

    if alerta is not None:
        # Ya estaba: se confirma sin duplicar (200 OK).
        salida = AlertaRespuestaSerializer(alerta).data
        return Response(salida, status=status.HTTP_200_OK)

    # 3. Nueva: se crea y se confirma (201 Created).
    alerta = Alerta.objects.create(
        acceso_vascular=acceso,
        nivel=datos['nivel'],
        fecha_hora_atencion=datos['fecha_hora_atencion'],
        comentario=datos.get('comentario', ''),
    )
    salida = AlertaRespuestaSerializer(alerta).data
    return Response(salida, status=status.HTTP_201_CREATED)
