document.addEventListener('DOMContentLoaded', () => {
    const dropzone = document.getElementById('taskDropzone');
    const fileInput = document.getElementById('taskFileInput');
    const btnAddFile = document.getElementById('btnAddFile');
    const attachedFilesList = document.getElementById('attachedFilesList');
    const btnSubmitTask = document.getElementById('btnSubmitTask');
    const statusBadge = document.getElementById('submissionStatusBadge');
    const helperText = document.getElementById('submissionHelperText');

    let selectedFiles = [];
    let isSubmitted = false;

    // Abrir selector de archivos al hacer clic en Dropzone o botón "+ Añadir"
    if (dropzone && fileInput) {
        dropzone.addEventListener('click', () => {
            if (!isSubmitted) fileInput.click();
        });

        dropzone.addEventListener('dragover', (e) => {
            e.preventDefault();
            if (!isSubmitted) dropzone.classList.add('dragover');
        });

        dropzone.addEventListener('dragleave', () => {
            dropzone.classList.remove('dragover');
        });

        dropzone.addEventListener('drop', (e) => {
            e.preventDefault();
            dropzone.classList.remove('dragover');
            if (isSubmitted) return;
            if (e.dataTransfer.files.length) {
                handleFiles(e.dataTransfer.files);
            }
        });

        fileInput.addEventListener('change', () => {
            if (fileInput.files.length) {
                handleFiles(fileInput.files);
                fileInput.value = '';
            }
        });
    }

    if (btnAddFile && fileInput) {
        btnAddFile.addEventListener('click', () => {
            if (!isSubmitted) fileInput.click();
        });
    }

    function handleFiles(fileList) {
        const maxBytes = 20 * 1024 * 1024; // 20 MB
        Array.from(fileList).forEach(file => {
            if (file.size > maxBytes) {
                alert(`El archivo "${file.name}" supera el límite de 20 MB.`);
                return;
            }
            selectedFiles.push(file);
        });
        renderFiles();
    }

    function renderFiles() {
        if (!attachedFilesList) return;
        attachedFilesList.innerHTML = '';

        selectedFiles.forEach((file, idx) => {
            const sizeMB = (file.size / (1024 * 1024)).toFixed(2);
            const row = document.createElement('div');
            row.className = 'd-flex justify-content-between align-items-center p-2 px-3 rounded-3 border bg-light';
            row.innerHTML = `
                <div class="d-flex align-items-center gap-2 text-truncate">
                    <i class="bi bi-file-earmark-check text-cobalt"></i>
                    <span class="x-small fw-semibold text-dark text-truncate">${escapeHtml(file.name)}</span>
                    <span class="x-small text-secondary">(${sizeMB} MB)</span>
                </div>
                ${!isSubmitted ? `<button type="button" class="btn btn-sm p-0 text-danger" data-remove-idx="${idx}" title="Quitar archivo"><i class="bi bi-x-lg"></i></button>` : ''}
            `;
            attachedFilesList.appendChild(row);
        });

        attachedFilesList.querySelectorAll('[data-remove-idx]').forEach(btn => {
            btn.addEventListener('click', () => {
                const idx = parseInt(btn.dataset.removeIdx, 10);
                selectedFiles.splice(idx, 1);
                renderFiles();
            });
        });
    }

    // Marcar completado / Anular entrega
    if (btnSubmitTask) {
        btnSubmitTask.addEventListener('click', () => {
            isSubmitted = !isSubmitted;

            if (isSubmitted) {
                statusBadge.textContent = 'ENTREGADO';
                statusBadge.classList.remove('pending');
                statusBadge.classList.add('submitted');

                btnSubmitTask.innerHTML = '<i class="bi bi-arrow-counterclockwise me-1"></i> Anular entrega';
                btnSubmitTask.classList.remove('rk-btn-cobalt');
                btnSubmitTask.classList.add('btn-outline-secondary');

                if (btnAddFile) btnAddFile.disabled = true;
                if (dropzone) dropzone.classList.add('opacity-50');
                if (helperText) helperText.textContent = 'Entrega registrada correctamente. Puedes anularla si deseas modificarla.';
            } else {
                statusBadge.textContent = 'SIN ENTREGAR';
                statusBadge.classList.remove('submitted');
                statusBadge.classList.add('pending');

                btnSubmitTask.innerHTML = '<i class="bi bi-check2 me-1"></i> Marcar completado';
                btnSubmitTask.classList.add('rk-btn-cobalt');
                btnSubmitTask.classList.remove('btn-outline-secondary');

                if (btnAddFile) btnAddFile.disabled = false;
                if (dropzone) dropzone.classList.remove('opacity-50');
                if (helperText) helperText.textContent = 'Podrás editar tu entrega hasta la fecha límite.';
            }
            renderFiles();
        });
    }

    function escapeHtml(str) {
        const div = document.createElement('div');
        div.textContent = str;
        return div.innerHTML;
    }
});