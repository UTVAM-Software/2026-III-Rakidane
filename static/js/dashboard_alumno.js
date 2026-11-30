document.addEventListener('DOMContentLoaded', () => {
    const searchInput = document.getElementById('studentQuickSearch');
    const courseCols = document.querySelectorAll('.rk-course-col');

    // Atajo de teclado Cmd+K / Ctrl+K para enfocar el buscador
    document.addEventListener('keydown', (e) => {
        if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') {
            e.preventDefault();
            if (searchInput) searchInput.focus();
        }
    });

    // Filtrado en vivo de los cursos inscritos del alumno
    if (searchInput && courseCols.length > 0) {
        searchInput.addEventListener('input', () => {
            const q = searchInput.value.trim().toLowerCase();
            courseCols.forEach(col => {
                const text = col.dataset.search || '';
                col.classList.toggle('d-none', q && !text.includes(q));
            });
        });
    }
});