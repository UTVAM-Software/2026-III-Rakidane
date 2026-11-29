document.addEventListener('DOMContentLoaded', () => {
    const studentRows = Array.from(document.querySelectorAll('.rk-student-row'));
    const scoreInputs = [
        document.getElementById('inputC1'),
        document.getElementById('inputC2'),
        document.getElementById('inputC3'),
        document.getElementById('inputC4')
    ].filter(Boolean);
    const totalScoreDisplay = document.getElementById('totalScoreDisplay');
    const toastEl = document.getElementById('gradingToast');
    const toastText = document.getElementById('gradingToastText');
    const bsToast = toastEl ? new bootstrap.Toast(toastEl) : null;

    let currentPage = 1;

    function showNotice(msg) {
        if (toastText && bsToast) {
            toastText.textContent = msg;
            bsToast.show();
        }
    }

    // 1. Recalcular puntaje total al editar criterios de rúbrica
    function recalculateTotal() {
        let sum = 0;
        scoreInputs.forEach(inp => {
            const max = Number(inp.max) || 100;
            let val = Math.max(0, Math.min(max, Number(inp.value) || 0));
            inp.value = val;
            sum += val;
        });
        if (totalScoreDisplay) totalScoreDisplay.textContent = sum;
        return sum;
    }

    scoreInputs.forEach(inp => inp.addEventListener('input', recalculateTotal));

    // 2. Cambiar de estudiante al hacer clic en la lista izquierda
    function selectStudentRow(row) {
        studentRows.forEach(r => {
            r.classList.remove('active');
            const av = r.querySelector('.rk-student-avatar');
            if (av) av.classList.remove('active');
        });
        row.classList.add('active');
        const activeAv = row.querySelector('.rk-student-avatar');
        if (activeAv) activeAv.classList.add('active');

        document.getElementById('docSubmissionTitle').textContent = row.dataset.tituloEntrega;
        document.getElementById('docSubmissionMeta').textContent =
            `${row.dataset.nombre} · ${row.dataset.hora} · PDF 3 páginas`;
        document.getElementById('docParagraph1').textContent = row.dataset.parrafo1;
        document.getElementById('docFormulaText').textContent = row.dataset.formula;
        document.getElementById('docEvidenceText').textContent = row.dataset.evidencia;
        document.getElementById('docParagraph2').textContent = row.dataset.parrafo2;
        document.getElementById('docAlertText').textContent = row.dataset.alerta;

        document.getElementById('inputC1').value = row.dataset.c1 || 28;
        document.getElementById('inputC2').value = row.dataset.c2 || 26;
        document.getElementById('inputC3').value = row.dataset.c3 || 22;
        document.getElementById('inputC4').value = row.dataset.c4 || 12;
        recalculateTotal();

        const conf = row.dataset.confianza || '91';
        document.getElementById('aiConfidenceBadge').textContent = `ALTA · ${conf}%`;
        document.getElementById('aiConfidenceBar').style.width = `${conf}%`;
        document.getElementById('aiSuggestedComment').value = row.dataset.comentario || '';

        currentPage = 1;
        document.getElementById('docPageIndicator').textContent = '1 / 3';
    }

    studentRows.forEach(row => {
        row.addEventListener('click', () => selectStudentRow(row));
    });

    // 3. Resaltar evidencia citada al hacer clic en "Ver evidencia citada"
    document.querySelectorAll('.js-cite-evidence').forEach(btn => {
        btn.addEventListener('click', () => {
            const target = document.getElementById(btn.dataset.target);
            if (!target) return;
            target.scrollIntoView({ behavior: 'smooth', block: 'center' });
            target.classList.add('rk-highlight-pulse');
            setTimeout(() => target.classList.remove('rk-highlight-pulse'), 1400);
        });
    });

    // 4. Paginador del visor PDF (1/3 .. 3/3) y enfocar comentario
    document.getElementById('btnPrevPage')?.addEventListener('click', () => {
        currentPage = currentPage > 1 ? currentPage - 1 : 3;
        document.getElementById('docPageIndicator').textContent = `${currentPage} / 3`;
    });
    document.getElementById('btnNextPage')?.addEventListener('click', () => {
        currentPage = currentPage < 3 ? currentPage + 1 : 1;
        document.getElementById('docPageIndicator').textContent = `${currentPage} / 3`;
    });
    document.getElementById('btnFocusComment')?.addEventListener('click', () => {
        const ta = document.getElementById('aiSuggestedComment');
        if (ta) { ta.focus(); ta.setSelectionRange(ta.value.length, ta.value.length); }
    });

    // 5. Guardar borrador / Publicar nota
    function updateActiveStudentStatus(newSlug, newLabel) {
        const activeRow = document.querySelector('.rk-student-row.active');
        if (!activeRow) return;
        const total = recalculateTotal();

        activeRow.dataset.estado = newSlug;
        activeRow.dataset.puntaje = total;
        activeRow.dataset.c1 = document.getElementById('inputC1').value;
        activeRow.dataset.c2 = document.getElementById('inputC2').value;
        activeRow.dataset.c3 = document.getElementById('inputC3').value;
        activeRow.dataset.c4 = document.getElementById('inputC4').value;
        activeRow.dataset.comentario = document.getElementById('aiSuggestedComment').value;

        const badge = activeRow.querySelector('.js-row-badge');
        if (badge) {
            badge.className = `rk-state-badge rk-state-${newSlug} js-row-badge`;
            badge.textContent = newLabel;
        }
        const scoreEl = activeRow.querySelector('.js-row-score');
        if (scoreEl) scoreEl.textContent = total;

        const reviewedCount = studentRows.filter(r => r.dataset.estado === 'revisado').length;
        const reviewedEl = document.getElementById('reviewedCount');
        if (reviewedEl) reviewedEl.textContent = reviewedCount;
    }

    document.getElementById('btnSaveDraft')?.addEventListener('click', () => {
        updateActiveStudentStatus('borrador', 'Borrador IA');
        showNotice('Borrador guardado correctamente.');
    });

    document.getElementById('btnPublishGrade')?.addEventListener('click', () => {
        updateActiveStudentStatus('revisado', 'Revisado');
        showNotice('Nota publicada y notificada al estudiante.');
    });

    // 6. Buscador y filtros de estado en lista izquierda
    const searchInput = document.getElementById('studentFilterInput');
    let activeEstado = 'all';

    function filterStudents() {
        const q = (searchInput?.value || '').trim().toLowerCase();
        studentRows.forEach(row => {
            const matchText = !q || (row.dataset.nombre || '').toLowerCase().includes(q);
            const matchEstado = activeEstado === 'all' || row.dataset.estado === activeEstado;
            row.classList.toggle('d-none', !(matchText && matchEstado));
        });
    }

    searchInput?.addEventListener('input', filterStudents);

    document.querySelectorAll('.js-filter-estado').forEach(btn => {
        btn.addEventListener('click', () => {
            activeEstado = btn.dataset.estado;
            document.getElementById('labelEstadoFiltro').textContent = btn.textContent.trim();
            filterStudents();
        });
    });
});