from django.urls import path
from . import views

urlpatterns = [
    # 1. Conversor (Página de inicio)
    path('', views.conversor_view, name='index'), 
    
    # 2. Asistencia (Corregida para manejar GET/POST)
    path('asistencia/', views.asistencia_view, name='asistencia'), 
    
    # 3. Piano Roll
    path('piano/', views.piano_view, name='piano'), 
    
    # 4. CRÍTICO: URL para Acceso Denegado (¡Faltaba!)
    path('unauthorized/', views.unauthorized_view, name='unauthorized'),
]