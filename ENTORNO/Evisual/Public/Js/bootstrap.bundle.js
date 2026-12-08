(function () {
    // Evitar cargar Bootstrap dos veces si ya existe
    if (window.bootstrap) {
        initBootstrapComponents();
        return;
    }

    var s = document.createElement('script');
    s.src = 'https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/js/bootstrap.bundle.min.js';
    s.crossOrigin = 'anonymous';
    s.async = false;

    s.onload = function () {
        initBootstrapComponents();
    };

    document.head.appendChild(s);

    function initBootstrapComponents() {
        // Inicializar todos los carruseles de la página
        document.querySelectorAll('.carousel').forEach(function (carouselEl) {
            new window.bootstrap.Carousel(carouselEl, {
                interval: 4000,
                ride: 'carousel',
                pause: 'hover'
            });
        });
    }
})();