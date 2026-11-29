document.addEventListener('DOMContentLoaded', () => {
    const filterSede = document.getElementById('filterSede');
    const filterNivel = document.getElementById('filterNivel');
    const filterCurso = document.getElementById('filterCurso');
    const filterDocente = document.getElementById('filterDocente');
    const filterPeriodo = document.getElementById('filterPeriodo');
    const btnLimpiar = document.getElementById('btnLimpiarFiltros');
    const countText = document.getElementById('tablaCoincidenciasText');
    const tableRows = Array.from(document.querySelectorAll('#tablaAnaliticaCursos tbody tr[data-curso]'));

    const toastEl = document.getElementById('analiticaToast');
    const toastMsg = document.getElementById('analiticaToastMsg');
    const bsToast = toastEl ? new bootstrap.Toast(toastEl) : null;

    function notify(msg) {
        if (toastMsg && bsToast) {
            toastMsg.textContent = msg;
            bsToast.show();
        }
    }

    function applyFilters() {
        const sedeVal = filterSede?.value || 'todas';
        const nivelVal = filterNivel?.value || 'todos';
        const cursoVal = filterCurso?.value || 'todos';
        const docenteVal = filterDocente?.value || 'todos';

        let visibles = 0;
        tableRows.forEach(tr => {
            const matchSede = sedeVal === 'todas' || tr.dataset.sede === sedeVal;
            const matchNivel = nivelVal === 'todos' || tr.dataset.nivel === nivelVal;
            const matchCurso = cursoVal === 'todos' || tr.dataset.curso === cursoVal;
            const matchDocente = docenteVal === 'todos' || tr.dataset.docente === docenteVal;

            const show = matchSede && matchNivel && matchCurso && matchDocente;
            tr.classList.toggle('d-none', !show);
            if (show) visibles += 1;
        });

        if (countText) {
            countText.textContent = `${visibles} curso${visibles === 1 ? '' : 's'} coinciden con los filtros`;
        }
    }

    [filterSede, filterNivel, filterCurso, filterDocente, filterPeriodo].forEach(sel => {
        sel?.addEventListener('change', () => {
            applyFilters();
            notify('Filtros analíticos actualizados.');
        });
    });

    btnLimpiar?.addEventListener('click', () => {
        if (filterSede) filterSede.value = 'todas';
        if (filterNivel) filterNivel.value = 'todos';
        if (filterCurso) filterCurso.value = 'todos';
        if (filterDocente) filterDocente.value = 'todos';
        applyFilters();
        notify('Filtros restablecidos.');
    });

    // Exportar CSV real con las filas visibles
    document.getElementById('btnExportarCSV')?.addEventListener('click', () => {
        const headers = ['Curso', 'Sede', 'Docente', 'Estudiantes', 'Asistencia', 'Rendimiento', 'IA'];
        const visibleRows = tableRows.filter(tr => !tr.classList.contains('d-none'));
        const csvLines = [headers.join(',')];

        visibleRows.forEach(tr => {
            const cols = Array.from(tr.querySelectorAll('td')).map(td => `"${td.textContent.trim().replace(/"/g, '""')}"`);
            csvLines.push(cols.join(','));
        });

        const blob = new Blob(['\uFEFF' + csvLines.join('\n')], { type: 'text/csv;charset=utf-8;' });
        const url = URL.createObjectURL(blob);
        const link = document.createElement('a');
        link.href = url;
        link.download = 'analitica_institucional_rakidane.csv';
        link.click();
        URL.revokeObjectURL(url);
        notify('Archivo CSV descargado.');
    });

    // Exportar PDF (impresión limpia)
    document.getElementById('btnExportarPDF')?.addEventListener('click', () => {
        notify('Preparando vista PDF...');
        setTimeout(() => window.print(), 450);
    });

    // Compartir enlace de informe
    document.getElementById('btnCompartirInforme')?.addEventListener('click', async () => {
        try {
            await navigator.clipboard.writeText(window.location.href);
            notify('Enlace del informe copiado al portapapeles.');
        } catch {
            notify('Informe listo para compartir.');
        }
    });

    document.getElementById('btnConfigCohortes')?.addEventListener('click', () => {
        notify('Cohortes configuradas por año de ingreso (2024–2026).');
    });
});