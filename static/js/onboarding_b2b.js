document.addEventListener('DOMContentLoaded', () => {
    const searchInput = document.getElementById('searchPersonaInput');
    const filterRol = document.getElementById('filterRolSelect');
    const filterSede = document.getElementById('filterSedeSelect');
    const filterEstado = document.getElementById('filterEstadoSelect');
    const rows = Array.from(document.querySelectorAll('#tablaPersonasB2B tbody tr[data-nombre]'));
    const resumenEl = document.getElementById('paginacionResumen');
    const pageBadge = document.getElementById('currentPageBadge');

    const toastEl = document.getElementById('onboardingToast');
    const toastMsg = document.getElementById('onboardingToastMsg');
    const bsToast = toastEl ? new bootstrap.Toast(toastEl) : null;

    function notify(msg) {
        if (toastMsg && bsToast) {
            toastMsg.textContent = msg;
            bsToast.show();
        }
    }

    // 1. Subtabs: Personas | Grupos | Integraciones | Seguridad
    document.querySelectorAll('.rk-subtab-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            document.querySelectorAll('.rk-subtab-btn').forEach(b => b.classList.remove('active'));
            btn.classList.add('active');

            const targetId = btn.dataset.tab;
            const personasPanel = document.getElementById('tab-personas');
            const gruposPanel = document.getElementById('tab-grupos');

            if (targetId === 'tab-grupos') {
                personasPanel?.classList.add('d-none');
                gruposPanel?.classList.remove('d-none');
            } else {
                gruposPanel?.classList.add('d-none');
                personasPanel?.classList.remove('d-none');
                if (targetId === 'tab-integraciones' || targetId === 'tab-seguridad') {
                    document.getElementById(targetId)?.scrollIntoView({ behavior: 'smooth', block: 'center' });
                }
            }
        });
    });

    // 2. Filtro y paginación en tabla de Personas
    let currentPage = 1;
    const perPage = 5;

    function renderTable() {
        const q = (searchInput?.value || '').trim().toLowerCase();
        const rol = filterRol?.value || 'todos';
        const sede = filterSede?.value || 'todas';
        const estado = filterEstado?.value || 'todos';

        const filtered = rows.filter(tr => {
            const matchQ = !q || tr.dataset.nombre.includes(q) || tr.dataset.email.includes(q);
            const matchRol = rol === 'todos' || tr.dataset.rol === rol;
            const matchSede = sede === 'todas' || tr.dataset.sede === sede;
            const matchEstado = estado === 'todos' || tr.dataset.estado === estado;
            return matchQ && matchRol && matchSede && matchEstado;
        });

        const totalPages = Math.max(1, Math.ceil(filtered.length / perPage));
        if (currentPage > totalPages) currentPage = totalPages;

        const start = (currentPage - 1) * perPage;
        const end = start + perPage;

        rows.forEach(tr => tr.classList.add('d-none'));
        filtered.slice(start, end).forEach(tr => tr.classList.remove('d-none'));

        if (pageBadge) pageBadge.textContent = String(currentPage);
        if (resumenEl) {
            const shown = filtered.slice(start, end).length;
            resumenEl.textContent = `Mostrando ${shown} de ${filtered.length}`;
        }
    }

    [searchInput, filterRol, filterSede, filterEstado].forEach(el => {
        el?.addEventListener('input', () => { currentPage = 1; renderTable(); });
        el?.addEventListener('change', () => { currentPage = 1; renderTable(); });
    });

    document.getElementById('btnPrevPage')?.addEventListener('click', () => {
        if (currentPage > 1) { currentPage--; renderTable(); }
    });

    document.getElementById('btnNextPage')?.addEventListener('click', () => {
        currentPage++;
        renderTable();
    });

    renderTable();

    // 3. Continuar configuración (marca el siguiente paso pendiente de Onboarding)
    document.getElementById('btnContinuarOnboarding')?.addEventListener('click', () => {
        const pendingRow = document.querySelector('.rk-step-row[data-completado="0"]');
        if (!pendingRow) {
            notify('Todos los pasos de onboarding están completados.');
            return;
        }
        pendingRow.dataset.completado = '1';
        const icon = pendingRow.querySelector('.rk-step-check');
        if (icon) {
            icon.classList.remove('pending');
            icon.classList.add('done');
            icon.innerHTML = '<i class="bi bi-check2"></i>';
        }
        const status = pendingRow.querySelector('.rk-axis-label');
        if (status) {
            status.className = 'rk-axis-label text-success';
            status.textContent = 'Completo';
        }

        const total = document.querySelectorAll('.rk-step-row').length;
        const done = document.querySelectorAll('.rk-step-row[data-completado="1"]').length;
        const pct = Math.round((done / total) * 100);

        const counter = document.getElementById('onboardingCounterText');
        const bar = document.getElementById('onboardingProgressBar');
        if (counter) counter.textContent = `${done} de ${total} pasos completados`;
        if (bar) bar.style.width = `${pct}%`;

        notify(`Paso completado (${done}/${total}).`);
    });

    // 4. Acciones rápidas y modales
    document.querySelectorAll('.js-person-action').forEach(btn => {
        btn.addEventListener('click', () => notify(btn.dataset.action));
    });

    document.querySelectorAll('.js-connect-int').forEach(btn => {
        btn.addEventListener('click', () => notify(`Iniciando integración con ${btn.dataset.name}...`));
    });

    document.querySelectorAll('.js-sec-action').forEach(link => {
        link.addEventListener('click', e => {
            e.preventDefault();
            notify(link.dataset.msg);
        });
    });

    document.getElementById('btnEnviarInvitaciones')?.addEventListener('click', () => {
        notify('Invitaciones masivas enviadas correctamente.');
    });

    document.getElementById('btnConfirmarSesion')?.addEventListener('click', () => {
        notify('Sesión de despliegue agendada con éxito.');
    });
});