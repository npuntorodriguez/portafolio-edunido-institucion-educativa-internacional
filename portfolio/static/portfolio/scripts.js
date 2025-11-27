$(document).ready(function() {
    
    // =========================================================
    // --- 1. DATOS Y LÓGICA DE CONVERSIÓN/HORARIOS ---
    // =========================================================
    
    const HORARIOS = {
        'CLP': '10:00 AM', 
        'ARS': '10:00 AM', 
        'COP': '8:00 AM', 
        'ECU': '8:00 AM',
        'USD': '8:00 AM', 
        'MXN': '7:00 AM', 
        'DOM': '9:00 AM', 
        'PRI': '9:00 AM'    
    };

    const TASAS = {
        'USD': {tasa: 1, simbolo: 'USD $', moneda: 'USD'},
        'CLP': {tasa: 920, simbolo: 'CLP $', moneda: 'CLP'},
        'MXN': {tasa: 17, simbolo: 'MXN $', moneda: 'MXN'},
        'COP': {tasa: 4000, simbolo: 'COP $', moneda: 'COP'},
        'ARS': {tasa: 880, simbolo: 'ARS $', moneda: 'ARS'},
        'ECU': {tasa: 1, simbolo: 'USD $', moneda: 'USD'},  
        'PRI': {tasa: 1, simbolo: 'USD $', moneda: 'USD'},  
        'DOM': {tasa: 58, simbolo: 'DOP $', moneda: 'DOP'} 
    };
    
    // Eventos del Conversor
    $('#btn-calcular').on('click', function() {
        let totalUSD = 0;
        let radioSeleccionado = $('.clase-selector:checked'); 

        if (radioSeleccionado.length) {
            totalUSD = parseInt(radioSeleccionado.val());
        } else {
            $('#total-a-pagar').text('$0');
            $('#nota-conversion').text('Por favor, selecciona una modalidad de pago.');
            $('#total-a-pagar').removeClass('resaltado'); 
            return;
        }

        let paisSeleccionado = $('#selectorPais').val();
        let conversion = TASAS[paisSeleccionado];
        let horaLocal = HORARIOS[paisSeleccionado] || 'Consultar';

        let totalConvertido = (totalUSD * conversion.tasa).toFixed(0); 
        
        $('#total-a-pagar').text(conversion.simbolo + totalConvertido);
        $('#nota-conversion').text(`Total en ${conversion.moneda}. Hora de inicio: ${horaLocal} (Hora Local).`);
        
        $("#total-a-pagar")
            .removeClass('resaltado') 
            .hide() 
            .addClass('resaltado') 
            .fadeIn(300);
    });
    
    $(".ver-detalle").click(function() {
        let targetId = $(this).data("detalle"); 
        $(targetId).slideToggle(300); 
        
        let nuevoTexto = ($(this).text() === 'Ver Detalle') ? 'Ocultar Detalle' : 'Ver Detalle';
        $(this).text(nuevoTexto);
    });


    // =========================================================
    // --- 2. LÓGICA DEL SISTEMA DE ASISTENCIA (FINAL) ---
    // =========================================================

    // Busca el JSON de estudiantes que solo existe en la página de asistencia
    const estudiantesDataScript = document.getElementById('estudiantes_data');
    
    if (estudiantesDataScript) { 
        
        const estudiantesData = JSON.parse(estudiantesDataScript.textContent);
        
        // Elementos del DOM
        const $listaEstudiantesDiv = $('#lista-estudiantes'); 
        const templateRow = document.getElementById('template-estudiante-row');
        const csrfToken = $('[name=csrfmiddlewaretoken]').val();
        
        // Evento para los selectores de Nivel y Asignatura
        $('#select-nivel, #select-asignatura').on('change', actualizarListaEstudiantes);

        /**
         * Función CRÍTICA: Filtra la lista de estudiantes por Nivel Y por Programa.
         */
        function actualizarListaEstudiantes() {
            const nivelId = $('#select-nivel').val(); 
            const asignaturaId = $('#select-asignatura').val(); 
            
            // CRÍTICO: Obtener el ID del programa usando el atributo data-programa-id 
            // que se insertó en el HTML.
            const programaIdSeleccionado = $('#select-asignatura option:selected').data('programa-id');

            $listaEstudiantesDiv.empty();
            
            if (!nivelId || !asignaturaId) {
                $listaEstudiantesDiv.html('<p class="text-center text-muted mt-3">Selecciona el Nivel y la Asignatura para ver la lista.</p>');
                return;
            }

            // CRÍTICO: Si la asignatura no tiene un programa asociado.
            if (!programaIdSeleccionado) {
                 $listaEstudiantesDiv.html('<p class="text-center text-danger mt-3">Error: La asignatura seleccionada no tiene un programa asociado. Revisa el Admin.</p>');
                 return;
            }

            let estudiantesEncontrados = 0;

            estudiantesData.forEach(estudiante => {
                const coincideNivel = estudiante.nivel_id == nivelId; // Filtro por Nivel
                
                // CRÍTICO: Filtro por el Programa (Many-to-Many). 
                // Comprueba si el ID del programa de la asignatura está en la lista de programas del estudiante.
                const coincidePrograma = estudiante.programas_ids.includes(parseInt(programaIdSeleccionado));

                if (coincideNivel && coincidePrograma) {
                    estudiantesEncontrados++;

                    // Clonar la plantilla (template)
                    const row = templateRow.content.cloneNode(true);
                    const nombreSpan = row.querySelector('.estudiante-nombre');
                    const botones = row.querySelectorAll('input[type="radio"]');

                    nombreSpan.textContent = `${estudiante.nombre} ${estudiante.apellido}`;

                    // Asignar nombres únicos (estado_ID) a los botones para el POST
                    botones.forEach(btn => {
                        const baseName = `estado_${estudiante.id}`;
                        btn.name = baseName;
                    });

                    $listaEstudiantesDiv.append(row);
                }
            });

            if (estudiantesEncontrados === 0) {
                $listaEstudiantesDiv.html('<p class="text-center text-danger mt-3">No se encontraron estudiantes en este Nivel que tomen el Programa asociado a esta Asignatura.</p>');
            }
        }
        
        // Llamar una vez al cargar la página para inicializar
        actualizarListaEstudiantes();

        // LÓGICA PARA GUARDAR ASISTENCIA (POST)
        $('#guardar-asistencia-btn').on('click', async () => {
            
            const nivelId = $('#select-nivel').val();
            const profesorId = $('#select-profesor').val(); 
            const asignaturaId = $('#select-asignatura').val(); 
            
            if (!nivelId || !profesorId || !asignaturaId) {
                alert('🔴 Por favor, selecciona Nivel, Profesor y Asignatura antes de guardar.');
                return;
            }

            const radioButtons = $listaEstudiantesDiv.find('input[type="radio"]:checked');
            
            if (radioButtons.length === 0) {
                alert('⚠️ La lista de estudiantes está vacía o no se seleccionó asistencia.');
                return;
            }

            let formData = new URLSearchParams();
            
            // 1. Añadir los datos del filtro
            formData.append('select-nivel', nivelId);
            formData.append('select-profesor', profesorId); 
            formData.append('select-asignatura', asignaturaId);

            // 2. Recopilar estados de asistencia
            radioButtons.each(function() {
                formData.append($(this).attr('name'), $(this).val());
            });

            try {
                const response = await fetch('/asistencia/', {
                    method: 'POST',
                    headers: {
                        'X-CSRFToken': csrfToken,
                        'Content-Type': 'application/x-www-form-urlencoded',
                    },
                    body: formData,
                });

                const data = await response.json();

                if (data.success) {
                    alert('✅ Asistencia guardada con éxito. ' + data.message);
                } else {
                    alert('❌ Error al guardar: ' + data.message);
                }

            } catch (error) {
                console.error('Fetch error:', error);
                alert('❌ Error de conexión con el servidor.');
            }
        });
    } // Fin del if (estudiantesDataScript)

});