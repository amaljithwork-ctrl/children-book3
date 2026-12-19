(function () {
    const form = document.querySelector('[data-author-filter]');
    const results = document.querySelector('[data-author-results]');
    // Without these features the filters still work as normal page loads
    if (!form || !results || !('fetch' in window) || !('AbortController' in window)) return;

    const status         = document.querySelector('[data-author-status]');
    const search         = form.querySelector('input[name="q"]');
    const specialtyInput = form.querySelector('input[name="specialty"]');
    const chips          = Array.from(document.querySelectorAll('[data-specialty]'));
    const noMotion       = window.matchMedia('(prefers-reduced-motion: reduce)');

    let controller = null;
    let typingTimer = null;

    // Clean address from the form (empty values and the default sort are left out)
    function buildUrl() {
        const params = new URLSearchParams();
        for (const [key, value] of new FormData(form)) {
            if (value === '' || (key === 'sort' && value === 'popular')) continue;
            params.append(key, value);
        }
        const query = params.toString();
        return window.location.pathname + (query ? '?' + query : '');
    }

    function markChips() {
        const current = specialtyInput ? specialtyInput.value : '';
        chips.forEach((chip) => {
            const on = current !== '' && chip.dataset.specialty === current;
            chip.classList.toggle('is-active', on);
            if (on) chip.setAttribute('aria-current', 'true');
            else chip.removeAttribute('aria-current');
        });
    }

    // Put the form back in line with a set of URL parameters (Back / Forward, Reset)
    function fillForm(params) {
        if (search) search.value = params.get('q') || '';
        form.querySelector('[name="role"]').value = params.get('role') || '';
        form.querySelector('[name="language"]').value = params.get('language') || '';
        form.querySelector('[name="sort"]').value = params.get('sort') || 'popular';
        if (specialtyInput) specialtyInput.value = params.get('specialty') || '';
        markChips();
    }

    function announce() {
        const marker = results.querySelector('[data-total]');
        if (!status || !marker) return;
        const total = Number(marker.dataset.total);
        status.textContent = total === 1 ? '1 author found' : total + ' authors found';
    }

    // Only scroll when the results are out of view
    function scrollToResults() {
        const top = results.getBoundingClientRect().top;
        if (top < 0 || top > window.innerHeight * 0.8) {
            results.scrollIntoView({ behavior: noMotion.matches ? 'auto' : 'smooth', block: 'start' });
        }
    }

    // mode: 'push' adds a history entry, 'replace' updates it (typing), 'none' leaves it (Back button)
    async function load(url, mode = 'push') {
        if (controller) controller.abort();             // a newer request replaces the older one
        const current = new AbortController();
        controller = current;

        results.classList.add('is-loading');
        results.setAttribute('aria-busy', 'true');

        try {
            const response = await fetch(url, {
                headers: { 'X-Requested-With': 'XMLHttpRequest' },
                signal: current.signal,
            });
            if (!response.ok) throw new Error('Request failed');

            results.innerHTML = await response.text();

            const here = window.location.pathname + window.location.search;
            if (mode === 'push' && url !== here) history.pushState(null, '', url);
            else if (mode === 'replace') history.replaceState(null, '', url);

            announce();
            if (mode !== 'replace') requestAnimationFrame(scrollToResults);   // typing never moves the page
        } catch (error) {
            if (error.name === 'AbortError') return;
            window.location.href = url;                  // anything unexpected: a normal page load
        } finally {
            if (controller === current) {
                results.classList.remove('is-loading');
                results.setAttribute('aria-busy', 'false');
                controller = null;
            }
        }
    }

    // Enter in the search box
    form.addEventListener('submit', (event) => {
        event.preventDefault();
        clearTimeout(typingTimer);
        load(buildUrl());
    });

    // Dropdowns apply straight away
    form.addEventListener('change', (event) => {
        if (!event.target.matches('select')) return;
        clearTimeout(typingTimer);
        load(buildUrl());
    });

    // Search as you type, after a short pause
    if (search) {
        search.addEventListener('input', () => {
            clearTimeout(typingTimer);
            typingTimer = setTimeout(() => load(buildUrl(), 'replace'), 350);
        });
    }

    // Specialty chips: click to filter, click again to clear
    chips.forEach((chip) => {
        chip.addEventListener('click', (event) => {
            event.preventDefault();
            if (!specialtyInput) return;
            specialtyInput.value = specialtyInput.value === chip.dataset.specialty ? '' : chip.dataset.specialty;
            markChips();
            load(buildUrl());
        });
    });

    // Reset All in the empty message
    document.addEventListener('click', (event) => {
        if (!event.target.closest('[data-author-reset]')) return;
        event.preventDefault();
        fillForm(new URLSearchParams());
        load(window.location.pathname);
    });

    // Previous / Next
    results.addEventListener('click', (event) => {
        const link = event.target.closest('a.cat-pager-link');
        if (!link) return;
        event.preventDefault();
        load(link.href);
    });

    // Browser Back and Forward
    window.addEventListener('popstate', () => {
        fillForm(new URLSearchParams(window.location.search));
        load(window.location.href, 'none');
    });
})();
