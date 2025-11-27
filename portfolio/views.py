# portfolio/views.py

from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse, HttpResponse
from django.contrib.auth.decorators import login_required, user_passes_test
from datetime import date, datetime
import requests
import pytz
import traceback 

# Importamos los modelos (Ajustamos Nivel, Programa, Asignatura)
from .models import Estudiante, Nivel, Asistencia, Profesor, Asignatura, Programa

# --- Funciones de Seguridad (Mantenidas) ---
def es_personal_asistencia(user):
    """Verifica si el usuario pertenece al grupo 'Personal_Asistencia'."""
    return user.groups.filter(name='Personal_Asistencia').exists()

def unauthorized_view(request):
    """Vista para mostrar el error 403 (Acceso Denegado)."""
    return render(request, 'unauthorized.html', status=403)

# --- Vistas de Proyectos (Mantenidas) ---
def conversor_view(request):
    """Vista principal que muestra el conversor de moneda (index.html)."""
    return render(request, 'index.html')

def piano_view(request):
    """Vista para el módulo Piano Roll."""
    return render(request, 'piano.html')


# --- Vista de Asistencia (Ajustada para Nivel y Programa) ---
@login_required(login_url='/login/') 
@user_passes_test(es_personal_asistencia, login_url='/unauthorized/') 
def asistencia_view(request):
    
    if request.method == 'POST':
        try:
            # 1. Recuperar datos del POST (Nivel, Profesor, Asignatura)
            nivel_id = request.POST.get('select-nivel') # Nivel
            profesor_id = request.POST.get('select-profesor') 
            asignatura_id = request.POST.get('select-asignatura') # Asignatura específica de la clase
            
            if not nivel_id or not profesor_id or not asignatura_id:
                return JsonResponse({'success': False, 'message': 'Faltan datos de Nivel, Profesor o Asignatura en la solicitud.'}, status=400)

            nivel = get_object_or_404(Nivel, pk=int(nivel_id))
            asignatura_clase = get_object_or_404(Asignatura, pk=int(asignatura_id))

            # 2. Determinar la fecha de asistencia
            tz = pytz.timezone('America/Santiago') 
            fecha_hoy = datetime.now(tz).date()

            # 3. CRÍTICO: Obtener el ID del Programa al que pertenece la Asignatura
            programa_id_clase = asignatura_clase.programa_id
            
            # 4. Procesar la asistencia de CADA estudiante
            # Filtra por el Nivel (3° Básico) y por el Programa (Programa en Español)
            estudiantes_filtrados = Estudiante.objects.filter(
                nivel_id=int(nivel_id),
                programas__id=programa_id_clase # Filtra por el Programa al que pertenece la Asignatura
            ).distinct()
            
            if not estudiantes_filtrados.exists():
                return JsonResponse({'success': False, 'message': f'Error: No se encontraron estudiantes en el Nivel ID {nivel_id} que tomen el Programa asociado a la Asignatura ID {asignatura_id}.'}, status=400)


            registros_guardados = 0

            for estudiante in estudiantes_filtrados:
                estado = request.POST.get(f'estado_{estudiante.id}') 
                
                if estado is None:
                    estado = 'P'

                es_presente = (estado == 'P')
                es_ausente = (estado == 'A')
                es_justificado = (estado == 'J')

                # Obtener registro de hoy o crear uno nuevo
                # CRÍTICO: La clave única es (estudiante, asignatura, fecha)
                asistencia, created = Asistencia.objects.get_or_create(
                    estudiante=estudiante,
                    asignatura=asignatura_clase, # Usamos la asignatura como parte de la clave única
                    fecha=fecha_hoy,
                    defaults={
                        'nivel': nivel, 
                        'profesor_id': profesor_id,
                        'presente': es_presente,
                        'ausente': es_ausente,
                        'justificado': es_justificado
                    }
                )
                
                # Si ya existía, actualizamos los valores
                if not created:
                    asistencia.presente = es_presente
                    asistencia.ausente = es_ausente
                    asistencia.justificado = es_justificado
                    asistencia.profesor_id = profesor_id
                    asistencia.nivel = nivel
                    asistencia.save()
                    
                registros_guardados += 1

            return JsonResponse({'success': True, 'message': f'Asistencia guardada exitosamente. ({registros_guardados} registros actualizados/creados)'})

        except Nivel.DoesNotExist:
             return JsonResponse({'success': False, 'message': 'El nivel seleccionado no existe.'}, status=404)
        except Exception as e:
            traceback.print_exc() 
            return JsonResponse({'success': False, 'message': f'Error FATAL del servidor: {str(e)}. Por favor, revisa la terminal.'}, status=500)
    
    # Lógica para manejar la solicitud GET (Mostrar Formulario)
    else:
        # Recuperar datos para cargar los selectores en el template
        niveles = Nivel.objects.all() # Niveles
        profesores = Profesor.objects.all()
        
        # Asignaturas: Las cargamos todas
        asignaturas = Asignatura.objects.all().select_related('programa') 
        
        # Estudiantes: Necesitamos los IDs de todos los programas a los que están suscritos
        estudiantes = Estudiante.objects.all().prefetch_related('programas').order_by('apellido', 'nombre') 

        # Crear una lista de JSON con los IDs de los programas
        estudiantes_data = []
        for e in estudiantes:
            estudiantes_data.append({
                'id': e.id,
                'nombre': e.nombre,
                'apellido': e.apellido,
                'nivel_id': e.nivel_id, # ID del Nivel (FK)
                # CRÍTICO: Lista de IDs de los Programas (ManyToManyField)
                'programas_ids': list(e.programas.values_list('id', flat=True)) 
            })

        context = {
            'niveles': niveles, # Cambiado de 'cursos' a 'niveles'
            'profesores': profesores,
            'asignaturas': asignaturas,
            'estudiantes_json': estudiantes_data,
        }
        
        return render(request, 'lista_asistencia.html', context)