from django.db import models

# =========================================================
# --- 1. Modelos de Estructura Educativa (NUEVO ORDEN) ---
# =========================================================

class Nivel(models.Model):
    """Representa el Nivel o Curso académico (Ej: 3° Básico, 5° Medio)."""
    nombre = models.CharField(max_length=100)
    descripcion = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.nombre

class Programa(models.Model):
    """Representa la Agrupación de Asignaturas o Currículum (Ej: Programa en Español, Talleres)."""
    nombre = models.CharField(max_length=100)

    def __str__(self):
        return self.nombre
    
class Asignatura(models.Model):
    """Representa una asignatura específica que pertenece a un solo Programa."""
    nombre = models.CharField(max_length=100)
    
    # CRÍTICO: Una Asignatura DEBE pertenecer a un solo Programa. 
    # Usamos default=1 como valor de emergencia para pasar la migración.
    programa = models.ForeignKey(Programa, on_delete=models.CASCADE, default=1) 

    def __str__(self):
        # Muestra la asignatura y a qué programa pertenece.
        return f"{self.nombre} ({self.programa.nombre})"

class Profesor(models.Model):
    """Representa a los profesores del colegio."""
    nombre = models.CharField(max_length=100)
    apellido = models.CharField(max_length=100)
    email = models.EmailField(unique=True, blank=True, null=True)

    def __str__(self):
        return f"{self.nombre} {self.apellido}"

# =========================================================
# --- 2. Modelo Principal (Estudiante) ---
# =========================================================

class Estudiante(models.Model):
    """Representa un estudiante, relacionado con Nivel y Múltiples Programas."""
    nombre = models.CharField(max_length=100)
    apellido = models.CharField(max_length=100)
    email = models.EmailField(unique=True, blank=True, null=True)
    
    # CRÍTICO: Un estudiante pertenece a un solo Nivel (antiguo 'Curso')
    nivel = models.ForeignKey(Nivel, on_delete=models.PROTECT)
    
    # CRÍTICO: Un estudiante puede tomar varias Agrupaciones de Asignaturas (Programas)
    programas = models.ManyToManyField(Programa) 

    def __str__(self):
        return f"{self.nombre} {self.apellido}"

# =========================================================
# --- 3. Modelo de Registro (Asistencia) ---
# =========================================================

class Asistencia(models.Model):
    """Registro de la asistencia de un estudiante a una asignatura en un Nivel específico."""
    
    # Relaciones
    estudiante = models.ForeignKey(Estudiante, on_delete=models.CASCADE)
    nivel = models.ForeignKey(Nivel, on_delete=models.CASCADE) # Antiguo 'curso'
    profesor = models.ForeignKey(Profesor, on_delete=models.CASCADE)
    asignatura = models.ForeignKey(Asignatura, on_delete=models.CASCADE)
    
    # Datos de la asistencia
    fecha = models.DateField(auto_now_add=True)
    presente = models.BooleanField(default=False)
    ausente = models.BooleanField(default=False)
    justificado = models.BooleanField(default=False)

    class Meta:
        # Asegura que solo haya un registro de asistencia por estudiante, fecha y asignatura.
        unique_together = ('estudiante', 'fecha', 'asignatura')

    def __str__(self):
        estado = "P" if self.presente else "A" if self.ausente else "J"
        return f"{self.estudiante.nombre} - {self.asignatura.nombre} ({self.fecha}) [{estado}]"
        # ...existing code...
    class Asignatura(models.Model):
        """Representa una asignatura específica que pertenece a un solo Programa."""
        nombre = models.CharField(max_length=100)
        
        # CRÍTICO: Permitir NULL temporalmente para evitar fallos de migración
        programa = models.ForeignKey(Programa, on_delete=models.SET_NULL, null=True, blank=True, default=None)
    
        def __str__(self):
            # Muestra la asignatura y a qué programa pertenece.
            return f"{self.nombre} ({self.programa.nombre if self.programa else 'Sin Programa'})"
    # ...existing code...