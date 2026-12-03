import { definePreset, palette } from "@primevue/themes";
import Aura from "@primevue/themes/aura";

// Night sky: white buttons and white text on navy.
// Only the dark colours are set: main.ts switches them on with the "night" class that index.html puts on <html>.
export default definePreset(Aura, {
  semantic: {
    // No brand colour: every "primary" shade is the navy shade of the same number.
    primary: palette("{surface}"),
    colorScheme: {
      dark: {
        // Navy in place of Aura's grey. 950 = form fields, 900 = the review popup and dropdown list, 0 = white text.
        surface: {
          0: "#ffffff",
          50: "#f5f7ff",
          100: "#e8edfb",
          200: "#d0d9f5",
          300: "#b0bde6",
          400: "#8d9bc9",
          500: "#6676a8",
          600: "#465686",
          700: "#2c3a69",
          800: "#1a254d",
          900: "#0e1636",
          950: "#050a1f",
        },
        // White button with navy text, a little dimmer when hovered or pressed.
        primary: {
          color: "{surface.0}",
          contrastColor: "{surface.950}",
          hoverColor: "{surface.100}",
          activeColor: "{surface.200}",
        },
        // One step lighter than Aura's near-black, so cream text in a field does not glare.
        formField: { background: "{surface.900}" },
      },
    },
  },
  components: {
    // Dark glass: a falling star stays visible behind the header bar and the cards, dimmed enough to read over.
    toolbar: {
      root: {
        background: "rgb(12 23 55 / 0.8)",
        borderColor: "rgb(176 200 255 / 0.2)",
      },
    },
    // Card has no border setting, so its thin edge is drawn as a shadow.
    card: {
      root: {
        background: "rgb(12 23 55 / 0.8)",
        shadow: "0 0 0 1px rgb(176 200 255 / 0.2)",
      },
    },
    // The review popup: a mid navy, easier on the eyes than the near-black the rest of the page sits on.
    dialog: {
      root: { background: "{surface.800}" },
    },
    // The Ratings frame is only an outline: it takes the colour of whatever it sits on.
    fieldset: {
      root: { background: "transparent" },
      legend: { background: "transparent" },
    },
    // Aura's red and blue message text is too dim to read on navy; one shade lighter is not.
    message: {
      colorScheme: {
        dark: {
          error: { color: "{red.400}" },
          info: { color: "{blue.400}" },
        },
      },
    },
    // Slider handle: a tall rounded rectangle instead of Aura's circle.
    slider: {
      handle: {
        width: "14px",
        height: "24px",
        borderRadius: "4px",
        content: { width: "10px", height: "20px", borderRadius: "3px" },
      },
    },
  },
});
