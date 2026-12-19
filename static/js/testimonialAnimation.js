document.addEventListener("DOMContentLoaded", () => {

    const tracks = document.querySelectorAll(".testimonial-track");

    tracks.forEach((track, index) => {

        const wrapper = track.parentElement;
        const originalCards = [...track.children];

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

        let originalWidth = getOriginalWidth();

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

        let position;

        if (index === 0) {

            // TOP ROW STARTS FROM LEFT
            position = 0;

        } else {

            // BOTTOM ROW STARTS OFFSET
            // so there is NO EMPTY SPACE
            position = -originalWidth;

        }


        const speed = index === 0 ? 0.45 : 0.38;


        /* --------------------------------
           ANIMATION
        -------------------------------- */

        function animate() {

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


            track.style.transform =
                `translate3d(${position}px, 0, 0)`;


            requestAnimationFrame(animate);

        }


        animate();

    });

});