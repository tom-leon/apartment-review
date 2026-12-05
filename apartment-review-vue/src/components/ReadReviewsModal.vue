<template>
  <Dialog
    :visible="apartment !== null"
    modal
    dismissableMask
    :header="shown && streetAddress(shown)"
    :style="{ width: 'min(64rem, calc(100vw - 1rem))', '--p-dialog-header-padding': '1.75rem 2rem 0.5rem' }"
    @update:visible="emit('close')"
  >
    <p v-if="shown" class="summary">
      <span v-if="suburbOf(shown)">{{ suburbOf(shown) }}</span>
      <span v-if="shown.average_score !== null">{{ shown.average_score }} / 100</span>
      <span>{{ shown.review_count }} {{ shown.review_count === 1 ? "review" : "reviews" }}</span>
    </p>
    <Message v-if="error" severity="error">{{ error }}</Message>

    <article v-for="review in reviews" :key="review.uid" class="review">
      <div class="scores">
        <template v-for="[label, rating] in RATINGS" :key="rating">
          <div v-if="review[rating] !== null" class="score" :style="{ '--score': scoreColor(review[rating]) }">
            <span>{{ label }}</span>
            <span class="bar"><span :style="{ width: `${review[rating]}%` }" /></span>
            <strong>{{ review[rating] }}</strong>
          </div>
        </template>
      </div>
      <div>
        <p class="words">{{ review.content }}</p>
        <small v-if="review.posted_on">Posted {{ day(review.posted_on) }}</small>
      </div>
    </article>
  </Dialog>
</template>

<script setup lang="ts">
import { ref, watch } from "vue";
import Dialog from "primevue/dialog";
import Message from "primevue/message";
import { streetAddress, suburbOf, type RecentApartment } from "@/stores/apartment";
import { fetchReviews, type Review } from "@/stores/review";
import { scoreColor } from "@/scoreColor";

const props = defineProps<{
  /** The apartment whose reviews to show; null keeps the modal closed. */
  apartment: RecentApartment | null;
}>();

const emit = defineEmits<{
  close: [];
}>();

// The same order as the form: the flat itself, what you hear in it, the area around it, then the landlord.
const RATINGS = [
  ["Condition", "condition_rating"],
  ["Quietness", "quietness_rating"],
  ["Location", "location_rating"],
  ["Landlord", "landlord_rating"],
] as const;

// The apartment last opened: it stays on screen while the modal fades out.
const shown = ref<RecentApartment>();
const reviews = ref<Review[]>([]);
const error = ref("");

watch(
  () => props.apartment,
  async (apartment) => {
    if (!apartment) return;
    shown.value = apartment;
    reviews.value = [];
    error.value = "";
    try {
      const fetched = await fetchReviews(apartment.uid);
      // Another apartment may have been opened while these were on their way.
      if (props.apartment === apartment) reviews.value = fetched;
    } catch (e) {
      error.value = e instanceof Error ? e.message : "The reviews could not be loaded.";
    }
  },
);

/** "2026-12-03" → "3 Dec 2026". Read as UTC, so the day is the same on every reader's clock. */
function day(postedOn: string) {
  return new Date(postedOn).toLocaleDateString("en-AU", {
    day: "numeric",
    month: "short",
    year: "numeric",
    timeZone: "UTC",
  });
}
</script>

<style scoped>
/* Close under the address (the modal's header gives up most of its bottom space): suburb, score and count on one line, parted by dots. */
.summary {
  display: flex;
  flex-wrap: wrap;
  gap: 0 0.5rem;
  margin-bottom: 1.5rem;
  color: var(--p-text-muted-color);
}

.summary span:not(:last-child)::after {
  content: "·";
  margin-left: 0.5rem;
}

/* Like the form: the scores on the left, the words on the right. */
.review {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 1.5rem 2rem;
  padding: 1.5rem 0;
  border-top: 1px solid var(--edge-faint);
}

.review:last-child {
  padding-bottom: 0;
}

/* The form's darker panel and its coloured bars, with nothing to drag.
   It keeps its own height, and stays in view beside a long review while that is read. */
.scores {
  position: sticky;
  top: 0;
  align-self: start;
  display: grid;
  gap: 1.25rem;
  padding: 1.25rem;
  border-radius: 8px;
  background: var(--well);
}

.score {
  display: grid;
  grid-template-columns: 6.5rem 1fr 2rem;
  gap: 1rem;
  align-items: center;
}

.bar {
  height: 6px;
  border-radius: 999px;
  background: var(--edge-faint);
}

.bar span {
  display: block;
  height: 100%;
  border-radius: inherit;
  background: var(--score);
}

.score strong {
  text-align: right;
  color: var(--score);
  font-variant-numeric: tabular-nums;
}

/* Line breaks stay as the reviewer typed them. */
.words {
  white-space: pre-line;
  overflow-wrap: anywhere;
  line-height: 1.6;
}

small {
  display: block;
  margin-top: 0.75rem;
  color: var(--p-text-muted-color);
  font-size: 0.875rem;
}

/* On a narrow window the words go under the scores. */
@media (max-width: 48rem) {
  .review {
    grid-template-columns: 1fr;
  }

  .scores {
    position: static;
  }
}
</style>
