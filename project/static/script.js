// ===== PARTICLES BACKGROUND =====
const glow = document.createElement("div");
glow.classList.add("cursor-glow");
document.body.appendChild(glow);

document.addEventListener("mousemove", (e) => {
    glow.style.left = e.clientX + "px";
    glow.style.top = e.clientY + "px";

    if(e.clientX < window.innerWidth/3){
        glow.style.background = "radial-gradient(circle, orange, transparent)";
    }
    else if(e.clientX < window.innerWidth*2/3){
        glow.style.background = "radial-gradient(circle, cyan, transparent)";
    }
    else{
        glow.style.background = "radial-gradient(circle, pink, transparent)";
    }
});
const canvas = document.createElement("canvas");
document.body.appendChild(canvas);

canvas.style.position = "fixed";
canvas.style.top = 0;
canvas.style.left = 0;
canvas.style.zIndex = "-1";

const ctx = canvas.getContext("2d");

canvas.width = window.innerWidth;
canvas.height = window.innerHeight;

let particles = [];

// Create particles
for (let i = 0; i < 80; i++) {
    particles.push({
        x: Math.random() * canvas.width,
        y: Math.random() * canvas.height,
        r: Math.random() * 2,
        d: Math.random() * 1
    });
}

// Draw particles
function drawParticles() {
    ctx.clearRect(0, 0, canvas.width, canvas.height);

    ctx.fillStyle = "rgba(255,255,255,0.5)";

    for (let i = 0; i < particles.length; i++) {
        let p = particles[i];
        ctx.beginPath();
        ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2, true);
        ctx.fill();
    }

    updateParticles();
}

// Update movement
function updateParticles() {
    for (let i = 0; i < particles.length; i++) {
        let p = particles[i];

        p.y += p.d;

        if (p.y > canvas.height) {
            p.y = 0;
            p.x = Math.random() * canvas.width;
        }
    }
}

// Animation loop
setInterval(drawParticles, 33);

// Resize fix
window.addEventListener("resize", () => {
    canvas.width = window.innerWidth;
    canvas.height = window.innerHeight;
});


// ===== FLOATING BUBBLES =====

function createBubble() {
    const bubble = document.createElement("div");
    bubble.classList.add("bubble");

    let size = Math.random() * 40 + 10;
    bubble.style.width = size + "px";
    bubble.style.height = size + "px";

    bubble.style.left = Math.random() * window.innerWidth + "px";

    document.body.appendChild(bubble);

    setTimeout(() => {
        bubble.remove();
    }, 8000);
}

setInterval(createBubble, 1000);
// INTERACTIVE IMAGE (3D EFFECT)
const img = document.querySelector(".interactive-img");

if(img){
document.addEventListener("mousemove",(e)=>{
let x = (window.innerWidth/2 - e.pageX)/30;
let y = (window.innerHeight/2 - e.pageY)/30;

img.style.transform =
`rotateY(${x}deg) rotateX(${y}deg) scale(1.05)`;
});
}
const input = document.querySelector('input[type="file"]');

if(input){
    input.addEventListener("change", function(){
        const file = this.files[0];

        if(file){
            const img = document.createElement("img");
            img.src = URL.createObjectURL(file);
            img.style.width = "120px";
            img.style.marginTop = "10px";
            this.after(img);
        }
    });
}