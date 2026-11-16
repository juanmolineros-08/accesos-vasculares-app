"""
Modelos de datos del servidor.

Dos tablas, igual que en la base de datos original del equipo:

  - AccesoVascular: el acceso físico del paciente (FAV, CVC o mixto),
    identificado por el código del QR. NO guarda datos personales del
    paciente; el vínculo QR <-> paciente lo hace el especialista en la
    historia clínica (privacidad por diseño, Ley 1581 de 2012).

  - Alerta: cada valoración que un enfermero registra con la app. Guarda
    el nivel del semáforo (VERDE / AMARILLA / ROJA), cuándo se atendió y
    un comentario. Las respuestas individuales del checklist NO se guardan
    aquí: la app solo envía el resultado (minimización de datos).
"""
from django.conf import settings
from django.db import models


def tipo_desde_codigo(codigo_qr):
    """Deduce el tipo de acceso a partir del prefijo del código del QR.

    FAV... -> Fístula/injerto ; CVC... -> Catéter ; MIX... -> Mixto.
    Es la misma lógica que usa la app para decidir qué mostrar sin internet.
    """
    codigo = (codigo_qr or '').strip().upper()
    if codigo.startswith('FAV'):
        return AccesoVascular.Tipo.FAV
    if codigo.startswith('CVC'):
        return AccesoVascular.Tipo.CVC
    if codigo.startswith('MIX'):
        return AccesoVascular.Tipo.MIX
    return AccesoVascular.Tipo.FAV  # Valor por defecto prudente.


class AccesoVascular(models.Model):
    """Un acceso vascular identificado por el código de su QR."""

    class Tipo(models.TextChoices):
        FAV = 'FAV', 'Fístula arteriovenosa o injerto (AVG)'
        CVC = 'CVC', 'Catéter venoso central'
        MIX = 'MIX', 'Mixto (FAV + CVC)'

    tipo = models.CharField(
        max_length=3, choices=Tipo.choices, default=Tipo.FAV,
    )
    codigo_qr = models.CharField(
        max_length=50, unique=True,
        help_text='Código seudónimo del QR. No contiene datos del paciente.',
    )
    ubicacion = models.CharField(max_length=120, blank=True, default='')
    activo = models.BooleanField(default=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    creado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='accesos_creados',
    )

    class Meta:
        verbose_name = 'Acceso vascular'
        verbose_name_plural = 'Accesos vasculares'
        ordering = ['-fecha_creacion']

    def __str__(self):
        return f'{self.codigo_qr} ({self.tipo})'


class Alerta(models.Model):
    """Una valoración registrada por un enfermero con la app."""

    class Nivel(models.TextChoices):
        VERDE = 'VERDE', 'Verde (sin novedad)'
        AMARILLA = 'AMARILLA', 'Amarilla (vigilar)'
        ROJA = 'ROJA', 'Roja (atención urgente)'

    acceso_vascular = models.ForeignKey(
        AccesoVascular,
        on_delete=models.CASCADE,
        related_name='alertas',
    )
    nivel = models.CharField(max_length=10, choices=Nivel.choices)
    fecha_hora_atencion = models.DateTimeField(
        help_text='Momento en que el enfermero hizo la valoración (lo envía '
                  'la app).',
    )
    fecha_recepcion = models.DateTimeField(
        auto_now_add=True,
        help_text='Momento en que el servidor recibió la alerta.',
    )
    comentario = models.TextField(blank=True, default='')

    class Meta:
        verbose_name = 'Alerta'
        verbose_name_plural = 'Alertas'
        ordering = ['-fecha_hora_atencion']
        # Evita duplicados: una misma valoración (mismo acceso, nivel y
        # momento) no se guarda dos veces aunque la app reintente el envío.
        constraints = [
            models.UniqueConstraint(
                fields=['acceso_vascular', 'nivel', 'fecha_hora_atencion'],
                name='alerta_unica_por_valoracion',
            ),
        ]

    def __str__(self):
        return f'{self.acceso_vascular.codigo_qr} - {self.nivel}'
