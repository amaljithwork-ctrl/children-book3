document.addEventListener("DOMContentLoaded", () => {

    const hero = document.querySelector(".hero-section");
    const ambient = document.querySelector(".story-ambient");

    if (!hero || !ambient) return;

    const bg =
        getComputedStyle(hero).backgroundImage;

    const match =
        bg.match(/url\(["']?(.*?)["']?\)/);

    if (!match) return;

    const img = new Image();

    img.crossOrigin = "anonymous";

    img.onload = function () {

        const canvas = document.createElement("canvas");
        const ctx = canvas.getContext("2d");

        canvas.width = 120;
        canvas.height = 120;

        ctx.drawImage(img,0,0,120,120);

        const colors = extractColors(ctx,120,120);

        ambient.style.setProperty(
            "--ambient-color-1",
            `rgba(${colors[0].r},${colors[0].g},${colors[0].b},0.95)`
        );

        ambient.style.setProperty(
            "--ambient-color-2",
            `rgba(${colors[1].r},${colors[1].g},${colors[1].b},0.85)`
        );

        ambient.style.setProperty(
            "--ambient-color-3",
            `rgba(${colors[2].r},${colors[2].g},${colors[2].b},0.70)`
        );

    };

    img.src = match[1];

});



function extractColors(ctx,w,h){

    const pixels = ctx.getImageData(0,0,w,h).data;

    const samples=[];

    for(let i=0;i<pixels.length;i+=32){

        const r=pixels[i];
        const g=pixels[i+1];
        const b=pixels[i+2];
        const a=pixels[i+3];

        if(a<50) continue;

        const brightness=(r+g+b)/3;

        // ignore almost white
        if(brightness>235) continue;

        // ignore almost black
        if(brightness<35) continue;

        samples.push({r,g,b});
    }

    if(samples.length===0){

        return[
            {r:187,g:219,b:253},
            {r:187,g:219,b:253},
            {r:187,g:219,b:253}
        ];

    }

    samples.sort((a,b)=>
        (a.r+a.g+a.b)-(b.r+b.g+b.b)
    );

    return[
        samples[Math.floor(samples.length*0.25)],
        samples[Math.floor(samples.length*0.55)],
        samples[Math.floor(samples.length*0.85)]
    ];

}


const story = document.querySelector(".story-section");
const ambient = document.querySelector(".story-ambient");

window.addEventListener("scroll", () => {

    if(!story || !ambient) return;

    const rect = story.getBoundingClientRect();

    const vh = window.innerHeight;

    let progress = (vh - rect.top) / vh;

    progress = Math.max(0, Math.min(progress,1));

    const scale = 0.7 + progress * 0.5;

    const opacity = 0.4 + progress * 0.6;

    const blur = 25 + progress * 25;

    ambient.style.transform = `scale(${scale})`;

    ambient.style.opacity = opacity;

    ambient.style.filter = `blur(${blur}px)`;

});