from django.shortcuts import render
from django.contrib.auth.decorators import login_required

def precios_contacto(request):
    return render(request, 'core/precios_contacto.html')

def soluciones_b2b(request):
    return render(request, 'core/soluciones_b2b.html')

def nosotros(request):
    return render(request, 'core/nosotros.html')

# Nueva vista pública para la página de Inicio (Landing Page)
def inicio(request):
    return render(request, 'core/inicio.html')

# Tu vista original del dashboard (se mantiene intacta)
@login_required
def dashboard_view(request):
    return render(request, 'core/dashboard.html')