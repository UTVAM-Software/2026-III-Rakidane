document.addEventListener('DOMContentLoaded', () => {
    // 1. CAMBIO ENTRE PESTAÑAS (Novedades | Trabajo | Analítica | Compañeros)
    const tabButtons = document.querySelectorAll('.rk-course-tab');
    const tabPanels = document.querySelectorAll('.rk-tab-panel');

    function activateTab(tabName) {
        tabButtons.forEach(btn => {
            btn.classList.toggle('active', btn.dataset.tab === tabName);
        });
        tabPanels.forEach(panel => {
            panel.classList.toggle('d-none', panel.id !== `panel-${tabName}`);
        });
    }

    tabButtons.forEach(btn => {
        btn.addEventListener('click', () => activateTab(btn.dataset.tab));
    });

    document.querySelectorAll('[data-switch-tab]').forEach(link => {
        link.addEventListener('click', (e) => {
            e.preventDefault();
            activateTab(link.dataset.switchTab);
        });
    });

    // 2. PUBLICAR NUEVO COMENTARIO EN EL TABLÓN EN TIEMPO REAL
    const newPostForm = document.getElementById('newPostForm');
    const newPostInput = document.getElementById('newPostInput');
    const postsContainer = document.getElementById('coursePostsContainer');
    const emptyFeedState = document.getElementById('emptyFeedState');

    if (newPostForm && newPostInput && postsContainer) {
        newPostForm.addEventListener('submit', (e) => {
            e.preventDefault();
            const text = newPostInput.value.trim();
            if (!text) return;

            if (emptyFeedState) emptyFeedState.remove();

            const user = window.RK_CURRENT_USER || { nombre: 'Estudiante', iniciales: 'ES' };
            const card = document.createElement('article');
            card.className = 'rk-white-card p-4 rk-post-card';
            card.dataset.postSearch = `${text.toLowerCase()} ${user.nombre.toLowerCase()}`;

            card.innerHTML = `
                <div class="d-flex justify-content-between align-items-start mb-3">
                    <div class="d-flex align-items-center gap-3">
                        <div class="rk-avatar-circle">${user.iniciales}</div>
                        <div>
                            <div class="small fw-bold text-dark">
                                ${user.nombre} <span class="fw-normal text-secondary">&bull; Estudiante</span>
                            </div>
                            <div class="x-small text-secondary">Justo ahora</div>
                        </div>
                    </div>
                </div>
                <p class="small text-dark opacity-75 mb-3">${escapeHtml(text)}</p>
                <div class="pt-2 border-top">
                    <div class="replies-list d-flex flex-column gap-2 mb-2"></div>
                    <form class="d-flex align-items-center gap-2 reply-post-form">
                        <div class="rk-avatar-circle" style="width: 28px; height: 28px; font-size: 0.68rem;">${user.iniciales}</div>
                        <input type="text" class="form-control form-control-sm rk-pill-input" placeholder="Añade un comentario...">
                        <button type="submit" class="btn btn-sm btn-light text-cobalt"><i class="bi bi-send"></i></button>
                    </form>
                </div>
            `;

            postsContainer.prepend(card);
            bindReplyForm(card.querySelector('.reply-post-form'));
            newPostInput.value = '';
        });
    }

    // 3. RESPUESTAS DENTRO DE CADA PUBLICACIÓN
    function bindReplyForm(form) {
        if (!form) return;
        form.addEventListener('submit', (e) => {
            e.preventDefault();
            const input = form.querySelector('input');
            const val = input.value.trim();
            if (!val) return;

            const user = window.RK_CURRENT_USER || { nombre: 'Estudiante', iniciales: 'ES' };
            const repliesList = form.parentElement.querySelector('.replies-list');
            const replyEl = document.createElement('div');
            replyEl.className = 'bg-light p-2 px-3 rounded-3 x-small';
            replyEl.innerHTML = `<strong>${user.nombre}:</strong> ${escapeHtml(val)}`;
            repliesList.appendChild(replyEl);
            input.value = '';
        });
    }

    document.querySelectorAll('.reply-post-form').forEach(bindReplyForm);

    // 4. BUSCADOR EN VIVO DENTRO DEL CURSO
    const searchInput = document.getElementById('courseFeedSearch');
    if (searchInput) {
        searchInput.addEventListener('input', () => {
            const q = searchInput.value.trim().toLowerCase();
            document.querySelectorAll('.rk-post-card').forEach(card => {
                const hay = card.dataset.postSearch || '';
                card.classList.toggle('d-none', q && !hay.includes(q));
            });
        });
    }

    function escapeHtml(str) {
        const div = document.createElement('div');
        div.textContent = str;
        return div.innerHTML;
    }
});