"""
Rutas de la app core (se montan bajo /api/ en config/urls.py).

  GET  /api/estado/    -> comprobar que el servidor responde.
  GET  /api/alertas/   -> listar las alertas guardadas.
  POST /api/alertas/   -> registrar una alerta (lo que usa la app).
"""
from django.urls import path

from . import views

urlpatterns = [
    path('estado/', views.estado, name='estado'),
    path('alertas/', views.alertas, name='alertas'),
]
