/**
 * catalogo.js
 * Motor interactivo de búsqueda IA, filtros combinados, ordenamiento y carrusel
 */
document.addEventListener('DOMContentLoaded', () => {
    const searchInput = document.getElementById('catalogSearchInput');
    const clearSearchBtn = document.getElementById('clearSearchBtn');
    const suggestionsBox = document.getElementById('aiSuggestionsBox');
    const suggestionItems = document.querySelectorAll('.rk-suggestion-item');
    const trendChips = document.querySelectorAll('.rk-trend-chip');

    const areaChecks = document.querySelectorAll('.rk-filter-check[data-filter-type="area"]');
    const tipoChecks = document.querySelectorAll('.rk-filter-check[data-filter-type="tipo"]');
    const modalidadRadios = document.querySelectorAll('.rk-filter-radio');
    const priceSlider = document.getElementById('priceRangeSlider');
    const priceValueLabel = document.getElementById('priceRangeValue');
    const iaVerifiedSwitch = document.getElementById('iaVerifiedSwitch');
    const sortSelect = document.getElementById('sortCatalogSelect');

    const cardsGrid = document.getElementById('catalogCardsGrid');
    const catalogItems = Array.from(document.querySelectorAll('.rk-catalog-item'));
    const resultsCountBadge = document.getElementById('resultsCountBadge');
    const emptyStateBox = document.getElementById('emptyCatalogState');

    const resetFiltersBtn = document.getElementById('resetFiltersBtn');
    const emptyResetBtn = document.getElementById('emptyResetBtn');

    // -----------------------------------------------------------------------
    // 1. BUSCADOR Y DESPLEGABLE DE SUGERENCIAS IA
    // -----------------------------------------------------------------------
    if (searchInput && suggestionsBox) {
        searchInput.addEventListener('focus', () => {
            suggestionsBox.classList.remove('d-none');
        });

        document.addEventListener('click', (e) => {
            if (!e.target.closest('.rk-search-wrapper')) {
                suggestionsBox.classList.add('d-none');
            }
        });

        searchInput.addEventListener('input', () => {
            clearSearchBtn.classList.toggle('d-none', searchInput.value.trim() === '');
            applyAllFilters();
        });

        if (clearSearchBtn) {
            clearSearchBtn.addEventListener('click', () => {
                searchInput.value = '';
                clearSearchBtn.classList.add('d-none');
                applyAllFilters();
            });
        }

        suggestionItems.forEach(item => {
            item.addEventListener('click', () => {
                const query = item.getAttribute('data-query');
                searchInput.value = query;
                clearSearchBtn.classList.remove('d-none');
                suggestionsBox.classList.add('d-none');
                applyAllFilters();
                cardsGrid.scrollIntoView({ behavior: 'smooth', block: 'start' });
            });
        });

        trendChips.forEach(chip => {
            chip.addEventListener('click', () => {
                searchInput.value = chip.getAttribute('data-trend');
                clearSearchBtn.classList.remove('d-none');
                applyAllFilters();
                cardsGrid.scrollIntoView({ behavior: 'smooth', block: 'start' });
            });
        });
    }

    // -----------------------------------------------------------------------
    // 2. MOTOR DE FILTROS COMBINADOS EN TIEMPO REAL
    // -----------------------------------------------------------------------
    function applyAllFilters() {
        const searchTerm = searchInput ? searchInput.value.trim().toLowerCase() : '';
        const selectedAreas = Array.from(areaChecks).filter(c => c.checked).map(c => c.value);
        const selectedTipos = Array.from(tipoChecks).filter(c => c.checked).map(c => c.value);
        const selectedModalidad = document.querySelector('.rk-filter-radio:checked')?.value || 'all';
        const maxPrice = priceSlider ? parseInt(priceSlider.value, 10) : 999999;
        const onlyVerified = iaVerifiedSwitch ? iaVerifiedSwitch.checked : false;

        let visibleCount = 0;

        catalogItems.forEach(item => {
            const title = item.getAttribute('data-title') || '';
            const area = item.getAttribute('data-area');
            const tipo = item.getAttribute('data-tipo');
            const modalidad = item.getAttribute('data-modalidad');
            const price = parseInt(item.getAttribute('data-price'), 10);
            const verified = item.getAttribute('data-verified') === 'true';

            const matchesSearch = !searchTerm || title.includes(searchTerm);
            const matchesArea = selectedAreas.length === 0 || selectedAreas.includes(area);
            const matchesTipo = selectedTipos.length === 0 || selectedTipos.includes(tipo);
            const matchesModalidad = selectedModalidad === 'all' || modalidad === selectedModalidad;
            const matchesPrice = price <= maxPrice;
            const matchesVerified = !onlyVerified || verified;

            if (matchesSearch && matchesArea && matchesTipo && matchesModalidad && matchesPrice && matchesVerified) {
                item.classList.remove('d-none');
                visibleCount++;
            } else {
                item.classList.add('d-none');
            }
        });

        if (resultsCountBadge) resultsCountBadge.innerText = visibleCount;
        if (emptyStateBox) emptyStateBox.classList.toggle('d-none', visibleCount > 0);
    }

    // Listeners de todos los controles del sidebar
    areaChecks.forEach(c => c.addEventListener('change', applyAllFilters));
    tipoChecks.forEach(c => c.addEventListener('change', applyAllFilters));
    modalidadRadios.forEach(r => r.addEventListener('change', applyAllFilters));
    if (iaVerifiedSwitch) iaVerifiedSwitch.addEventListener('change', applyAllFilters);

    if (priceSlider && priceValueLabel) {
        priceSlider.addEventListener('input', () => {
            const val = parseInt(priceSlider.value, 10);
            priceValueLabel.innerText = `$${val.toLocaleString('es-MX')} MXN`;
            applyAllFilters();
        });
    }

    // -----------------------------------------------------------------------
    // 3. ORDENAMIENTO DINÁMICO DE TARJETAS
    // -----------------------------------------------------------------------
    if (sortSelect && cardsGrid) {
        sortSelect.addEventListener('change', () => {
            const mode = sortSelect.value;
            const sorted = [...catalogItems].sort((a, b) => {
                const priceA = parseInt(a.getAttribute('data-price'), 10);
                const priceB = parseInt(b.getAttribute('data-price'), 10);
                const ratingA = parseFloat(a.getAttribute('data-rating'));
                const ratingB = parseFloat(b.getAttribute('data-rating'));

                if (mode === 'precio-asc') return priceA - priceB;
                if (mode === 'precio-desc') return priceB - priceA;
                if (mode === 'rating') return ratingB - ratingA;
                return 0;
            });

            sorted.forEach(el => cardsGrid.appendChild(el));
        });
    }

    // -----------------------------------------------------------------------
    // 4. BOTONES DE RESTABLECER FILTROS
    // -----------------------------------------------------------------------
    function resetAllFilters() {
        if (searchInput) searchInput.value = '';
        if (clearSearchBtn) clearSearchBtn.classList.add('d-none');
        areaChecks.forEach(c => (c.checked = false));
        tipoChecks.forEach(c => (c.checked = false));
        const allRadio = document.querySelector('.rk-filter-radio[value="all"]');
        if (allRadio) allRadio.checked = true;
        if (priceSlider) {
            priceSlider.value = 12000;
            priceValueLabel.innerText = '$12,000 MXN';
        }
        if (iaVerifiedSwitch) iaVerifiedSwitch.checked = false;
        if (sortSelect) sortSelect.value = 'relevancia';
        applyAllFilters();
    }

    if (resetFiltersBtn) resetFiltersBtn.addEventListener('click', resetAllFilters);
    if (emptyResetBtn) emptyResetBtn.addEventListener('click', resetAllFilters);

    // -----------------------------------------------------------------------
    // 5. CONTROLES DEL CARRUSEL DE RETENCIÓN IA (Sección 3)
    // -----------------------------------------------------------------------
    const retentionTrack = document.getElementById('retentionTrack');
    const retPrevBtn = document.getElementById('retPrevBtn');
    const retNextBtn = document.getElementById('retNextBtn');

    if (retentionTrack && retPrevBtn && retNextBtn) {
        retNextBtn.addEventListener('click', () => {
            retentionTrack.scrollBy({ left: 320, behavior: 'smooth' });
        });
        retPrevBtn.addEventListener('click', () => {
            retentionTrack.scrollBy({ left: -320, behavior: 'smooth' });
        });
    }
});