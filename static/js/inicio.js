/**
 * inicio.js
 * Interactividad y animaciones de la página de Inicio
 */
document.addEventListener('DOMContentLoaded', () => {
    // 1. Animación fluida de las barras de progreso en la tarjeta del Hero
    const progressBars = document.querySelectorAll('.rk-progress .progress-bar');
    
    setTimeout(() => {
        progressBars.forEach(bar => {
            const targetWidth = bar.getAttribute('data-target');
            if (targetWidth) {
                bar.style.width = targetWidth;
            }
        });
    }, 300);

    // 2. Animación de contadores numéricos (KPIs) al entrar en pantalla
    const counters = document.querySelectorAll('.rk-counter');
    const speed = 150; // Velocidad de incremento

    const animateCounters = (entries, observer) => {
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
                observer.unobserve(counter); // Ejecutar una sola vez
            }
        });
    };

    // 3. Cronómetro interactivo "Sesión de Enfoque" (Pomodoro 25:00)
    const timerDisplay = document.getElementById('focusTimerDisplay');
    const toggleFocusBtn = document.getElementById('toggleFocusBtn');
    const focusStatusText = document.getElementById('focusStatusText');

    if (timerDisplay && toggleFocusBtn) {
        let timeLeft = 25 * 60; // 25 minutos en segundos
        let timerInterval = null;
        let isRunning = false;

        const formatTime = (seconds) => {
            const mins = Math.floor(seconds / 60).toString().padStart(2, '0');
            const secs = (seconds % 60).toString().padStart(2, '0');
            return `${mins}:${secs}`;
        };

        toggleFocusBtn.addEventListener('click', () => {
            if (!isRunning) {
                isRunning = true;
                toggleFocusBtn.innerHTML = '<i class="bi bi-pause-fill me-1"></i> Pausar Sesión';
                focusStatusText.innerText = 'En curso';
                focusStatusText.classList.replace('text-muted-blue', 'text-success');

                timerInterval = setInterval(() => {
                    if (timeLeft > 0) {
                        timeLeft--;
                        timerDisplay.innerText = formatTime(timeLeft);
                    } else {
                        clearInterval(timerInterval);
                        isRunning = false;
                        focusStatusText.innerText = '¡Completado!';
                        toggleFocusBtn.innerHTML = '<i class="bi bi-arrow-clockwise me-1"></i> Reiniciar';
                        timeLeft = 25 * 60;
                    }
                }, 1000);
            } else {
                clearInterval(timerInterval);
                isRunning = false;
                toggleFocusBtn.innerHTML = '<i class="bi bi-play-fill me-1"></i> Reanudar';
                focusStatusText.innerText = 'Pausado';
                focusStatusText.classList.replace('text-success', 'text-muted-blue');
            }
        });
    }

    // 4. Filtro interactivo de programas en la Sección 4
    const filterButtons = document.querySelectorAll('.rk-filter-btn');
    const programItems = document.querySelectorAll('.rk-program-item');

    filterButtons.forEach(btn => {
        btn.addEventListener('click', () => {
            // Actualizar estado activo del botón
            filterButtons.forEach(b => b.classList.remove('active'));
            btn.classList.add('active');

            const filterValue = btn.getAttribute('data-filter');

            programItems.forEach(item => {
                const category = item.getAttribute('data-category');
                if (filterValue === 'all' || category === filterValue) {
                    item.style.display = 'block';
                } else {
                    item.style.display = 'none';
                }
            });
        });
    });

    // 5. Efecto Spotlight (luz que sigue al cursor) y selección activa en tarjetas de roles (Sección 5)
    const roleCards = document.querySelectorAll('.rk-role-card');

    roleCards.forEach(card => {
        // Actualizar coordenadas del brillo radial según la posición del ratón
        card.addEventListener('mousemove', (e) => {
            const rect = card.getBoundingClientRect();
            const x = e.clientX - rect.left;
            const y = e.clientY - rect.top;

            card.style.setProperty('--mouse-x', `${x}px`);
            card.style.setProperty('--mouse-y', `${y}px`);
        });

        // Permitir fijar selección al hacer clic en cualquier tarjeta
        card.addEventListener('click', (e) => {
            // Evitar interferir si el usuario hizo clic directamente en el botón enlace
            if (e.target.closest('a')) return;

            roleCards.forEach(c => c.classList.remove('is-selected'));
            card.classList.add('is-selected');
        });
    });

    // 6. Validación e interactividad del formulario CTA rápido (Sección 6)
    const ctaForm = document.getElementById('ctaQuickForm');
    const ctaEmailInput = document.getElementById('ctaEmailInput');
    const ctaFeedbackMsg = document.getElementById('ctaFeedbackMsg');
    const ctaSubmitBtn = document.getElementById('ctaSubmitBtn');

    if (ctaForm && ctaEmailInput && ctaFeedbackMsg) {
        ctaForm.addEventListener('submit', (e) => {
            e.preventDefault();
            const email = ctaEmailInput.value.trim();
            const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

            ctaFeedbackMsg.classList.remove('d-none', 'text-danger', 'text-success');

            if (!email || !emailRegex.test(email)) {
                ctaFeedbackMsg.classList.add('text-danger');
                ctaFeedbackMsg.innerHTML = '<i class="bi bi-exclamation-circle me-1"></i> Por favor ingresa un correo electrónico válido.';
                ctaEmailInput.focus();
                return;
            }

            // Simulación de envío fluido hacia el flujo de registro
            ctaSubmitBtn.disabled = true;
            ctaSubmitBtn.innerHTML = '<span class="spinner-border spinner-border-sm me-1"></span> Preparando...';

            setTimeout(() => {
                ctaFeedbackMsg.classList.add('text-success');
                ctaFeedbackMsg.innerHTML = `<i class="bi bi-check-circle-fill me-1"></i> ¡Listo! Enviamos un enlace de acceso rápido a <strong>${email}</strong>.`;
                ctaEmailInput.value = '';
                ctaSubmitBtn.disabled = false;
                ctaSubmitBtn.innerHTML = '<span>Comenzar Gratis</span> <i class="bi bi-arrow-right ms-1"></i>';
            }, 800);
        });
    }

    const counterObserver = new IntersectionObserver(animateCounters, {
        threshold: 0.4
    });

    counters.forEach(counter => counterObserver.observe(counter));
});

