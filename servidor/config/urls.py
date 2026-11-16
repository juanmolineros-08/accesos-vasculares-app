"""
Rutas principales del servidor.

- /admin/  -> panel de administración de Django (para el especialista).
- /api/    -> la API REST (incluye las rutas definidas en core/urls.py).
"""
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('core.urls')),
]
