from django.urls import path
from . import views

urlpatterns = [
    path('', views.inicio, name='inicio'),
    path('nosotros/', views.nosotros, name='nosotros'),
    path('soluciones-b2b/', views.soluciones_b2b, name='soluciones_b2b'),
    path('precios/', views.precios_contacto, name='precios_contacto'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
]