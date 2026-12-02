// The night sky behind every page: still stars, and falling stars that never stop coming.
// This file only knows where the stars are; NightSky.vue paints them.

export interface StillStar {
  x: number;
  y: number;
  radius: number;
  alpha: number;
}

export interface FallingStar {
  // The bright head, and how far it moves each second.
  x: number;
  y: number;
  speedX: number;
  speedY: number;
  tail: number;
  // 0.6 is a faint star, 1 the brightest.
  brightness: number;
  // Seconds it has been falling, and seconds until it has burned out.
  age: number;
  life: number;
}

export interface Sky {
  width: number;
  height: number;
  still: StillStar[];
  falling: FallingStar[];
  // Seconds until the next falling star appears.
  nextStarIn: number;
}

const between = (low: number, high: number) => low + Math.random() * (high - low);
const clamp = (value: number, low: number, high: number) => Math.min(Math.max(value, low), high);

export function createSky(width: number, height: number): Sky {
  // One still star for every 5000 square pixels, a few of them bigger and brighter, more of them near the top.
  const still = Array.from({ length: Math.round((width * height) / 5000) }, () => {
    const big = Math.random() < 0.08;
    return {
      x: Math.random() * width,
      y: Math.random() ** 1.35 * height,
      radius: big ? between(1, 1.6) : between(0.35, 0.9),
      alpha: big ? between(0.7, 0.95) : between(0.2, 0.6),
    };
  });
  return { width, height, still, falling: [], nextStarIn: 0 };
}

function createFallingStar({ width, height }: Sky): FallingStar {
  // Shorter, slower stars on a small screen, so they do not fill it.
  const size = clamp(Math.min(width, height) / 900, 0.55, 1.25);
  // All fall from left to right, each at its own slant, 35 to 65 degrees below level.
  const slant = between(0.61, 1.13);
  const speed = between(420, 760) * size;
  return {
    // Start towards the left, in the top half, so most of the fall is on screen.
    x: between(0, 0.7) * width,
    y: between(-0.05, 0.45) * height,
    speedX: Math.cos(slant) * speed,
    speedY: Math.sin(slant) * speed,
    tail: between(160, 340) * size,
    brightness: 0.6 + 0.4 * Math.random() ** 2,
    age: 0,
    life: between(0.9, 1.8),
  };
}

/** Move every falling star on by `seconds`, drop the ones that burned out or left the screen, and let new ones in. */
export function advance(sky: Sky, seconds: number) {
  for (const star of sky.falling) {
    star.x += star.speedX * seconds;
    star.y += star.speedY * seconds;
    star.age += seconds;
  }
  sky.falling = sky.falling.filter(
    (star) =>
      star.age < star.life &&
      star.y - star.tail < sky.height &&
      star.x + star.tail > 0 &&
      star.x - star.tail < sky.width,
  );

  sky.nextStarIn -= seconds;
  // Never an empty sky: when the last star is gone the next one comes at once.
  if (sky.nextStarIn <= 0 || sky.falling.length === 0) {
    sky.falling.push(createFallingStar(sky));
    // A phone has less sky than a computer screen, so its stars come up to twice as far apart.
    const pace = clamp(Math.sqrt((1440 * 900) / (sky.width * sky.height)), 1, 2);
    sky.nextStarIn = between(0.35, 1.1) * pace;
  }
}
