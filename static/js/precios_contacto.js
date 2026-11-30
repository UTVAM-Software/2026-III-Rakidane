document.addEventListener('DOMContentLoaded', () => {
    // 1. DINAMISMO DE PRECIOS MENSUAL VS ANUAL (MXN)
    const btnMonthly = document.getElementById('btnMonthly');
    const btnAnnual = document.getElementById('btnAnnual');
    const proPriceAmount = document.getElementById('proPriceAmount');
    const proPriceCaption = document.getElementById('proPriceCaption');
    const billingSubnote = document.getElementById('billingSubnote');

    let currentBaseProPrice = 199; // Anual por defecto ($199 MXN/mes)
    let addonsTotal = 0;

    function updateSimulatorTotal() {
        const totalEl = document.getElementById('totalEstimateAmount');
        if (totalEl) {
            totalEl.textContent = `$${(currentBaseProPrice + addonsTotal).toLocaleString('es-MX')}`;
        }
    }

    function setBillingCycle(cycle) {
        if (cycle === 'annual') {
            btnAnnual.classList.add('active');
            btnMonthly.classList.remove('active');
            currentBaseProPrice = 199;
            proPriceAmount.textContent = '$199';
            proPriceCaption.textContent = 'Facturado anualmente ($2,388 MXN/año)';
            billingSubnote.innerHTML = '<i class="bi bi-stars me-1"></i> Estás ahorrando $600 MXN al año con facturación anual';
        } else {
            btnMonthly.classList.add('active');
            btnAnnual.classList.remove('active');
            currentBaseProPrice = 249;
            proPriceAmount.textContent = '$249';
            proPriceCaption.textContent = 'Facturación mensual flexible sin plazo forzoso';
            billingSubnote.innerHTML = '<i class="bi bi-info-circle me-1"></i> Cambia a plan anual y ahorra 20% ($600 MXN/año)';
        }
        updateSimulatorTotal();
    }

    if (btnMonthly && btnAnnual) {
        btnMonthly.addEventListener('click', () => setBillingCycle('monthly'));
        btnAnnual.addEventListener('click', () => setBillingCycle('annual'));
    }

    // 2. MOSTRAR / OCULTAR FILAS TÉCNICAS EN TABLA COMPARATIVA
    const toggleRowsBtn = document.getElementById('toggleAdvancedRowsBtn');
    const advancedRows = document.querySelectorAll('.rk-advanced-row');
    let rowsVisible = true;

    if (toggleRowsBtn) {
        toggleRowsBtn.addEventListener('click', () => {
            rowsVisible = !rowsVisible;
            advancedRows.forEach(row => row.classList.toggle('d-none', !rowsVisible));
            toggleRowsBtn.querySelector('span').textContent = rowsVisible
                ? 'Ocultar detalles técnicos'
                : 'Mostrar detalles técnicos';
        });
    }

    // 3. SIMULADOR INTERACTIVO DE COMPLEMENTOS IA
    const addonItems = document.querySelectorAll('.rk-addon-item');
    const addonCountBadge = document.getElementById('addonCountBadge');
    const selectedAddonsSummary = document.getElementById('selectedAddonsSummary');

    addonItems.forEach(item => {
        item.addEventListener('click', () => {
            item.classList.toggle('selected');
            const isSelected = item.classList.contains('selected');
            const label = item.querySelector('.addon-status-label');
            label.textContent = isSelected ? '✓ Seleccionado' : '+ Añadir';

            // Recalcular total
            let count = 0;
            addonsTotal = 0;
            const names = [];

            addonItems.forEach(el => {
                if (el.classList.contains('selected')) {
                    count++;
                    addonsTotal += parseInt(el.dataset.addonPrice, 10);
                    names.push(el.dataset.addonName);
                }
            });

            addonCountBadge.textContent = `${count} ${count === 1 ? 'extra' : 'extras'}`;
            selectedAddonsSummary.textContent = names.length
                ? `Incluye: ${names.join(' + ')}`
                : 'Haz clic en los paquetes de la derecha para añadirlos o quitarlos de tu simulación.';

            updateSimulatorTotal();
        });
    });

    // 4. PRE-SELECCIÓN DE PLAN DESDE TARJETAS HACIA FORMULARIO
    document.querySelectorAll('.select-plan-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            const planName = btn.dataset.planName;
            const msgField = document.getElementById('contactMessage');
            const contactSection = document.getElementById('contacto-b2b');
            if (msgField) {
                msgField.value = `Hola, me interesa activar o recibir información del ${planName} (Estimación actual: $${(currentBaseProPrice + addonsTotal).toLocaleString('es-MX')} MXN/mes).`;
            }
            if (contactSection) {
                contactSection.scrollIntoView({ behavior: 'smooth' });
            }
        });
    });

    // 5. TABS DINÁMICOS EN FORMULARIO DE CONTACTO (INSTITUCIÓN VS DOCENTE)
    const profileTabs = document.querySelectorAll('.rk-profile-tab');
    const headingEl = document.getElementById('contactFormHeading');
    const subheadingEl = document.getElementById('contactFormSubheading');
    const orgLabelEl = document.getElementById('orgFieldLabel');
    const orgInputEl = document.getElementById('contactOrg');
    const sizeLabelEl = document.getElementById('sizeFieldLabel');
    const sizeSelectEl = document.getElementById('contactSize');
    const profileHiddenInput = document.getElementById('selectedProfileInput');

    profileTabs.forEach(tab => {
        tab.addEventListener('click', () => {
            profileTabs.forEach(t => t.classList.remove('active'));
            tab.classList.add('active');

            const mode = tab.dataset.profile;
            if (mode === 'docente') {
                profileHiddenInput.value = 'Docente / Particular';
                headingEl.textContent = 'Impulsa tus clases con Inteligencia Artificial';
                subheadingEl.textContent = 'Configura tu espacio docente independiente o activa tu suscripción Pro IA.';
                orgLabelEl.textContent = 'Especialidad o Área Académica *';
                orgInputEl.placeholder = 'Ej. Ingeniería de Software / Medicina';
                sizeLabelEl.textContent = 'Alumnos por grupo';
                sizeSelectEl.innerHTML = `
                    <option value="1-30">1 a 30 alumnos</option>
                    <option value="31-100" selected>31 a 100 alumnos</option>
                    <option value="100+">Más de 100 alumnos</option>
                `;
            } else {
                profileHiddenInput.value = 'Institución / Empresa';
                headingEl.textContent = 'Cuéntanos sobre tu institución';
                subheadingEl.textContent = 'Completa los datos para agendar una demo ejecutiva y cotización a medida.';
                orgLabelEl.textContent = 'Nombre de la Institución *';
                orgInputEl.placeholder = 'Ej. Instituto Tecnológico...';
                sizeLabelEl.textContent = 'Matrícula aproximada';
                sizeSelectEl.innerHTML = `
                    <option value="1-200">1 a 200 estudiantes</option>
                    <option value="201-1000" selected>201 a 1,000 estudiantes</option>
                    <option value="1001-5000">1,001 a 5,000 estudiantes</option>
                    <option value="5000+">Más de 5,000 estudiantes</option>
                `;
            }
        });
    });

    // 6. VALIDACIÓN Y ENVÍO INTERACTIVO DEL FORMULARIO
    const contactForm = document.getElementById('dynamicContactForm');
    const contactFeedback = document.getElementById('contactFormFeedback');

    if (contactForm) {
        contactForm.addEventListener('submit', (e) => {
            e.preventDefault();
            const name = document.getElementById('contactName').value.trim();
            const email = document.getElementById('contactEmail').value.trim();
            const org = document.getElementById('contactOrg').value.trim();

            if (!name || !email || !email.includes('@') || !org) {
                contactFeedback.className = 'alert alert-danger mt-3 mb-0 py-2 px-3 small';
                contactFeedback.innerHTML = '<i class="bi bi-exclamation-triangle me-1"></i> Por favor completa tu nombre, correo válido e institución/especialidad.';
                return;
            }

            contactFeedback.className = 'alert alert-success mt-3 mb-0 py-2 px-3 small';
            contactFeedback.innerHTML = `<i class="bi bi-check-circle-fill me-1"></i> ¡Solicitud recibida, <strong>${name}</strong>! Hemos registrado tu perfil (<em>${profileHiddenInput.value}</em>) y te contactaremos a <strong>${email}</strong>.`;
            contactForm.reset();
        });
    }
});