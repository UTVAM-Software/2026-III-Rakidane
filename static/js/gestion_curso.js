document.addEventListener('DOMContentLoaded', () => {
    // 1. Navegación entre pestañas (Tablón, Trabajo de clase, Personas, Analítica)
    const tabButtons = document.querySelectorAll('.rk-tab-btn');
    const tabPanes = document.querySelectorAll('.rk-tab-pane');

    function activateTab(targetId) {
        tabButtons.forEach(btn => {
            btn.classList.toggle('active', btn.dataset.tabTarget === targetId);
        });
        tabPanes.forEach(pane => {
            pane.classList.toggle('d-none', pane.id !== targetId);
            pane.classList.toggle('active', pane.id === targetId);
        });
    }

    tabButtons.forEach(btn => {
        btn.addEventListener('click', () => activateTab(btn.dataset.tabTarget));
    });

    document.querySelectorAll('[data-switch-tab]').forEach(link => {
        link.addEventListener('click', (e) => {
            e.preventDefault();
            activateTab(link.dataset.switchTab);
        });
    });

    // 2. Filtro por tipo de actividad (Tarea / Cuestionario / Material)
    let activeTipo = 'all';
    const labelTipo = document.getElementById('labelTipoFiltro');
    const activityRows = document.querySelectorAll('.rk-activity-row');

    document.querySelectorAll('.js-filter-tipo').forEach(btn => {
        btn.addEventListener('click', () => {
            activeTipo = btn.dataset.tipo;
            if (labelTipo) labelTipo.textContent = btn.textContent.trim();
            applyFilters();
        });
    });

    // 3. Filtro por unidad académica
    let activeUnidad = 'all';
    const labelUnidad = document.getElementById('labelUnidadFiltro');
    const unitCards = document.querySelectorAll('.rk-unit-card');

    document.querySelectorAll('.js-filter-unidad').forEach(btn => {
        btn.addEventListener('click', () => {
            activeUnidad = btn.dataset.unidad;
            if (labelUnidad) labelUnidad.textContent = btn.textContent.trim();
            applyFilters();
        });
    });

    // 4. Buscador rápido de contenidos (Cmd+K / Ctrl+K)
    const searchInput = document.getElementById('courseContentSearch');
    if (searchInput) {
        document.addEventListener('keydown', (e) => {
            if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') {
                e.preventDefault();
                searchInput.focus();
            }
        });
        searchInput.addEventListener('input', applyFilters);
    }

    function applyFilters() {
        const query = searchInput ? searchInput.value.trim().toLowerCase() : '';

        unitCards.forEach(card => {
            const matchUnit = activeUnidad === 'all' || card.dataset.unidadId === activeUnidad;
            card.classList.toggle('d-none', !matchUnit);
        });

        activityRows.forEach(row => {
            const matchTipo = activeTipo === 'all' || row.dataset.tipo === activeTipo;
            const matchSearch = !query || (row.dataset.search || '').includes(query);
            row.classList.toggle('d-none', !(matchTipo && matchSearch));
        });
    }
});