const swiper = new Swiper(".book-swiper",{

    effect:"coverflow",

    grabCursor:true,

    centeredSlides:true,

    slidesPerView:"auto",

    loop:true,

    coverflowEffect:{

        rotate:0,

        stretch:-60,

        depth:180,

        modifier:1,

        scale:.88,

        slideShadows:false

    },

    navigation:{

        nextEl:".swiper-button-next",

        prevEl:".swiper-button-prev"

    }

});