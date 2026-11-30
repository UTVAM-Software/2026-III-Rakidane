/**
 * nosotros.js
 * Interactividad y animaciones de la página Nosotros
 */
document.addEventListener('DOMContentLoaded', () => {
    // 1. Inicializar tooltips de Bootstrap en los nodos del Hero
    const tooltipTriggerList = document.querySelectorAll('[data-bs-toggle="tooltip"]');
    tooltipTriggerList.forEach(el => new bootstrap.Tooltip(el));

    // 2. Animación de contadores numéricos en "Impacto verificado por IA" (Sección 4)
    const aboutCounters = document.querySelectorAll('.rk-about-counter');
    const speed = 140;

    const animateAboutCounters = (entries, observer) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                const counter = entry.target;
                const target = +counter.getAttribute('data-target');
                const suffix = counter.getAttribute('data-suffix') || '';
                let count = 0;
                const inc = Math.max(1, Math.ceil(target / speed));

                const updateCount = () => {
                    count += inc;
                    if (count < target) {
                        counter.innerText = count + suffix;
                        requestAnimationFrame(updateCount);
                    } else {
                        counter.innerText = target + suffix;
                    }
                };

                updateCount();
                observer.unobserve(counter);
            }
        });
    };

    const aboutObserver = new IntersectionObserver(animateAboutCounters, {
        threshold: 0.4
    });

    aboutCounters.forEach(counter => aboutObserver.observe(counter));

    // 3. Validación interactiva del formulario CTA en Nosotros (Sección 5)
    const aboutForm = document.getElementById('aboutCtaForm');
    const aboutEmailInput = document.getElementById('aboutEmailInput');
    const aboutFeedbackMsg = document.getElementById('aboutFeedbackMsg');
    const aboutSubmitBtn = document.getElementById('aboutSubmitBtn');

    if (aboutForm && aboutEmailInput && aboutFeedbackMsg) {
        aboutForm.addEventListener('submit', (e) => {
            e.preventDefault();
            const email = aboutEmailInput.value.trim();
            const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

            aboutFeedbackMsg.classList.remove('d-none', 'text-warning', 'text-white');

            if (!email || !emailRegex.test(email)) {
                aboutFeedbackMsg.classList.add('text-warning');
                aboutFeedbackMsg.innerHTML = '<i class="bi bi-exclamation-triangle-fill me-1"></i> Ingresa un correo electrónico válido para continuar.';
                aboutEmailInput.focus();
                return;
            }

            aboutSubmitBtn.disabled = true;
            aboutSubmitBtn.innerHTML = '<span class="spinner-border spinner-border-sm me-1"></span> Procesando...';

            setTimeout(() => {
                aboutFeedbackMsg.classList.add('text-white');
                aboutFeedbackMsg.innerHTML = `<i class="bi bi-check-circle-fill text-amber me-1"></i> ¡Bienvenido a RakidanelA! Hemos enviado los detalles a <strong>${email}</strong>.`;
                aboutEmailInput.value = '';
                aboutSubmitBtn.disabled = false;
                aboutSubmitBtn.innerHTML = 'Comenzar Ahora <i class="bi bi-arrow-right ms-1"></i>';
            }, 800);
        });
    }
});