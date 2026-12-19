(function () {
    const button = document.querySelector('[data-share]');
    if (!button) return;

    const label = button.querySelector('[data-share-label]');
    const original = label ? label.textContent : '';
    let timer = null;

    // Show a short message on the button, then put the original text back
    function flash(message) {
        if (!label) return;
        label.textContent = message;
        clearTimeout(timer);
        timer = setTimeout(() => { label.textContent = original; }, 2000);
    }

    button.addEventListener('click', async () => {
        const data = {
            title: button.dataset.shareTitle || document.title,
            text: button.dataset.shareText || ('Have a look at ' + (button.dataset.shareTitle || 'this page')),
            url: window.location.href,
        };

        try {
            // Phones and some browsers open the native share sheet
            if (navigator.share) {
                await navigator.share(data);
                return;
            }
            // Otherwise copy the link
            await navigator.clipboard.writeText(data.url);
            flash('Link copied!');
        } catch (error) {
            if (error && error.name === 'AbortError') return;      // the person closed the share sheet
            window.prompt('Copy this link', data.url);              // last resort
        }
    });
})();