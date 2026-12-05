<template>
  <footer>
    <nav aria-label="About this site">
      <RouterLink to="/about">About</RouterLink>
      <RouterLink to="/contact">Contact</RouterLink>
      <RouterLink to="/contact?about=review">Report a review</RouterLink>
      <RouterLink to="/terms">Terms</RouterLink>
      <RouterLink to="/privacy">Privacy</RouterLink>
      <a v-if="showCoffee" class="coffee" :href="COFFEE_URL" target="_blank" rel="noopener">
        <svg viewBox="0 0 24 24" aria-hidden="true">
          <path d="M8 2.5c-.8 1 .8 2-.1 3M12 2.5c-.8 1 .8 2-.1 3" />
          <path d="M4 8h13v6a5 5 0 0 1-5 5H9a5 5 0 0 1-5-5z" />
          <path d="M17 10h1.5a2.5 2.5 0 0 1 0 5H17M3 21.5h15" />
        </svg>
        Shout us a coffee
      </a>
    </nav>
    <p>Addresses from <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a></p>
  </footer>
</template>

<script setup lang="ts">
import { onMounted, ref } from "vue";
import { apiUrl } from "@/stores/apartment";

// The tip page on Buy Me a Coffee.
const COFFEE_URL = "https://buymeacoffee.com/thannyboy";

// Hidden unless an admin switches "coffee" on in the admin page.
const showCoffee = ref(false);

onMounted(async () => {
  try {
    const response = await fetch(apiUrl("/features"));
    showCoffee.value = response.ok && (await response.json()).includes("coffee");
  } catch {
    // No answer from the backend: leave the link hidden.
  }
});
</script>

<style scoped>
/* A band of its own across the whole window, in the dark glass of the cards. On a page shorter
   than the window it rests on the bottom edge. */
footer {
  margin: auto calc(-1 * var(--side)) 0;
  padding: 1.5rem var(--side);
  border-top: 1px solid var(--edge);
  background: var(--glass);
  color: var(--p-surface-300);
  font-size: 0.8125rem;
  /* The links sit in the middle of the band; the credit keeps to the right-hand side. */
  display: grid;
  grid-template-columns: 1fr auto 1fr;
  align-items: center;
  gap: 0.75rem 1.5rem;
}

nav {
  grid-column: 2;
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 0.25rem 2rem;
  font-size: 0.9375rem;
  font-weight: 500;
}

p {
  justify-self: end;
}

/* On a phone there is no side to keep to: the credit goes under the links. */
@media (max-width: 640px) {
  footer {
    grid-template-columns: 1fr;
    justify-items: center;
  }

  nav {
    grid-column: 1;
  }

  p {
    justify-self: center;
  }
}

a {
  text-decoration: none;
}

nav a {
  color: var(--p-surface-100);
}

a:hover {
  color: var(--p-surface-0);
}

.coffee {
  display: inline-flex;
  align-items: center;
  gap: 0.4rem;
}

.coffee svg {
  width: 1.25em;
  height: 1.25em;
  fill: none;
  stroke: currentColor;
  stroke-width: 1.8;
  stroke-linecap: round;
  stroke-linejoin: round;
}
</style>
