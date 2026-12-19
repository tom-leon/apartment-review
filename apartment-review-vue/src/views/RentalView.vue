<template>
  <main>
    <Message v-if="error" severity="error">{{ error }}</Message>
    <template v-else-if="rental">
      <h1>{{ streetAddress(rental) }}</h1>
      <p class="summary">
        <span v-if="suburbOf(rental)">{{ suburbOf(rental) }}</span>
        <span v-if="rental.average_score !== null">{{ rental.average_score }} / 100</span>
        <span>{{ rental.review_count }} {{ rental.review_count === 1 ? "review" : "reviews" }}</span>
      </p>
      <ReviewInFull v-for="review in rental.reviews" :key="review.uid" :review="review" class="review" />
    </template>
    <template v-else-if="rental === null">
      <h1>No reviews at this address</h1>
      <p class="summary">Nobody has reviewed a rental with this address yet.</p>
      <RouterLink to="/" class="back">See recently reviewed rentals</RouterLink>
    </template>
  </main>
</template>

<script setup lang="ts">
import { ref, watch } from "vue";
import Message from "primevue/message";
import ReviewInFull from "@/components/ReviewInFull.vue";
import { streetAddress, suburbOf } from "@/stores/apartment";
import { fetchRental, type Rental } from "@/stores/review";

const props = defineProps<{
  /** The address words in the page's address: /rental/<slug>. */
  slug: string;
}>();

// Not set until the server has answered; null when it has no reviewed rental at this address.
const rental = ref<Rental | null>();
const error = ref("");

watch(
  () => props.slug,
  async (slug) => {
    rental.value = undefined;
    error.value = "";
    try {
      rental.value = await fetchRental(slug);
    } catch (e) {
      error.value = e instanceof Error ? e.message : "The reviews could not be loaded.";
      return;
    }
    // The words in the browser tab: "12 Brunswick Street, Fitzroy Victoria 3065 reviews – Dear Next Tenant".
    if (rental.value) {
      const address = [streetAddress(rental.value), suburbOf(rental.value)].filter(Boolean).join(", ");
      document.title = `${address} reviews – Dear Next Tenant`;
    }
  },
  { immediate: true },
);
</script>

<style scoped>
/* One column in the middle of the window, as wide as the review modal. */
main {
  width: 100%;
  max-width: 60rem;
  margin: 0 auto;
  /* Beside a long review the scores stay in view, a little under the top of the window. */
  --scores-top: 1rem;
}

h1 {
  font-size: 2rem;
  line-height: 1.2;
  overflow-wrap: anywhere;
}

/* Under the address, as in the read modal: suburb, score and count on one line, parted by dots. */
.summary {
  display: flex;
  flex-wrap: wrap;
  gap: 0 0.5rem;
  margin: 0.5rem 0 1.5rem;
  color: var(--p-text-muted-color);
}

.summary span:not(:last-child)::after {
  content: "·";
  margin-left: 0.5rem;
}

/* A line between one review and the next. */
.review {
  padding: 1.5rem 0;
  border-top: 1px solid var(--edge-faint);
}

/* The footer's link colours: pale at rest, the text colour under the pointer. */
.back {
  color: var(--p-surface-100);
  font-weight: 600;
  text-decoration: none;
}

.back:hover {
  color: var(--p-surface-0);
}
</style>
