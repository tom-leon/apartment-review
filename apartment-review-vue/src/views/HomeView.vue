<template>
  <main>
    <h1>Tell the next tenant <br class="fold" />what it’s <span class="rainbow">really</span> like.</h1>
    <SearchBar class="search" @search="search" @ask="asked = true" @clear="clearSearch" />
    <Message v-if="posted" severity="success">
      Thanks. Your review is live.
    </Message>
    <Message v-if="error" severity="error">{{ error }}</Message>
    <Message v-if="asked" severity="info">AI answers are coming soon.</Message>
    <section v-if="searchResults || recentApartments.length" aria-labelledby="places-heading">
      <h2 id="places-heading">
        {{ searchResults ? `Results for “${searchedFor}”` : "Recently reviewed" }}
      </h2>
      <p v-if="searchResults?.length === 0">No reviewed places match.</p>
      <ul ref="cards" class="cards">
        <li v-for="apartment in searchResults ?? recentApartments" :key="apartment.uid">
          <ApartmentCard :apartment="apartment" @open="reading = apartment" />
        </li>
      </ul>
    </section>
    <div class="start-glow">
      <Button
        icon="pi pi-pencil"
        :label="hasDraft ? 'Keep writing your review' : 'Review a rental'"
        size="large"
        class="start"
        @click="showModal = true"
      />
    </div>

    <CreateReviewModal ref="reviewModal" v-model:visible="showModal" @submit="showPostedReview" />
    <ReadReviewsModal :apartment="reading" @close="reading = null" />
  </main>
</template>

<script setup lang="ts">
import { nextTick, ref, onMounted, useTemplateRef, watch } from "vue";
import { useApartmentStore, type RecentApartment } from "@/stores/apartment";
import { storeToRefs } from "pinia";
import Button from "primevue/button";
import Message from "primevue/message";
import ApartmentCard from "@/components/ApartmentCard.vue";
import CreateReviewModal from "@/components/CreateReviewModal.vue";
import ReadReviewsModal from "@/components/ReadReviewsModal.vue";
import SearchBar from "@/components/SearchBar.vue";

// One row of cards on a computer. Each card with a photo is one counted request
// to Google per visitor, so this number is also what the photo allowance is spent on.
const RECENT_CARDS = 4;
// Two rows at most for what a search finds, for the same reason.
const SEARCH_CARDS = 8;

const store = useApartmentStore();
const { recentApartments, searchResults, searchedFor, error } = storeToRefs(store);
// AI answers are not built yet: a question only brings up a note saying so.
const asked = ref(false);
const showModal = ref(false);
const reviewModal = useTemplateRef("reviewModal");
const cards = useTemplateRef("cards");
// Checked only as the popup closes, so the button never changes its words in view.
const hasDraft = ref(false);
watch(showModal, (open) => {
  if (!open) hasDraft.value = Boolean(reviewModal.value?.hasDraft);
});
const posted = ref(false);
// The apartment whose reviews are open in the modal.
const reading = ref<RecentApartment | null>(null);

onMounted(() => {
  store.fetchRecentApartments(RECENT_CARDS);
});

function showPostedReview() {
  posted.value = true;
  store.fetchRecentApartments(RECENT_CARDS);
}

async function search(text: string) {
  asked.value = false;
  await store.searchApartments(text, SEARCH_CARDS);
  if (error.value) return;
  await nextTick();
  // Every card in a row is as tall as the first, so this brings the whole first row into view.
  cards.value?.firstElementChild?.scrollIntoView({
    block: "nearest",
    behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth",
  });
}

function clearSearch() {
  asked.value = false;
  store.clearSearch();
}
</script>

<style scoped>
/* Higher than the other pages, so the cards show at once, but always under the sign-in button in the top corner.
   The gaps and the cards below grow with the height of the window: roomy on a big screen, still all in view on a laptop. */
main {
  margin-top: calc(clamp(3.5rem, 8vh, 7rem) - var(--top));
}

h1 {
  text-align: center;
  font-size: clamp(2rem, 4vw, 3rem);
  font-weight: 700;
  line-height: 1.2;
  letter-spacing: 0;
  margin-bottom: clamp(1.25rem, 3.2vh, 3rem);
}

/* One line where it fits, so the reviewed places start high on the page. */
@media (min-width: 60rem) {
  .fold {
    display: none;
  }
}

.rainbow {
  /* The padding stops the slanted letters being cut off at the edges of the colours. */
  padding: 0 0.08em;
  font-family: Lobster, cursive;
  font-size: 1.4em;
  line-height: 1;
  font-weight: 400;
  background: var(--rainbow);
  background-clip: text;
  -webkit-background-clip: text;
  color: transparent;
}

.search {
  margin-inline: auto;
}

/* Stays at the bottom of the window over the cards, and comes to rest under them, above the footer. */
.start-glow {
  position: sticky;
  bottom: 0.75rem;
  z-index: 1;
  width: fit-content;
  margin: 2rem auto 0;
  transition: transform 0.2s;
}

/* The colours of "really" as a soft glow behind the button, brighter when the pointer is on it. */
.start-glow::before {
  content: "";
  position: absolute;
  inset: 0.25rem;
  z-index: -1;
  border-radius: 999px;
  background: var(--rainbow);
  filter: blur(1.25rem);
  opacity: 0.6;
  transition: opacity 0.2s;
}

.start-glow:hover {
  transform: scale(1.04);
}

.start-glow:hover::before {
  opacity: 1;
}

.start,
.start:not(:disabled):hover {
  padding: 1rem 2.25rem;
  /* A thin ring in the same colours around the cream. */
  border: 3px solid transparent;
  border-radius: 999px;
  background:
    linear-gradient(var(--p-button-primary-background), var(--p-button-primary-background)) padding-box,
    var(--rainbow) border-box;
  font-size: 1.375rem;
}

.start :deep(.p-button-label) {
  font-weight: 600;
}

.start :deep(.p-button-icon) {
  font-size: 1.25rem;
}

.p-message {
  margin-top: 1.5rem;
}

section {
  margin: clamp(1.75rem, 4.8vh, 4rem) auto 0;
}

h2 {
  margin-bottom: 1rem;
  font-size: 1.5rem;
  font-weight: 700;
  line-height: 1.2;
  letter-spacing: -0.01em;
  text-align: center;
}

/* The cards share the row and widen with the window up to a limit, then sit in the middle. One per row on a phone. */
.cards {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 1.5rem;
  padding: 0;
  list-style: none;
}

.cards li {
  flex: 1 1 13rem;
  max-width: clamp(18rem, 40vh, 24rem);
  /* After a search the page stops with the first row just above the floating button. */
  scroll-margin-bottom: 6rem;
}

/* One card per row on a phone: let it fill the row. */
@media (max-width: 30rem) {
  .cards li {
    max-width: none;
  }
}
</style>
