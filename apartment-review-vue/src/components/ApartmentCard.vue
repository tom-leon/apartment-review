<template>
  <Card class="apartment-card">
    <template #header>
      <div class="photo">
        <template v-if="showPhoto">
          <img
            :src="apartment.photo_url ?? undefined"
            :alt="`Street view of ${address}`"
            loading="lazy"
            @error="photoFailed = true"
          />
          <span class="photo-credit">Google Maps</span>
        </template>
        <div v-else class="photo-placeholder" aria-hidden="true">
          <i class="pi pi-building" />
        </div>
      </div>
    </template>
    <template #title>
      <h3 class="address">
        <!-- The whole card is this link: its ::after covers the card. A plain click opens the
             reviews here; a new tab, a share or Google follows it to the rental's own page. -->
        <a v-if="apartment.slug" :href="rentalPage(apartment)" @click.exact.prevent="emit('open')">
          {{ address }}
        </a>
        <button v-else type="button" @click="emit('open')">{{ address }}</button>
      </h3>
    </template>
    <template v-if="suburb" #subtitle>
      <span class="suburb">{{ suburb }}</span>
    </template>
    <template #content>
      <p class="rating">
        <span
          v-if="apartment.average_score !== null"
          class="score"
          :aria-label="`Average score ${apartment.average_score} out of 100`"
        >
          <strong>{{ apartment.average_score }}</strong> / 100
        </span>
        <span class="review-count">{{ reviewCount }}</span>
      </p>
      <p v-if="apartment.latest_review_text" class="quote">
        “{{ apartment.latest_review_text }}”
      </p>
    </template>
  </Card>
</template>

<script setup lang="ts">
import { computed, ref } from "vue";
import Card from "primevue/card";
import { rentalPage, streetAddress, suburbOf, type RecentApartment } from "@/stores/apartment";

const props = defineProps<{
  apartment: RecentApartment;
}>();

const emit = defineEmits<{
  /** The card was clicked: show this apartment's reviews. */
  open: [];
}>();

// Google answers 404 where it has no street photo; the image then fails to load.
const photoFailed = ref(false);
const showPhoto = computed(
  () => props.apartment.photo_url !== null && !photoFailed.value
);

const address = computed(() => streetAddress(props.apartment));
const suburb = computed(() => suburbOf(props.apartment));

const reviewCount = computed(() =>
  props.apartment.review_count === 1
    ? "1 review"
    : `${props.apartment.review_count} reviews`
);
</script>

<style scoped>
.apartment-card {
  position: relative;
  height: 100%;
  overflow: hidden;
  transition: box-shadow 0.2s;
}

/* The thin edge brightens under the pointer, and more when reached with the keyboard, like the search bar. */
.apartment-card:hover {
  box-shadow: 0 0 0 1px var(--edge-strong);
}

.apartment-card:has(:focus-visible) {
  box-shadow: 0 0 0 1px var(--edge-focus);
}

.address :is(a, button) {
  padding: 0;
  border: 0;
  outline: 0;
  background: none;
  color: inherit;
  font: inherit;
  text-align: left;
  text-decoration: none;
  cursor: pointer;
}

.address :is(a, button)::after {
  content: "";
  position: absolute;
  inset: 0;
}

.apartment-card :deep(.p-card-body) {
  gap: 0.25rem;
  padding: 1rem;
}

.apartment-card :deep(.p-card-caption) {
  gap: 0.25rem;
}

.photo {
  position: relative;
  aspect-ratio: 16 / 10;
  background: var(--p-surface-800);
}

.photo img {
  display: block;
  width: 100%;
  height: 100%;
  object-fit: cover;
}

/* Top corner, so it never covers the mark Google prints along the photo's bottom edge. */
.photo-credit {
  position: absolute;
  top: 0.5rem;
  right: 0.5rem;
  padding: 0.125rem 0.375rem;
  border-radius: 4px;
  background: color-mix(in srgb, var(--navy-0) 85%, transparent);
  color: var(--p-surface-950);
  font-size: 0.6875rem;
  line-height: 1.4;
}

.photo-placeholder {
  display: grid;
  place-items: center;
  height: 100%;
  color: var(--p-text-muted-color);
}

.photo-placeholder .pi {
  font-size: 2.5rem;
}

.address {
  font-size: 1rem;
  font-weight: 600;
  line-height: 1.3;
  overflow-wrap: anywhere;
}

.suburb {
  font-size: 0.875rem;
}

.rating {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 0.5rem;
  font-size: 0.875rem;
  color: var(--p-text-muted-color);
}

.score strong {
  font-size: 1.5rem;
  font-weight: 700;
  font-variant-numeric: tabular-nums;
  color: var(--p-text-color);
}

.quote {
  display: -webkit-box;
  margin-top: 0.5rem;
  overflow: hidden;
  font-size: 0.9375rem;
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 2;
  line-clamp: 2;
}
</style>
