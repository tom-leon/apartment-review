import { definePreset, palette } from "@primevue/themes";
import Aura from "@primevue/themes/aura";

// Night sky: cream buttons and cream text on navy.
// Only the dark colours are set: main.ts switches them on with the "night" class that index.html puts on <html>.
export default definePreset(Aura, {
  semantic: {
    // No brand colour: every "primary" shade is the navy shade of the same number.
    primary: palette("{surface}"),
    colorScheme: {
      dark: {
        // Navy in place of Aura's grey, from colors.css. 950 = form fields, 900 = the review modal and dropdown list, 0 = cream text.
        surface: {
          0: "var(--navy-0)",
          50: "var(--navy-50)",
          100: "var(--navy-100)",
          200: "var(--navy-200)",
          300: "var(--navy-300)",
          400: "var(--navy-400)",
          500: "var(--navy-500)",
          600: "var(--navy-600)",
          700: "var(--navy-700)",
          800: "var(--navy-800)",
          900: "var(--navy-900)",
          950: "var(--navy-950)",
        },
        // Cream button with navy text, a little dimmer when hovered or pressed.
        primary: {
          color: "{surface.0}",
          contrastColor: "{surface.950}",
          hoverColor: "var(--cream-hover)",
          activeColor: "var(--cream-pressed)",
        },
        // One step lighter than Aura's near-black, so cream text in a field does not glare.
        formField: { background: "{surface.900}" },
        // Behind an open modal the sky goes dark navy instead of grey.
        mask: { background: "var(--backdrop)" },
      },
    },
  },
  components: {
    // Dark glass: a falling star stays visible behind the header bar and the cards, dimmed enough to read over.
    toolbar: {
      root: {
        background: "var(--glass)",
        borderColor: "var(--edge)",
      },
    },
    // Card has no border setting, so its thin edge is drawn as a shadow.
    card: {
      root: {
        background: "var(--glass)",
        shadow: "0 0 0 1px var(--edge)",
      },
    },
    // The modals: a mid navy, easier on the eyes than the near-black the rest of the page sits on.
    // The same thin pale edge as the cards, lifted off the sky by a deep shadow.
    dialog: {
      root: {
        background: "{surface.800}",
        borderColor: "var(--edge)",
        shadow: "0 24px 64px -16px var(--shadow-deep)",
      },
      header: { padding: "1.75rem 2rem 1.5rem" },
      // Smaller on a phone, so "Review an apartment" stays on one line.
      title: { fontSize: "clamp(1.375rem, 1rem + 2vw, 1.75rem)", fontWeight: "700" },
      content: { padding: "0 2rem 2rem" },
      footer: { padding: "0 2rem 1.5rem" },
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
    // Slider: a thicker rounded track, and a cream handle shaped as a tall rounded rectangle instead of Aura's circle.
    slider: {
      track: { size: "6px", borderRadius: "999px", background: "var(--edge-faint)" },
      handle: {
        width: "14px",
        height: "24px",
        borderRadius: "4px",
        background: "{primary.active.color}",
        hoverBackground: "{primary.active.color}",
        content: {
          width: "10px",
          height: "20px",
          borderRadius: "3px",
          hoverBackground: "{surface.0}",
          shadow: "0 1px 4px var(--shadow)",
        },
      },
      colorScheme: {
        dark: { handle: { content: { background: "{surface.0}" } } },
      },
    },
  },
});
