import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { mount } from "@vue/test-utils";
import NightSky from "../NightSky.vue";

/** jsdom cannot paint, so stand in for the brush: every call is accepted and nothing is drawn. */
const brush = new Proxy(
  {},
  {
    get: (_, name) =>
      String(name).startsWith("create") ? () => ({ addColorStop: () => {} }) : () => {},
    set: () => true,
  },
) as CanvasRenderingContext2D;

/** Stand in for the computer's "reduce motion" setting. */
function visitorWantsLessMotion(lessMotion: boolean) {
  vi.stubGlobal("matchMedia", () => ({
    matches: lessMotion,
    addEventListener: () => {},
    removeEventListener: () => {},
  }));
}

describe("NightSky", () => {
  let nextFrame: ReturnType<typeof vi.fn>;
  let dropFrame: ReturnType<typeof vi.fn>;

  beforeEach(() => {
    vi.spyOn(HTMLCanvasElement.prototype, "getContext").mockReturnValue(brush);
    nextFrame = vi.fn(() => 7);
    dropFrame = vi.fn();
    vi.stubGlobal("requestAnimationFrame", nextFrame);
    vi.stubGlobal("cancelAnimationFrame", dropFrame);
  });

  afterEach(() => {
    vi.restoreAllMocks();
    vi.unstubAllGlobals();
  });

  it("keeps the stars falling while the page is open", () => {
    visitorWantsLessMotion(false);

    mount(NightSky);
    expect(nextFrame).toHaveBeenCalledTimes(1);
    const drawFrame = nextFrame.mock.calls[0][0] as FrameRequestCallback;
    drawFrame(performance.now() + 16);

    expect(nextFrame).toHaveBeenCalledTimes(2);
  });

  it("stays still for people who asked their computer for less movement", () => {
    visitorWantsLessMotion(true);

    mount(NightSky);

    expect(nextFrame).not.toHaveBeenCalled();
  });

  it("stops drawing once the page is gone", () => {
    visitorWantsLessMotion(false);
    const sky = mount(NightSky);

    sky.unmount();

    expect(dropFrame).toHaveBeenLastCalledWith(7);
  });
});
