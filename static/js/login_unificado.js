document.addEventListener('DOMContentLoaded', () => {
    // 1. TABS DINÁMICOS (Estudiante | Docente | B2B)
    const tabBtns = document.querySelectorAll('.rk-tab-btn');
    const roleSubtitle = document.getElementById('loginRoleSubtitle');
    const emailLabel = document.getElementById('emailFieldLabel');
    const emailInput = document.getElementById('id_username');
    const selectedRoleInput = document.getElementById('selectedRoleInput');

    const roleConfig = {
        estudiante: {
            subtitle: 'Accede a tu espacio de aprendizaje.',
            label: 'Correo o ID institucional',
            placeholder: 'nombre@colegio.edu'
        },
        docente: {
            subtitle: 'Gestiona tus grupos, rúbricas y evaluaciones con IA.',
            label: 'Correo docente o número de empleado',
            placeholder: 'docente@institucion.edu'
        },
        b2b: {
            subtitle: 'Panel ejecutivo de coordinación y analítica institucional.',
            label: 'Correo administrativo institucional',
            placeholder: 'direccion@universidad.edu'
        }
    };

    tabBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            tabBtns.forEach(b => b.classList.remove('active'));
            btn.classList.add('active');

            const role = btn.dataset.role;
            const cfg = roleConfig[role];
            if (cfg) {
                selectedRoleInput.value = role;
                roleSubtitle.textContent = cfg.subtitle;
                emailLabel.textContent = cfg.label;
                emailInput.placeholder = cfg.placeholder;
            }
        });
    });

    // 2. MOSTRAR / OCULTAR CONTRASEÑA
    const toggleBtn = document.getElementById('togglePasswordBtn');
    const passwordInput = document.getElementById('id_password');
    const toggleIcon = document.getElementById('togglePasswordIcon');

    if (toggleBtn && passwordInput) {
        toggleBtn.addEventListener('click', () => {
            const isPassword = passwordInput.type === 'password';
            passwordInput.type = isPassword ? 'text' : 'password';
            toggleIcon.className = isPassword ? 'bi bi-eye-slash' : 'bi bi-eye';
        });
    }

    // 3. FEEDBACK BOTONES SSO (Google / Microsoft)
    const ssoNotice = document.getElementById('ssoNoticeAlert');
    document.querySelectorAll('.rk-sso-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            const provider = btn.dataset.sso;
            ssoNotice.classList.remove('d-none');
            ssoNotice.innerHTML = `<i class="bi bi-info-circle me-1"></i> La autenticación federada con <strong>${provider} SSO</strong> requiere vincular tu dominio institucional. Usa tus credenciales abajo para entrar ahora.`;
        });
    });

    // 4. MODAL RECUPERACIÓN DE CONTRASEÑA
    const sendRecoveryBtn = document.getElementById('sendRecoveryBtn');
    const recoveryInput = document.getElementById('recoveryEmailInput');
    const recoveryFeedback = document.getElementById('recoveryFeedback');

    if (sendRecoveryBtn) {
        sendRecoveryBtn.addEventListener('click', () => {
            const val = recoveryInput.value.trim();
            if (!val || !val.includes('@')) {
                recoveryFeedback.className = 'small mt-2 text-danger';
                recoveryFeedback.textContent = 'Ingresa un correo electrónico válido.';
                return;
            }
            recoveryFeedback.className = 'small mt-2 text-success';
            recoveryFeedback.textContent = `Se ha enviado un enlace de recuperación a ${val}.`;
        });
    }
});