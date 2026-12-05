<template>
  <main>
    <h1>Tell the next tenant <br />what it’s <span class="rainbow">really</span> like.</h1>
    <div class="start-glow">
      <Button
        icon="pi pi-pencil"
        :label="hasDraft ? 'Keep writing your review' : 'Review an apartment'"
        size="large"
        class="start"
        @click="showModal = true"
      />
    </div>
    <Message v-if="posted" severity="success">
      Thanks. Your review is live.
    </Message>
    <SearchBar class="search" @search="search" @ask="asked = true" @clear="clearSearch" />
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
h1 {
  max-width: 14em;
  margin-inline: auto;
  text-align: center;
  font-size: clamp(2.25rem, 6vw, 4.5rem);
  font-weight: 700;
  line-height: 1.3;
  letter-spacing: 0;
  margin-bottom: 2rem;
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

.start-glow {
  position: relative;
  isolation: isolate;
  width: fit-content;
  margin-inline: auto;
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

.p-message,
.search {
  margin-top: 3rem;
  margin-inline: auto;
}

/* A note about the search sits close under the search bar. */
.search ~ .p-message {
  margin-top: 1.5rem;
}

/* As wide as four full-size cards, so the heading lines up with the first card. */
section {
  max-width: 99rem;
  margin: 3rem auto 0;
}

h2 {
  margin-bottom: 1rem;
  font-size: 1.5rem;
  font-weight: 700;
  line-height: 1.2;
  letter-spacing: -0.01em;
}

/* The cards share the row and widen with the window up to a limit, then sit in the middle. One per row on a phone. */
.cards {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 1rem;
  padding: 0;
  list-style: none;
}

.cards li {
  flex: 1 1 13rem;
  max-width: 24rem;
  /* After a search the page stops with this much sky under the first row, so the row is seen to end. */
  scroll-margin-bottom: 1rem;
}
</style>
