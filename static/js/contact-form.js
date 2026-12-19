(function () {
    const form = document.querySelector('[data-contact-form]');
    // Without fetch the form still works as a normal page submit
    if (!form || !('fetch' in window)) return;

    const status = form.querySelector('[data-contact-status]');
    const button = form.querySelector('button[type="submit"]');

    function showStatus(text, kind) {
        status.hidden = false;
        status.textContent = text;
        status.className = 'ct-status is-' + kind;
    }

    function clearErrors() {
        form.querySelectorAll('[data-error-for]').forEach((el) => { el.textContent = ''; });
        form.querySelectorAll('.ct-input').forEach((el) => el.removeAttribute('aria-invalid'));
        status.hidden = true;
        // Remove the success or error banners the server drew on the last full page load
        document.querySelectorAll('.ct-card > .ct-status').forEach((el) => el.remove());
    }

    // Put each message under its own field; anything else becomes one general message
    function showFieldErrors(errors) {
        let general = '';
        Object.keys(errors).forEach((name) => {
            const text = errors[name].map((item) => item.message).join(' ');
            const holder = form.querySelector('[data-error-for="' + name + '"]');
            const input = form.querySelector('[name="' + name + '"]');
            if (holder) {
                holder.textContent = text;
                if (input) input.setAttribute('aria-invalid', 'true');
            } else {
                general += text + ' ';
            }
        });
        return general.trim();
    }

    form.addEventListener('submit', async (event) => {
        event.preventDefault();
        clearErrors();

        button.disabled = true;
        button.classList.add('is-busy');

        try {
            const response = await fetch(form.action, {
                method: 'POST',
                body: new FormData(form),                       // includes the CSRF token
                headers: { 'X-Requested-With': 'XMLHttpRequest' },
            });
            const data = await response.json();

            if (response.ok && data.ok) {
                form.reset();
                showStatus(data.message, 'success');
            } else if (data.errors) {
                const general = showFieldErrors(data.errors);
                showStatus(general || 'Please check the highlighted fields.', 'error');
            } else {
                showStatus(data.error || 'Something went wrong. Please try again.', 'error');
            }
        } catch (error) {
            showStatus('We could not send your message. Please check your connection and try again.', 'error');
        } finally {
            button.disabled = false;
            button.classList.remove('is-busy');
        }
    });
})();
