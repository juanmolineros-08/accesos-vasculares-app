"""
Panel de administración.

Permite al especialista ver, desde el navegador (/admin/), los accesos y las
alertas registradas. Aquí es donde, en la práctica, se relaciona cada código
QR con el paciente dentro de la historia clínica.
"""
from django.contrib import admin

from .models import AccesoVascular, Alerta


@admin.register(AccesoVascular)
class AccesoVascularAdmin(admin.ModelAdmin):
    list_display = ('codigo_qr', 'tipo', 'ubicacion', 'activo',
                    'fecha_creacion')
    list_filter = ('tipo', 'activo')
    search_fields = ('codigo_qr', 'ubicacion')


@admin.register(Alerta)
class AlertaAdmin(admin.ModelAdmin):
    list_display = ('acceso_vascular', 'nivel', 'fecha_hora_atencion',
                    'fecha_recepcion')
    list_filter = ('nivel', 'fecha_hora_atencion')
    search_fields = ('acceso_vascular__codigo_qr', 'comentario')
    date_hierarchy = 'fecha_hora_atencion'
