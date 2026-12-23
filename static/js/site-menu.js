(function () {
    const menu = document.getElementById('siteMenu');
    if (!menu || !window.bootstrap) return;

    const close = () => {
        const instance = window.bootstrap.Offcanvas.getInstance(menu);
        if (instance) instance.hide();
    };

    // The menu is for desktop only: if the window becomes narrower (or a tablet turns), close it
    const desktop = window.matchMedia('(min-width: 992px)');
    desktop.addEventListener('change', (event) => {
        if (!event.matches) close();
    });

    // Close after choosing a link (needed for links that stay on the same page)
    menu.addEventListener('click', (event) => {
        if (event.target.closest('a')) close();
    });
})();
