<template>
  <article class="review">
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
</template>

<script setup lang="ts">
import type { Review } from "@/stores/review";
import { scoreColor } from "@/scoreColor";

defineProps<{
  review: Review;
}>();

// The same order as the form: the flat itself, what you hear in it, the area around it, then the landlord.
const RATINGS = [
  ["Condition", "condition_rating"],
  ["Quietness", "quietness_rating"],
  ["Location", "location_rating"],
  ["Landlord", "landlord_rating"],
] as const;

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
/* Like the form: the scores on the left, the words on the right. */
.review {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 1.5rem 2rem;
}

/* The form's darker panel and its coloured bars, with nothing to drag.
   It keeps its own height, and stays in view beside a long review while that is read. */
.scores {
  position: sticky;
  top: var(--scores-top, 0);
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
