(function () {
    if (!('IntersectionObserver' in window)) return;

    // Containers whose children run infinite CSS animations
    const targets = document.querySelectorAll('.books-wrapper, .mobile-books-slider');
    if (!targets.length) return;

    // The browser reports visibility off the main thread, so this costs nothing while scrolling
    const observer = new IntersectionObserver((entries) => {
        entries.forEach((entry) => {
            entry.target.classList.toggle('is-paused', !entry.isIntersecting);
        });
    }, { rootMargin: '100px 0px' });

    targets.forEach((el) => observer.observe(el));
})();
