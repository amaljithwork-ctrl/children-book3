(function () {
    const modalEl = document.getElementById('showreelModal');
    const frame   = document.getElementById('showreelFrame');
    if (!modalEl || !frame) return;

    const dialog = modalEl.querySelector('.modal-dialog');
    const ratio  = modalEl.querySelector('.ratio');

    // Accepts watch?v=, youtu.be/, /embed/, /shorts/, /live/ or a bare 11-character ID
    function getYouTubeId(url) {
        if (!url) return '';
        const m = url.match(/(?:youtu\.be\/|youtube\.com\/(?:watch\?(?:.*&)?v=|embed\/|shorts\/|live\/))([\w-]{11})/);
        if (m) return m[1];
        return /^[\w-]{11}$/.test(url.trim()) ? url.trim() : '';
    }

    let videoId = '';
    let hadCustomCursor = false;

    modalEl.addEventListener('show.bs.modal', (e) => {
        const trigger = e.relatedTarget;
        if (trigger) {
            videoId = getYouTubeId(trigger.dataset.videoUrl);

            // data-video-ratio="vertical" switches the player to 9:16 (Shorts / phone videos)
            const vertical = trigger.dataset.videoRatio === 'vertical';
            dialog.classList.toggle('is-vertical', vertical);
            ratio.classList.toggle('ratio-9x16', vertical);
            ratio.classList.toggle('ratio-16x9', !vertical);
        }

        // The iframe captures the mouse, so show the normal cursor while the modal is open
        hadCustomCursor = document.body.classList.contains('has-custom-cursor');
        document.body.classList.remove('has-custom-cursor');
    });

    // Load and autoplay once the modal is fully visible
    modalEl.addEventListener('shown.bs.modal', () => {
        if (!videoId) return;
        frame.src = `https://www.youtube.com/embed/${videoId}?autoplay=1&rel=0&playsinline=1`;
    });

    // Clearing the src stops playback on close, backdrop click and Esc
    modalEl.addEventListener('hidden.bs.modal', () => {
        frame.src = '';
        if (hadCustomCursor) document.body.classList.add('has-custom-cursor');
    });
})();