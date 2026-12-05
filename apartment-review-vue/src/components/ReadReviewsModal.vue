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

    <ReviewInFull v-for="review in reviews" :key="review.uid" :review="review" class="review" />
  </Dialog>
</template>

<script setup lang="ts">
import { ref, watch } from "vue";
import Dialog from "primevue/dialog";
import Message from "primevue/message";
import { streetAddress, suburbOf, type RecentApartment } from "@/stores/apartment";
import { fetchReviews, type Review } from "@/stores/review";
import ReviewInFull from "@/components/ReviewInFull.vue";

const props = defineProps<{
  /** The apartment whose reviews to show; null keeps the modal closed. */
  apartment: RecentApartment | null;
}>();

const emit = defineEmits<{
  close: [];
}>();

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

/* A line between one review and the next. */
.review {
  padding: 1.5rem 0;
  border-top: 1px solid var(--edge-faint);
}

.review:last-child {
  padding-bottom: 0;
}
</style>
