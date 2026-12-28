document.addEventListener("DOMContentLoaded", () => {

    const tracks = document.querySelectorAll(".testimonial-track");

    tracks.forEach((track, index) => {

        const wrapper = track.parentElement;
        const originalCards = [...track.children];

        // No reviews in this row: nothing to animate
        if (!originalCards.length) return;

        const gap = parseFloat(
            getComputedStyle(track).gap
        ) || 12;


        /* --------------------------------
           CALCULATE ORIGINAL WIDTH
        -------------------------------- */

        const getOriginalWidth = () => {

            return originalCards.reduce((total, card) => {
                return total + card.offsetWidth;
            }, 0) + gap * originalCards.length;

        };


        /* --------------------------------
           DUPLICATE ENOUGH TIMES
           TO NEVER SHOW EMPTY SPACE
        -------------------------------- */

        const originalWidth = getOriginalWidth();

        while (track.scrollWidth < wrapper.offsetWidth + originalWidth * 2) {

            originalCards.forEach(card => {
                track.appendChild(
                    card.cloneNode(true)
                );
            });

        }


        /* --------------------------------
           STARTING POSITION
        -------------------------------- */

        // Top row starts at 0, bottom row starts offset
        let position = index === 0 ? 0 : -originalWidth;

        const speed = index === 0 ? 0.45 : 0.38;


        /* --------------------------------
           PAUSE ON HOVER
        -------------------------------- */

        let isPaused = false;

        wrapper.addEventListener("pointerenter", () => {
            isPaused = true;
        });

        wrapper.addEventListener("pointerleave", () => {
            isPaused = false;
        });


        /* --------------------------------
           ANIMATION
        -------------------------------- */

        function animate() {

            if (!isPaused) {

                if (index === 0) {

                    // TOP ROW MOVES LEFT
                    position -= speed;

                    if (position <= -originalWidth) {
                        position += originalWidth;
                    }

                } else {

                    // BOTTOM ROW MOVES RIGHT
                    position += speed;

                    if (position >= 0) {
                        position -= originalWidth;
                    }

                }

            }

            track.style.transform =
                `translate3d(${position}px, 0, 0)`;

            requestAnimationFrame(animate);

        }


        animate();

    });

});
