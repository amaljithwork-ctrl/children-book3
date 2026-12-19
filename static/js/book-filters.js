(function () {
    const form = document.querySelector('[data-filter-form]');
    if (!form) return;

    /* ---------- "All Categories" checkbox behaviour ---------- */
    const all = form.querySelector('input[name="category"][value="all"]');
    const others = Array.from(form.querySelectorAll('input[name="category"]:not([value="all"])'));

    form.addEventListener('change', (event) => {
        const box = event.target;
        if (!all || box.name !== 'category') return;

        if (box === all) {
            if (all.checked) others.forEach((o) => { o.checked = false; });   // "All" clears the rest
            else all.checked = true;                                         // never leave nothing selected
        } else if (box.checked) {
            all.checked = false;                                             // a specific category replaces "All"
        } else if (!others.some((o) => o.checked)) {
            all.checked = true;                                              // last one unticked: back to "All"
        }
    });

    /* ---------- Update the results without reloading the page ---------- */
    const results = document.querySelector('[data-book-results]');
    // Without these features the form still works as a normal page load
    if (!results || !('fetch' in window) || !('AbortController' in window)) return;

    const panel      = document.getElementById('filterPanel');
    const status     = document.querySelector('[data-book-status]');
    const heroInput  = document.getElementById('bookSearch');
    const searchForm = document.querySelector('.books-search');
    const isMobile   = window.matchMedia('(max-width: 991.98px)');
    const noMotion   = window.matchMedia('(prefers-reduced-motion: reduce)');

    let controller = null;
    let autoTimer = null;

    // The search text lives in a hidden field of the filter form
    function setQuery(term) {
        let input = form.querySelector('input[type="hidden"][name="q"]');
        if (!term) { if (input) input.remove(); return; }
        if (!input) {
            input = document.createElement('input');
            input.type = 'hidden';
            input.name = 'q';
            form.prepend(input);
        }
        input.value = term;
    }

    // Put the form controls back in line with a set of URL parameters
    function fillForm(params) {
        const categories = params.getAll('category').filter((c) => c !== 'all');
        form.querySelectorAll('input[name="category"]').forEach((box) => {
            box.checked = box.value === 'all' ? categories.length === 0 : categories.includes(box.value);
        });

        const ages = params.getAll('age');
        form.querySelectorAll('input[name="age"]').forEach((box) => { box.checked = ages.includes(box.value); });

        ['author', 'price_min', 'price_max'].forEach((name) => {
            const input = form.querySelector('[name="' + name + '"]');
            if (input) input.value = params.get(name) || '';
        });

        setQuery(params.get('q') || '');
        if (heroInput) heroInput.value = params.get('q') || '';
    }

    // Build a clean address from the form (empty values and "all" are left out)
    function buildUrl() {
        const params = new URLSearchParams();
        for (const [key, value] of new FormData(form)) {
            if (value === '' || (key === 'category' && value === 'all')) continue;
            params.append(key, value);
        }
        const query = params.toString();
        return window.location.pathname + (query ? '?' + query : '');
    }

    function announce() {
        const marker = results.querySelector('[data-total]');
        if (!status || !marker) return;
        const total = Number(marker.dataset.total);
        status.textContent = total === 1 ? '1 book found' : total + ' books found';
    }

    // Only scroll when the results are out of view (pager clicks, phones)
    function scrollToResults() {
        const top = results.getBoundingClientRect().top;
        if (top < 0 || top > window.innerHeight * 0.6) {
            results.scrollIntoView({ behavior: noMotion.matches ? 'auto' : 'smooth', block: 'start' });
        }
    }

    // Phones: close the filter panel so the results are visible
    function closePanelOnMobile() {
        if (!panel || !isMobile.matches || !panel.classList.contains('show')) return;
        panel.classList.remove('show');
        const toggle = document.querySelector('[data-bs-target="#filterPanel"]');
        if (toggle) {
            toggle.setAttribute('aria-expanded', 'false');
            toggle.classList.add('collapsed');
        }
    }

    async function load(url, push = true) {
        if (controller) controller.abort();            // a newer request replaces the older one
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
            if (push) history.pushState(null, '', url);   // the address updates, so links and Back still work
            announce();
            requestAnimationFrame(scrollToResults);
        } catch (error) {
            if (error.name === 'AbortError') return;
            window.location.href = url;                   // anything unexpected: a normal page load
        } finally {
            if (controller === current) {
                results.classList.remove('is-loading');
                results.setAttribute('aria-busy', 'false');
                controller = null;
            }
        }
    }

    // Apply Filter
    form.addEventListener('submit', (event) => {
        event.preventDefault();
        clearTimeout(autoTimer);
        load(buildUrl());
        closePanelOnMobile();
    });

    // Optional: add data-auto-apply to the form to filter as soon as an option changes
    if (form.hasAttribute('data-auto-apply')) {
        form.addEventListener('change', () => {
            clearTimeout(autoTimer);
            autoTimer = setTimeout(() => load(buildUrl()), 300);
        });
    }

    // Search box in the hero
    if (searchForm) {
        searchForm.addEventListener('submit', (event) => {
            event.preventDefault();
            setQuery(searchForm.querySelector('input[name="q"]').value.trim());
            load(buildUrl());
        });
    }

    // Reset All (the link in the panel and the button in the empty message)
    document.addEventListener('click', (event) => {
        if (!event.target.closest('[data-book-reset]')) return;
        event.preventDefault();
        fillForm(new URLSearchParams());
        load(window.location.pathname);
        closePanelOnMobile();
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
        load(window.location.href, false);
    });
})();