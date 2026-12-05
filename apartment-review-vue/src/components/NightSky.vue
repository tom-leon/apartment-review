<template>
  <!-- The still stars are painted once on their own sheet; only the falling stars' sheet is repainted. -->
  <canvas ref="stillCanvas" class="night-sky" aria-hidden="true"></canvas>
  <canvas ref="canvas" class="night-sky falling" aria-hidden="true"></canvas>
</template>

<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref } from "vue";
import { advance, createSky, type Sky } from "@/nightSky";

const stillCanvas = ref<HTMLCanvasElement>();
const canvas = ref<HTMLCanvasElement>();
let stopSky = () => {};

function paintStill(brush: CanvasRenderingContext2D, sky: Sky) {
  brush.clearRect(0, 0, sky.width, sky.height);

  brush.fillStyle = "#dfe8ff";
  for (const star of sky.still) {
    brush.globalAlpha = star.alpha;
    brush.beginPath();
    brush.arc(star.x, star.y, star.radius, 0, Math.PI * 2);
    brush.fill();
  }
  brush.globalAlpha = 1;
}

function paint(brush: CanvasRenderingContext2D, sky: Sky) {
  brush.clearRect(0, 0, sky.width, sky.height);

  brush.lineCap = "round";
  for (const star of sky.falling) {
    // Fades in over the first 15% of its fall and out over the last 40%.
    const fallen = star.age / star.life;
    const glow = Math.min(fallen / 0.15, (1 - fallen) / 0.4, 1) * star.brightness;
    // The tail grows out of the point where the star first appeared.
    const speed = Math.hypot(star.speedX, star.speedY);
    const tail = Math.min(star.tail, speed * star.age);
    const tailX = star.x - (star.speedX / speed) * tail;
    const tailY = star.y - (star.speedY / speed) * tail;

    const streak = brush.createLinearGradient(star.x, star.y, tailX, tailY);
    streak.addColorStop(0, `rgba(255, 243, 209, ${glow})`);
    streak.addColorStop(1, "rgba(190, 214, 255, 0)");
    brush.strokeStyle = streak;
    brush.lineWidth = 1 + 2 * star.brightness;
    brush.beginPath();
    brush.moveTo(star.x, star.y);
    brush.lineTo(tailX, tailY);
    brush.stroke();

    const radius = 2 + 7 * star.brightness ** 2;
    const head = brush.createRadialGradient(star.x, star.y, 0, star.x, star.y, radius);
    head.addColorStop(0, `rgba(255, 243, 209, ${glow})`);
    head.addColorStop(0.3, `rgba(226, 238, 255, ${0.6 * glow})`);
    head.addColorStop(1, "rgba(226, 238, 255, 0)");
    brush.fillStyle = head;
    brush.beginPath();
    brush.arc(star.x, star.y, radius, 0, Math.PI * 2);
    brush.fill();
  }
}

onMounted(() => {
  const sheet = canvas.value;
  const stillSheet = stillCanvas.value;
  // No brush where nothing can be painted, such as the test browser.
  const brush = sheet?.getContext("2d");
  const stillBrush = stillSheet?.getContext("2d");
  if (!sheet || !brush || !stillSheet || !stillBrush) return;

  const lessMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
  let sky = createSky(0, 0);
  let frame = 0;
  let lastFrameAt = 0;

  const fitToWindow = () => {
    const { clientWidth: width, clientHeight: height } = sheet;
    // A phone's address bar sliding away is also a "resize"; the stars stay where they are.
    if (sky.width === width && sky.height === height) return;
    // Sharp on dense screens, capped at 2 so a phone does not paint four times the pixels it needs.
    const sharpness = Math.min(window.devicePixelRatio || 1, 2);
    for (const each of [brush, stillBrush]) {
      each.canvas.width = width * sharpness;
      each.canvas.height = height * sharpness;
      each.setTransform(sharpness, 0, 0, sharpness, 0, 0);
    }
    sky = createSky(width, height);
    paintStill(stillBrush, sky);
    paint(brush, sky);
  };

  const drawFrame = (now: number) => {
    // At most 50 ms per frame, so stars do not leap after the tab was in the background.
    const wasFalling = sky.falling.length > 0;
    advance(sky, Math.min((now - lastFrameAt) / 1000, 0.05));
    lastFrameAt = now;
    // Nothing to repaint while the sky is empty; one last paint wipes the star that just burned out.
    if (wasFalling || sky.falling.length > 0) paint(brush, sky);
    frame = requestAnimationFrame(drawFrame);
  };

  // Falling stars for everyone except people who asked their computer for less movement.
  const start = () => {
    cancelAnimationFrame(frame);
    sky.falling = [];
    paint(brush, sky);
    if (lessMotion.matches) return;
    lastFrameAt = performance.now();
    frame = requestAnimationFrame(drawFrame);
  };

  fitToWindow();
  start();
  window.addEventListener("resize", fitToWindow);
  lessMotion.addEventListener("change", start);
  stopSky = () => {
    cancelAnimationFrame(frame);
    window.removeEventListener("resize", fitToWindow);
    lessMotion.removeEventListener("change", start);
  };
});

onBeforeUnmount(() => stopSky());
</script>

<style scoped>
/* Behind everything, never in the way of a click. The tallest-window height keeps it steady while a phone's address bar slides. */
.night-sky {
  position: fixed;
  top: 0;
  left: 0;
  z-index: -1;
  width: 100vw;
  height: 100vh;
  height: 100lvh;
  pointer-events: none;
  background:
    radial-gradient(120% 70% at 50% 112%, var(--sky-glow), transparent 62%),
    linear-gradient(180deg, var(--sky-top) 0%, var(--sky) 34%, var(--sky-low) 68%, var(--sky-horizon) 100%);
}

.falling {
  background: none;
}
</style>
