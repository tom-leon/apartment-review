import { describe, expect, it } from "vitest";
import { advance, createSky, type Sky } from "../nightSky";

const FRAME = 1 / 60;

/** Watch the sky for a while, one screen frame at a time. */
function watch(sky: Sky, seconds: number, look: () => void = () => {}) {
  for (let watched = 0; watched < seconds; watched += FRAME) {
    advance(sky, FRAME);
    look();
  }
}

describe("Night sky", () => {
  it("is dotted with still stars from edge to edge", () => {
    const sky = createSky(1440, 900);

    expect(sky.still.length).toBeGreaterThan(100);
    for (const star of sky.still) {
      expect(star.x).toBeGreaterThanOrEqual(0);
      expect(star.x).toBeLessThanOrEqual(1440);
      expect(star.y).toBeGreaterThanOrEqual(0);
      expect(star.y).toBeLessThanOrEqual(900);
    }
  });

  it("a star falls now and then, with an empty sky in between", () => {
    const sky = createSky(1440, 900);
    let framesWithAStar = 0;
    let framesWithNone = 0;

    watch(sky, 60, () => {
      expect(sky.falling.length).toBeLessThan(3);
      if (sky.falling.length > 0) framesWithAStar += 1;
      else framesWithNone += 1;
    });

    expect(framesWithAStar).toBeGreaterThan(0);
    expect(framesWithNone).toBeGreaterThan(0);
  });

  it("falling stars move down the sky", () => {
    const sky = createSky(1440, 900);
    advance(sky, FRAME);
    const star = sky.falling[0];
    const startedAt = star.y;

    advance(sky, 0.1);

    expect(star.y).toBeGreaterThan(startedAt);
  });

  it("falling stars always fall from left to right", () => {
    const sky = createSky(1440, 900);

    watch(sky, 60, () => {
      for (const star of sky.falling) expect(star.speedX).toBeGreaterThan(0);
    });
  });

  it("falling stars start in different places", () => {
    const sky = createSky(1440, 900);
    const startingPoints = new Set<string>();
    const seen = new Set<object>();

    watch(sky, 300, () => {
      for (const star of sky.falling) {
        if (seen.has(star)) continue;
        seen.add(star);
        startingPoints.add(`${Math.round(star.x / 100)},${Math.round(star.y / 100)}`);
      }
    });

    expect(startingPoints.size).toBeGreaterThan(10);
  });

  it("a falling star burns out and is gone", () => {
    const sky = createSky(1440, 900);
    advance(sky, FRAME);
    const star = sky.falling[0];

    watch(sky, 3);

    expect(sky.falling).not.toContain(star);
  });

  it("a phone gets fewer falling stars than a computer screen", () => {
    const countStars = (sky: Sky) => {
      const seen = new Set<object>();
      watch(sky, 300, () => sky.falling.forEach((star) => seen.add(star)));
      return seen.size;
    };

    expect(countStars(createSky(390, 844))).toBeLessThan(countStars(createSky(1440, 900)));
  });
});
