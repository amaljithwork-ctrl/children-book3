(function () {
    const root = document.querySelector('[data-capabilities]');
    if (!root) return;

    const LOTTIE_SRC = 'https://cdnjs.cloudflare.com/ajax/libs/lottie-web/5.12.2/lottie_light.min.js';

    const tabs   = Array.from(root.querySelectorAll('[role="tab"]'));
    const panels = Array.from(root.querySelectorAll('[role="tabpanel"]'));
    const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

    const anims = [];
    const loading = [];
    let current = 0;
    let inView = false;
    let libPromise = null;

    const isLottie = (i) => !!panels[i].dataset.lottie;

    function loadLib() {
        if (window.lottie) return Promise.resolve();
        if (!libPromise) {
            libPromise = new Promise((resolve, reject) => {
                const s = document.createElement('script');
                s.src = LOTTIE_SRC;
                s.async = true;
                s.onload = resolve;
                s.onerror = reject;
                document.head.appendChild(s);
            });
        }
        return libPromise;
    }

    function getAnim(i) {
        if (!isLottie(i)) return Promise.resolve(null);      // image panel: nothing to load
        if (anims[i]) return Promise.resolve(anims[i]);
        if (loading[i]) return loading[i];

        loading[i] = loadLib().then(() => new Promise((resolve) => {
            const a = lottie.loadAnimation({
                container: panels[i],
                renderer: 'svg',
                loop: true,
                autoplay: false,
                path: panels[i].dataset.lottie,
                rendererSettings: { preserveAspectRatio: 'xMidYMid meet', progressiveLoad: true }
            });
            a.addEventListener('DOMLoaded', () => { anims[i] = a; resolve(a); });
            a.addEventListener('data_failed', () => resolve(null));
        })).catch(() => null);

        return loading[i];
    }

    function play(i) {
        if (!isLottie(i)) return;
        getAnim(i).then((a) => {
            if (!a || i !== current) return;
            if (reduceMotion) { a.goToAndStop(a.totalFrames - 1, true); return; }
            if (inView) a.goToAndPlay(0, true);
        });
    }

    function setState(i, on) {
        tabs[i].classList.toggle('is-active', on);
        tabs[i].setAttribute('aria-selected', on ? 'true' : 'false');
        tabs[i].tabIndex = on ? 0 : -1;
        panels[i].classList.toggle('is-active', on);
    }

    function select(i, focusTab) {
        if (i === current) return;
        const prev = current;
        current = i;

        setState(prev, false);
        setState(i, true);

        if (anims[prev]) anims[prev].pause();
        play(i);
        if (focusTab) tabs[i].focus();
    }

    tabs.forEach((tab, i) => tab.addEventListener('click', () => select(i)));

    root.querySelector('[role="tablist"]').addEventListener('keydown', (e) => {
        const last = tabs.length - 1;
        let next = null;
        if (e.key === 'ArrowDown' || e.key === 'ArrowRight') next = current === last ? 0 : current + 1;
        else if (e.key === 'ArrowUp' || e.key === 'ArrowLeft') next = current === 0 ? last : current - 1;
        else if (e.key === 'Home') next = 0;
        else if (e.key === 'End') next = last;
        if (next === null) return;
        e.preventDefault();
        select(next, true);
    });

    // Everything below is only needed once Lottie panels exist
    const hasLottie = panels.some((_, i) => isLottie(i));
    if (!hasLottie || !('IntersectionObserver' in window)) {
        inView = true;
        play(0);
        return;
    }

    function prefetchRest() {
        if (navigator.connection && navigator.connection.saveData) return;
        const idle = window.requestIdleCallback || ((fn) => setTimeout(fn, 1500));
        idle(() => {
            panels.forEach((p, i) => {
                if (i !== 0 && isLottie(i)) fetch(p.dataset.lottie, { priority: 'low' }).catch(() => {});
            });
        });
    }

    const preload = new IntersectionObserver((entries, obs) => {
        if (!entries[0].isIntersecting) return;
        obs.disconnect();
        getAnim(0).then(() => { play(0); prefetchRest(); });
    }, { rootMargin: '300px 0px' });
    preload.observe(root);

    new IntersectionObserver((entries) => {
        inView = entries[0].isIntersecting;
        const a = anims[current];
        if (!a || reduceMotion) return;
        inView ? a.play() : a.pause();
    }, { threshold: 0.1 }).observe(root);
})();