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
    radius: 30 + Math.random() * 40,
    rotation: Math.random() * Math.PI,
    startedAt: time,
  });
  nextBurstAt = time + 2500 + Math.random() * 5000;
}

function drawBurst(burst, progress) {
  const fade = (1 - progress) ** 2;
  const spread = 1 - (1 - progress) ** 3;
  const { x, y, radius, rotation } = burst;

  const glow = ctx.createRadialGradient(x, y, 0, x, y, radius * 0.5);
  glow.addColorStop(0, `rgba(${starRgb}, ${0.9 * fade})`);
  glow.addColorStop(1, `rgba(${starRgb}, 0)`);
  ctx.fillStyle = glow;
  ctx.beginPath();
  ctx.arc(x, y, radius * 0.5, 0, Math.PI * 2);
  ctx.fill();

  ctx.strokeStyle = `rgba(${starRgb}, ${0.6 * fade})`;
  ctx.lineWidth = 1.5;
  ctx.beginPath();
  ctx.arc(x, y, radius * spread, 0, Math.PI * 2);
  ctx.stroke();

  ctx.lineWidth = 1;
  ctx.beginPath();
  for (let ray = 0; ray < 4; ray++) {
    const angle = rotation + (ray * Math.PI) / 2;
    const length = radius * 1.3 * spread;
    ctx.moveTo(x + Math.cos(angle) * 3, y + Math.sin(angle) * 3);
    ctx.lineTo(x + Math.cos(angle) * length, y + Math.sin(angle) * length);
  }
  ctx.stroke();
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
