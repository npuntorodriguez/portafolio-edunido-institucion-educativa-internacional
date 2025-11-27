from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views # ⬅️ NUEVA IMPORTACIÓN

urlpatterns = [
    # 1. Admin
    path('admin/', admin.site.urls),
    
    # 2. Login de Django (Usando la vista integrada de Django)
    # Django buscará un template llamado registration/login.html por defecto.
    path('login/', auth_views.LoginView.as_view(), name='login'), # ⬅️ NUEVA RUTA
    
    # 3. Logout (Opcional, pero recomendado)
    path('logout/', auth_views.LogoutView.as_view(next_page='/'), name='logout'),

    # 4. Rutas de la aplicación 'portfolio'
    path('', include('portfolio.urls')), 
]