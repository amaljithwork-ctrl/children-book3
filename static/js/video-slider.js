(function () {
    const sliders = document.querySelectorAll('[data-vt-slider]');
    if (!sliders.length) return;

    const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

    sliders.forEach((slider) => {
        const track    = slider.querySelector('.vt-track');
        const controls = slider.querySelector('[data-vt-controls]');
        const prev     = slider.querySelector('[data-vt-prev]');
        const next     = slider.querySelector('[data-vt-next]');
        const cards    = track.children;
        if (!cards.length || !prev || !next) return;

        // Scroll by one card (card width + gap)
        function go(dir) {
            const gap  = parseFloat(getComputedStyle(track).columnGap) || 0;
            const step = cards[0].getBoundingClientRect().width + gap;
            track.scrollBy({ left: dir * step, behavior: reduceMotion ? 'auto' : 'smooth' });
        }
        prev.addEventListener('click', () => go(-1));
        next.addEventListener('click', () => go(1));

        if (!('IntersectionObserver' in window)) return;

        // Disable arrows at the ends. No scroll listeners: the browser reports it.
        const first = cards[0];
        const last  = cards[cards.length - 1];
        const ends = new IntersectionObserver((entries) => {
            entries.forEach((e) => {
                const full = e.intersectionRatio >= 0.99;
                if (e.target === first) prev.disabled = full;
                if (e.target === last)  next.disabled = full;
            });
        }, { root: track, threshold: [0, 0.99, 1] });
        ends.observe(first);
        ends.observe(last);

        // Show arrows only when the cards actually overflow
        if ('ResizeObserver' in window) {
            new ResizeObserver(() => {
                controls.hidden = track.scrollWidth <= track.clientWidth + 1;
            }).observe(track);
        }
    });
})();