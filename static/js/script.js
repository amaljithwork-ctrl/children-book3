document.addEventListener("DOMContentLoaded", function () {

    console.log("Story animation loaded");

    const el = document.getElementById("scrollText");

    if (!el) return;

    // Split text into words
    const words = el.textContent.trim().split(/\s+/);

    el.innerHTML = words
        .map(word => `<span class="word">${word}</span>`)
        .join(" ");

    const wordElements = el.querySelectorAll(".word");

    let ticking = false;

    function revealText() {

        const rect = el.getBoundingClientRect();

        const viewportHeight = window.innerHeight;

        // Calculate progress
        let progress =
            1 - (rect.bottom / (viewportHeight + rect.height));

        // Clamp between 0 and 1
        progress = Math.max(0, Math.min(progress, 1));

        // Number of words to reveal
        const revealCount = Math.floor(progress * wordElements.length * 1.4);

        wordElements.forEach((word, index) => {

            if (index < revealCount) {
                word.classList.add("lit");
            } else {
                word.classList.remove("lit");
            }

        });

        ticking = false;
    }

    function onScroll() {

        if (!ticking) {

            requestAnimationFrame(revealText);

            ticking = true;

        }

    }

    window.addEventListener("scroll", onScroll);

    window.addEventListener("resize", revealText);

    revealText();

});

(function () {
    const modalEl = document.getElementById('showreelModal');
    const frame   = document.getElementById('showreelFrame');
    if (!modalEl || !frame) return;

    // Accepts watch?v=, youtu.be/, /embed/, /shorts/ or a bare ID
    function getYouTubeId(url) {
        if (!url) return '';
        const m = url.match(/(?:youtu\.be\/|youtube\.com\/(?:watch\?(?:.*&)?v=|embed\/|shorts\/|live\/))([\w-]{11})/);
        if (m) return m[1];
        return /^[\w-]{11}$/.test(url.trim()) ? url.trim() : '';
    }

    let videoId = '';

    modalEl.addEventListener('show.bs.modal', (e) => {
        videoId = getYouTubeId(e.relatedTarget?.dataset.videoUrl);
        document.body.classList.remove('has-custom-cursor');   // iframe captures the mouse
    });

    modalEl.addEventListener('shown.bs.modal', () => {
        if (!videoId) return;
        frame.src = `https://www.youtube.com/embed/${videoId}?autoplay=1&rel=0`;
    });

    modalEl.addEventListener('hidden.bs.modal', () => {
        frame.src = '';                                        // stops the video
        if (document.querySelector('.cursor-dot') &&
            window.matchMedia('(hover: hover) and (pointer: fine)').matches) {
            document.body.classList.add('has-custom-cursor');
        }
    });
})();

