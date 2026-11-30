from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('core.urls')),  # <-- Ahora conecta Inicio y Dashboard
    path('institucion/', include('institucion.urls')),
    path('usuarios/', include('usuarios.urls')),
    path('academia/', include('academia.urls')),
    path('evaluacion/', include('evaluacion.urls')),
    path('comunicacion/', include('comunicacion.urls')),
]