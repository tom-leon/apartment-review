<template>
  <form class="search-bar" :class="{ ai }" role="search" @submit.prevent="send">
    <input
      v-model="text"
      type="search"
      :placeholder="ai ? 'Which place is quiet in Newtown?' : 'Search an address or suburb'"
      :aria-label="ai ? 'Ask the AI about a suburb' : 'Search an address or suburb'"
      enterkeyhint="search"
    />
    <button
      type="button"
      class="ai-switch"
      role="switch"
      :aria-checked="ai"
      @click="ai = !ai"
    >
      AI
      <span class="track">
        <!-- The star from the tab icon -->
        <svg class="star" viewBox="0 0 26 26" aria-hidden="true">
          <path d="M13 0Q15.08 10.92 26 13 15.08 15.08 13 26 10.92 15.08 0 13 10.92 10.92 13 0Z" />
        </svg>
      </span>
    </button>
    <Button
      type="submit"
      class="send"
      :icon="ai ? 'pi pi-arrow-up' : 'pi pi-search'"
      :aria-label="ai ? 'Ask' : 'Search'"
    />
  </form>
</template>

<script setup lang="ts">
import { ref, watch } from "vue";
import Button from "primevue/button";

const emit = defineEmits<{
  /** Address mode: look for reviewed places at these words. */
  search: [text: string];
  /** AI mode: a question to answer from the reviews. */
  ask: [text: string];
  /** The box was emptied. */
  clear: [];
}>();

const text = ref("");
const ai = ref(false);

watch(text, (typed) => {
  if (!typed) emit("clear");
});

function send() {
  const typed = text.value.trim();
  if (!typed) return;
  if (ai.value) emit("ask", typed);
  else emit("search", typed);
}
</script>

<style scoped>
/* Dark glass like the cards, so a falling star still shows behind it. */
.search-bar {
  position: relative;
  display: grid;
  grid-template-columns: 1fr auto auto;
  align-items: center;
  gap: 0.5rem;
  max-width: 38rem;
  padding: 0.5rem 0.5rem 0.5rem 1.25rem;
  border-radius: 14px;
  background: rgb(12 23 55 / 0.8);
  box-shadow: 0 0 0 1px rgb(176 200 255 / 0.35);
  transition: box-shadow 0.3s;
}

.search-bar:focus-within {
  box-shadow: 0 0 0 1px rgb(176 200 255 / 0.75);
}

.search-bar.ai {
  box-shadow:
    0 0 28px -6px rgb(179 136 255 / 0.55),
    0 0 56px -12px rgb(79 195 247 / 0.4);
}

/* The rim in AI mode: the colours of “really” in the headline, slowly going round. */
@property --turn {
  syntax: "<angle>";
  inherits: false;
  initial-value: 0deg;
}

.search-bar::before {
  content: "";
  position: absolute;
  inset: 0;
  padding: 2px;
  border-radius: inherit;
  background: conic-gradient(
    from var(--turn),
    #ff5f6d,
    #ffb347,
    #ffe66d,
    #5ee27a,
    #4fc3f7,
    #b388ff,
    #ff5f6d
  );
  /* Only the 2px edge is painted: the middle is cut out. */
  mask:
    linear-gradient(#000 0 0) content-box exclude,
    linear-gradient(#000 0 0);
  opacity: 0;
  transition: opacity 0.4s;
  pointer-events: none;
}

.search-bar.ai::before {
  opacity: 1;
  animation: turn 8s linear infinite;
}

@keyframes turn {
  to {
    --turn: 360deg;
  }
}

input {
  min-width: 0;
  border: 0;
  outline: 0;
  background: none;
  color: inherit;
  font: inherit;
  font-size: 1.125rem;
  text-overflow: ellipsis;
  /* The browser's own ✕ comes out light on the dark bar. */
  color-scheme: dark;
}

input::placeholder {
  color: var(--p-text-muted-color);
}

.ai-switch {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.5rem;
  border: 0;
  border-radius: 999px;
  background: none;
  color: var(--p-text-muted-color);
  font: inherit;
  font-weight: 600;
  cursor: pointer;
  transition: color 0.3s;
}

.ai-switch:focus-visible {
  outline: 2px solid var(--p-primary-color);
  outline-offset: 2px;
}

.ai .ai-switch {
  color: var(--p-text-color);
}

.track {
  display: flex;
  width: 2.75rem;
  padding: 0.1875rem;
  border-radius: 999px;
  background: rgb(176 200 255 / 0.16);
  transition: background 0.3s;
}

.ai .track {
  background: rgb(176 200 255 / 0.3);
}

/* The star is the knob: it slides across and lights up. */
.star {
  width: 1.125rem;
  height: 1.125rem;
  fill: currentColor;
  transition:
    transform 0.4s cubic-bezier(0.3, 1.4, 0.5, 1),
    fill 0.3s;
}

.ai .star {
  fill: #ffd76a;
  filter: drop-shadow(0 0 5px rgb(255 215 106 / 0.9));
  transform: translateX(1.25rem) rotate(90deg);
}

.send {
  width: 2.75rem;
  height: 2.75rem;
}

/* On a phone the switch gets a row of its own under the box. */
@media (max-width: 30rem) {
  .search-bar {
    grid-template-columns: 1fr auto;
    padding-left: 1rem;
  }

  .ai-switch {
    grid-row: 2;
    justify-self: start;
    margin-left: -0.5rem;
  }
}

@media (prefers-reduced-motion: reduce) {
  .search-bar.ai::before {
    animation: none;
  }

  .star {
    transition: none;
  }
}
</style>
