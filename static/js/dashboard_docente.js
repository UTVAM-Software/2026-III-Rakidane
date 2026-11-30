document.addEventListener('DOMContentLoaded', () => {
    const searchInput = document.getElementById('teacherQuickSearch');
    const courseCols = document.querySelectorAll('.rk-teacher-course-col');

    if (searchInput) {
        // Atajo Cmd+K / Ctrl+K
        document.addEventListener('keydown', (e) => {
            if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') {
                e.preventDefault();
                searchInput.focus();
            }
        });

        // Filtro instantáneo de cursos impartidos
        searchInput.addEventListener('input', () => {
            const q = searchInput.value.trim().toLowerCase();
            courseCols.forEach(col => {
                const hay = col.dataset.search || '';
                col.classList.toggle('d-none', q && !hay.includes(q));
            });
        });
    }
});