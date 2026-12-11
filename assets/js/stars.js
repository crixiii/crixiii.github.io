const canvas = document.getElementById("stars");
const ctx = canvas.getContext("2d");

const STAR_COUNT = 80;
const BURST_LIFETIME_MS = 3000;
const MAX_BURSTS = 3;
const prefersReducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

let stars = [];
let bursts = [];
let nextBurstAt = 1500;
let starRgb = "255, 255, 255";

function readStarColour() {
  const value = getComputedStyle(document.documentElement).getPropertyValue("--star-rgb").trim();
  if (value) starRgb = value;
}

function isLightTheme() {
  return document.documentElement.getAttribute("data-theme") === "light";
}

function resize() {
  canvas.width = window.innerWidth;
  canvas.height = window.innerHeight;
}

function makeStars() {
  stars = Array.from({ length: STAR_COUNT }, () => ({
    x: Math.floor(Math.random() * canvas.width),
    y: Math.floor(Math.random() * canvas.height),
    size: Math.random() < 0.2 ? 4 : 2,
    speed: 0.5 + Math.random() * 1.5,
    offset: Math.random() * Math.PI * 2,
  }));
}

function drawStars(time, light) {
  for (const star of stars) {
    const brightness = (Math.sin((time / 1000) * star.speed + star.offset) + 1) / 2;
    const alpha = light ? 0.1 + brightness * 0.35 : 0.2 + brightness * 0.7;

    ctx.fillStyle = `rgba(${starRgb}, ${alpha})`;
    ctx.beginPath();
    ctx.arc(star.x, star.y, star.size / 2 + 0.5, 0, Math.PI * 2);
    ctx.fill();
  }
}

function spawnBurst(time) {
  bursts.push({
    x: Math.random() * canvas.width,
    y: Math.random() * canvas.height,
    radius: 40 + Math.random() * 50,
    startedAt: time,
  });
  nextBurstAt = time + 2500 + Math.random() * 5000;
}

function drawBurst(burst, progress) {
  const fade = (1 - progress) ** 2;
  const radius = burst.radius * (1 - (1 - progress) ** 3);
  if (radius < 1) return;

  const shell = ctx.createRadialGradient(burst.x, burst.y, 0, burst.x, burst.y, radius);
  shell.addColorStop(0, `rgba(${starRgb}, 0)`);
  shell.addColorStop(0.65, `rgba(${starRgb}, ${0.06 * fade})`);
  shell.addColorStop(0.9, `rgba(${starRgb}, ${0.45 * fade})`);
  shell.addColorStop(1, `rgba(${starRgb}, 0)`);

  ctx.fillStyle = shell;
  ctx.beginPath();
  ctx.arc(burst.x, burst.y, radius, 0, Math.PI * 2);
  ctx.fill();
}

function drawBursts(time) {
  if (prefersReducedMotion) return;

  if (time > nextBurstAt && bursts.length < MAX_BURSTS) spawnBurst(time);

  bursts = bursts.filter((burst) => time - burst.startedAt < BURST_LIFETIME_MS);
  for (const burst of bursts) {
    drawBurst(burst, (time - burst.startedAt) / BURST_LIFETIME_MS);
  }
}

function draw(time) {
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  drawStars(time, isLightTheme());
  drawBursts(time);
  requestAnimationFrame(draw);
}

window.addEventListener("resize", () => {
  resize();
  makeStars();
});
window.addEventListener("load", readStarColour);
document.addEventListener("themechange", readStarColour);

readStarColour();
resize();
makeStars();
requestAnimationFrame(draw);
