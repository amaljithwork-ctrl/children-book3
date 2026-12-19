(function () {
    const sections = document.querySelectorAll('[data-counter-section]');
    if (!sections.length) return;

    // Reduced motion or an old browser: leave the real numbers from the HTML
    const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    if (reduceMotion || !('IntersectionObserver' in window)) return;

    const DURATION = 1600; // ms
    const ease = (t) => 1 - Math.pow(1 - t, 3);   // easeOutCubic

    function animate(el) {
        const target = parseInt(el.dataset.target, 10);
        const suffix = el.dataset.suffix || '';
        if (isNaN(target)) return;

        let start = null;
        let last = -1;

        function frame(now) {
            if (start === null) start = now;
            const progress = Math.min((now - start) / DURATION, 1);
            const value = Math.round(target * ease(progress));

            if (value !== last) {              // only touch the DOM when the number changes
                el.textContent = value + suffix;
                last = value;
            }
            if (progress < 1) requestAnimationFrame(frame);
        }
        requestAnimationFrame(frame);
    }

    sections.forEach((section) => {
        const counters = section.querySelectorAll('[data-count]');
        if (!counters.length) return;

        // Show 0 until the section is reached
        counters.forEach((el) => {
            el.textContent = '0' + (el.dataset.suffix || '');
        });

        const observer = new IntersectionObserver((entries, obs) => {
            if (!entries[0].isIntersecting) return;
            counters.forEach(animate);         // start all counters together
            obs.disconnect();                  // run once, then stop observing
        }, {
            threshold: 0,
            rootMargin: '0px 0px -25% 0px'     // fires when the section top passes 75% of the screen height
        });

        observer.observe(section);
    });
})();