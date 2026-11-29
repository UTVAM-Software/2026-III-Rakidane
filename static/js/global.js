/**
 * global.js
 * Funcionalidades globales de interfaz para RakidanelA
 */
document.addEventListener('DOMContentLoaded', () => {
    const navbar = document.getElementById('mainNavbar');

    // Efecto de sombra y opacidad en el Navbar al hacer scroll
    window.addEventListener('scroll', () => {
        if (window.scrollY > 30) {
            navbar.classList.add('scrolled');
        } else {
            navbar.classList.remove('scrolled');
        }
    });
});