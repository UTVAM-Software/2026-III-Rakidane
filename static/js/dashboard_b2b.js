document.addEventListener('DOMContentLoaded', () => {
    const sedeLabel = document.getElementById('selectedSedeLabel');
    const periodoLabel = document.getElementById('selectedPeriodoLabel');
    const toastEl = document.getElementById('b2bReportToast');
    const toastMsg = document.getElementById('b2bReportToastMsg');
    const bsToast = toastEl ? new bootstrap.Toast(toastEl) : null;

    function notify(message) {
        if (toastMsg && bsToast) {
            toastMsg.textContent = message;
            bsToast.show();
        }
    }

    // 1. Selector de Sede en topbar
    document.querySelectorAll('.js-select-sede').forEach(btn => {
        btn.addEventListener('click', () => {
            const val = btn.dataset.sede;
            if (sedeLabel) sedeLabel.textContent = val;
            notify(`Vista actualizada: ${val}`);
        });
    });

    // 2. Selector de Periodo en topbar
    document.querySelectorAll('.js-select-periodo').forEach(btn => {
        btn.addEventListener('click', () => {
            const val = btn.dataset.periodo;
            if (periodoLabel) periodoLabel.textContent = val;
            notify(`Periodo seleccionado: ${val}`);
        });
    });

    // 3. Botón Generar informe ejecutivo
    document.getElementById('btnGenerarInforme')?.addEventListener('click', () => {
        const sede = sedeLabel ? sedeLabel.textContent.trim() : 'Institución';
        const periodo = periodoLabel ? periodoLabel.textContent.trim() : '';
        notify(`Generando informe ejecutivo (${sede} · ${periodo})...`);
        setTimeout(() => window.print(), 650);
    });
});