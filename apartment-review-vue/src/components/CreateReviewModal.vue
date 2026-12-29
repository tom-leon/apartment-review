<template>
  <Dialog
    v-model:visible="isVisible"
    modal
    dismissableMask
    :header="editing ? 'Edit your review' : 'Review a rental'"
    class="review-modal"
    :style="{ width: 'min(64rem, calc(100vw - 1rem))' }"
  >
    <div class="report">
      <!-- An edit changes the scores and the words only: the address is shown, not asked for. -->
      <p v-if="editing" class="edited-place">{{ editing.address }}</p>
      <!-- The unit is part of the address, so the two share a line. -->
      <div v-if="!editing" class="place">
        <div class="field">
          <label for="address">Address</label>
          <!-- autofocus: the modal opens with the cursor in this box, not on the close button. -->
          <AutoComplete
            id="address"
            v-model="address"
            :suggestions="filteredAddresses"
            optionLabel="display_name"
            @complete="searchAddress"
            placeholder="Start typing a street address"
            fluid
            :pt="{ pcInputText: { root: { autofocus: true } } }"
          />
        </div>

        <div class="field">
          <label for="unitNumber">Unit number <span class="optional">(optional)</span></label>
          <InputText id="unitNumber" v-model="unitNumber" placeholder="e.g. 12A" />
        </div>
      </div>

      <div v-if="!editing" class="field date">
        <div class="check-row">
          <Checkbox v-model="showPostDate" inputId="showPostDate" binary />
          <label for="showPostDate">Share the date I posted this review</label>
        </div>
        <Message v-if="showPostDate" size="small" severity="secondary" variant="simple">
          Standing by your review. Respect 🫡
        </Message>
      </div>

      <fieldset class="ratings">
        <legend>Ratings</legend>
        <!-- From the flat outward: the flat itself, what you hear in it, the area around it, then the landlord. -->
        <div class="rating-panel">
          <div class="rating-row" :style="{ '--score': scoreColor(conditionRating) }">
            <label for="conditionRating">Condition</label>
            <div class="track">
              <Slider :modelValue="conditionRating" @update:modelValue="conditionRating = nearestFive($event)" :min="0" :max="100" :step="5" />
              <InputNumber v-model="conditionRating" :min="0" :max="100" :allowEmpty="false" :aria-label="`Condition score`" />
            </div>
          </div>
          <div class="rating-row" :style="{ '--score': scoreColor(quietnessRating) }">
            <label for="quietnessRating">Quietness</label>
            <div class="track">
              <Slider :modelValue="quietnessRating" @update:modelValue="quietnessRating = nearestFive($event)" :min="0" :max="100" :step="5" />
              <InputNumber v-model="quietnessRating" :min="0" :max="100" :allowEmpty="false" :aria-label="`Quietness score`" />
            </div>
          </div>
          <div class="rating-row" :style="{ '--score': scoreColor(locationRating) }">
            <label for="locationRating">Location</label>
            <div class="track">
              <Slider :modelValue="locationRating" @update:modelValue="locationRating = nearestFive($event)" :min="0" :max="100" :step="5" />
              <InputNumber v-model="locationRating" :min="0" :max="100" :allowEmpty="false" :aria-label="`Location score`" />
            </div>
          </div>
          <div class="rating-row" :style="{ '--score': scoreColor(landlordRating) }">
            <label for="landlordRating">Landlord</label>
            <div class="track">
              <Slider :modelValue="landlordRating" @update:modelValue="landlordRating = nearestFive($event)" :min="0" :max="100" :step="5" />
              <InputNumber v-model="landlordRating" :min="0" :max="100" :allowEmpty="false" :aria-label="`Landlord score`" />
            </div>
          </div>
        </div>
      </fieldset>

      <div class="field write">
        <label for="review">Review</label>
        <Textarea
          id="review"
          v-keep-bottom-in-view
          v-model="reviewText"
          rows="5"
        />
        <small v-if="reviewText.length >= REVIEW_LIMIT - 200" class="count" :class="{ over: tooLong }">
          {{ reviewText.length }} / {{ REVIEW_LIMIT }}
        </small>
      </div>
    </div>

    <template #footer>
      <!-- What stops the review from posting shows in the button row, where "Post review" was just pressed. -->
      <Message v-if="error" severity="error" class="blocker">{{ error }}</Message>
      <SignInNotice v-else-if="askedToSignIn && !user" class="blocker">
        <strong>Sign in to post.</strong> Your name is never shown with your review.
      </SignInNotice>
      <Button label="Cancel" severity="secondary" variant="text" @click="closeModal" />
      <Button :label="editing ? 'Save changes' : 'Post review'" :loading="posting" :disabled="tooLong" @click="submitReview" />
    </template>
  </Dialog>
</template>

<script setup lang="ts">
import { computed, ref, watch } from "vue";
import Dialog from "primevue/dialog";
import AutoComplete from "primevue/autocomplete";
import InputText from "primevue/inputtext";
import InputNumber from "primevue/inputnumber";
import Textarea from "primevue/textarea";
import Slider from "primevue/slider";
import Checkbox from "primevue/checkbox";
import Button from "primevue/button";
import Message from "primevue/message";
import { useAuthStore } from "@/stores/auth";
import { postReview, SignInNeeded, updateReview, type MyReview, type NewReview, type Place } from "@/stores/review";
import { storeToRefs } from "pinia";
import SignInNotice from "@/components/SignInNotice.vue";
import { scoreColor } from "@/scoreColor";

const props = defineProps<{
  visible: boolean;
  /** One of the visitor's own reviews: the modal then changes that review instead of posting a new one. */
  editing?: MyReview | null;
}>();

const emit = defineEmits<{
  (e: "update:visible", value: boolean): void;
  /** The review has been saved. */
  (e: "submit", data: NewReview): void;
}>();

const { user } = storeToRefs(useAuthStore());

const isVisible = ref(props.visible);
// The picked search result, or plain text while the visitor is still typing.
const address = ref<Place | string>("");
const unitNumber = ref("");
const landlordRating = ref(100);
const locationRating = ref(100);
const conditionRating = ref(100);
const quietnessRating = ref(100);
const reviewText = ref("");
const showPostDate = ref(false);
const filteredAddresses = ref<Place[]>([]);
const posting = ref(false);
const error = ref("");
// Set when the API wants a sign-in before it posts; the form keeps its values meanwhile.
const askedToSignIn = ref(false);

// True while something typed or a moved score is waiting in the form, open or closed.
const hasDraft = computed(
  () =>
    Boolean(address.value || unitNumber.value || reviewText.value) ||
    [landlordRating, locationRating, conditionRating, quietnessRating].some((r) => r.value !== 100),
);
defineExpose({ hasDraft });

/** The bar stops at every 5, also after a score in between was typed in. */
function nearestFive(score: number | number[]) {
  return Math.round((score as number) / 5) * 5;
}

// The most characters a review can have (the server refuses more). More can be typed, but not posted.
const REVIEW_LIMIT = 2000;
const tooLong = computed(() => reviewText.value.length > REVIEW_LIMIT);

// While the review box is dragged taller, scroll the modal so the dragged edge stays in view.
const vKeepBottomInView = {
  mounted(box: HTMLElement) {
    let height = box.offsetHeight;
    new ResizeObserver(() => {
      const scroller = box.closest(".p-dialog-content");
      if (scroller && box.offsetHeight > height) {
        const hidden = box.getBoundingClientRect().bottom - scroller.getBoundingClientRect().bottom;
        if (hidden > 0) scroller.scrollTop += hidden;
      }
      height = box.offsetHeight;
    }).observe(box);
  },
};

watch(
  () => props.visible,
  (newVal) => {
    isVisible.value = newVal;
  }
);

watch(isVisible, (newVal) => {
  emit("update:visible", newVal);
});

// An edit opens with the review as it stands.
watch(
  () => props.editing,
  (review) => {
    if (!review) return;
    // Stands in for the picked address, which an edit does not change.
    address.value = { osm_type: "", osm_id: 0, display_name: review.address, address: {} };
    conditionRating.value = review.condition_rating ?? 100;
    quietnessRating.value = review.quietness_rating ?? 100;
    locationRating.value = review.location_rating ?? 100;
    landlordRating.value = review.landlord_rating ?? 100;
    reviewText.value = review.content ?? "";
  },
);

function closeModal() {
  isVisible.value = false;
  resetForm();
}

async function submitReview() {
  if (typeof address.value === "string") {
    error.value = "Pick the address from the list.";
    return;
  }
  const data = {
    place: address.value,
    landlordRating: landlordRating.value,
    locationRating: locationRating.value,
    conditionRating: conditionRating.value,
    quietnessRating: quietnessRating.value,
    reviewText: reviewText.value,
    unitNumber: unitNumber.value.trim(),
    showPostDate: showPostDate.value,
  };

  posting.value = true;
  error.value = "";
  try {
    await (props.editing ? updateReview(props.editing.uid, data) : postReview(data));
  } catch (e) {
    // The form stays open with what was typed, so the visitor can try again.
    if (e instanceof SignInNeeded) {
      // Also when a sign-in has run out: the page still thought it was good.
      user.value = null;
      askedToSignIn.value = true;
    } else {
      error.value = e instanceof Error ? e.message : "Your review could not be saved.";
    }
    return;
  } finally {
    posting.value = false;
  }
  emit("submit", data);
  closeModal();
}

function resetForm() {
  address.value = "";
  unitNumber.value = "";
  landlordRating.value = 100;
  locationRating.value = 100;
  conditionRating.value = 100;
  quietnessRating.value = 100;
  reviewText.value = "";
  showPostDate.value = false;
  filteredAddresses.value = [];
  askedToSignIn.value = false;
  error.value = "";
}

async function searchAddress(event: { query: string }) {
  const query = event.query;

  if (!query || query.length < 2) {
    filteredAddresses.value = [];
    return;
  }

  try {
    // Using Nominatim (OpenStreetMap) - Focused on Australian addresses
    const response = await fetch(
      `https://nominatim.openstreetmap.org/search?` +
        `format=json&q=${encodeURIComponent(query)}&` +
        `countrycodes=au&` +
        `addressdetails=1&limit=5`
    );

    if (!response.ok) throw new Error("Failed to fetch addresses");

    filteredAddresses.value = await response.json();
  } catch (error) {
    console.error("Address search error:", error);
    filteredAddresses.value = [];
  }
}
</script>

<style scoped>
/* A sunset, navy down to burnt orange, with thick cream lines. PrimeVue's parts take their colours from these. */
:global(.p-dialog.review-modal) {
  --line: 3px;
  --line-color: var(--retro-cream);
  --p-dialog-background: var(--dusk);
  --p-dialog-color: var(--retro-cream);
  --p-dialog-border-color: var(--line-color);
  --p-dialog-border-radius: 16px;
  /* The bottom of the header is the sunset stripe. */
  --p-dialog-header-padding: 1rem 2rem calc(0.875rem + 20px);
  --p-dialog-content-padding: 1.25rem 2rem;
  --p-dialog-footer-padding: 1rem 2rem;
  --p-text-muted-color: var(--retro-soft);
  --p-inputtext-placeholder-color: var(--retro-soft);
  --p-message-secondary-simple-color: var(--retro-soft);
  --p-inputtext-background: var(--field);
  --p-inputtext-border-color: var(--line-color);
  --p-inputtext-hover-border-color: var(--line-color);
  --p-inputtext-focus-border-color: var(--line-color);
  --p-inputtext-border-radius: 10px;
  --p-inputtext-padding-y: 0.75rem;
  --p-inputtext-padding-x: 1rem;
  --p-textarea-background: var(--field);
  --p-textarea-border-color: var(--line-color);
  --p-textarea-hover-border-color: var(--line-color);
  --p-textarea-focus-border-color: var(--line-color);
  --p-textarea-border-radius: 12px;
  --p-textarea-padding-y: 0.75rem;
  --p-textarea-padding-x: 1rem;
  --p-checkbox-width: 1.625rem;
  --p-checkbox-height: 1.625rem;
  --p-checkbox-border-radius: 7px;
  --p-checkbox-background: var(--field);
  --p-checkbox-border-color: var(--line-color);
  --p-checkbox-hover-border-color: var(--line-color);
  --p-button-text-secondary-color: var(--retro-cream);
  --p-button-primary-background: var(--mustard);
  --p-button-primary-hover-background: var(--mustard-hover);
  --p-button-primary-active-background: var(--mustard-hover);
  --p-message-border-width: var(--line);
  --p-message-error-background: var(--blocked-fill);
  --p-message-error-border-color: var(--blocked-edge);
  --p-message-error-color: var(--blocked);
  --p-message-error-shadow: none;
  /* The sign-in notice sits on the orange end: dark behind it keeps its gold words readable. */
  --notice-fill: var(--field);
  border-width: var(--line);
  /* Nearly the whole window, so the form fits a laptop screen without a scroll bar. */
  max-height: calc(100% - 1rem);
}

:global(.review-modal .p-dialog-header) {
  background: var(--sunset) bottom / 100% 20px no-repeat;
}

/* The address runs across the top; under it the ratings and the review sit side by side. */
.report {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 1.125rem 2rem;
}

/* The boxes you type in have the modal's thick cream line. */
.report :deep(.p-inputtext) {
  border-width: var(--line);
}

/* The optional ones (unit number, tick box, review) have a thin line. */
#unitNumber,
#review,
.report :deep(.p-checkbox-box) {
  border-width: 1px;
}

/* As tall as the address box beside it, whose line is thicker. */
#unitNumber {
  flex: 1;
}

.report > * {
  grid-column: 1 / -1;
}

.report > .ratings {
  grid-column: 1;
}

.report > .write {
  grid-column: 2;
}

.field {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

label,
legend {
  font-size: 0.9375rem;
  font-weight: 600;
}

.optional {
  font-weight: 400;
  color: var(--p-text-muted-color);
}

.edited-place {
  color: var(--p-text-muted-color);
}

.place {
  display: grid;
  grid-template-columns: 1fr 11rem;
  gap: 1rem;
}

.check-row {
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

/* A choice, not a heading: plain weight. */
.check-row label {
  font-size: 1rem;
  font-weight: 400;
}

/* The caption sits beside the tick box, so ticking it does not make the modal taller (which brought up a scroll bar). */
.date {
  flex-direction: row;
  flex-wrap: wrap;
  align-items: center;
  column-gap: 1rem;
}

/* The review box is as tall as the ratings beside it, and can be dragged taller, never wider or narrower. */
#review {
  flex: 1 0 auto;
  resize: vertical;
}

/* Under the review box, at its right edge. */
.count {
  margin-top: -0.25rem;
  align-self: flex-end;
  color: var(--p-text-muted-color);
  font-size: 0.875rem;
  font-variant-numeric: tabular-nums;
}

.count.over {
  color: var(--blocked-fill);
  font-weight: 600;
}

.ratings {
  min-width: 0;
  padding: 0;
  border: 0;
}

.ratings legend {
  padding: 0 0 0.5rem;
}

/* The four sliders share a darker panel, where the score colours stand out. */
.rating-panel {
  padding: 0 1.25rem;
  border-radius: 12px;
  border: var(--line) solid var(--line-color);
  background: var(--field);
  --p-slider-track-size: 6px;
  --p-slider-track-background: var(--track);
  --p-slider-handle-width: 20px;
  --p-slider-handle-height: 20px;
  --p-slider-handle-content-width: 10px;
  --p-slider-handle-content-height: 10px;
  --p-slider-handle-content-background: var(--retro-cream);
  --p-slider-handle-content-hover-background: var(--retro-cream);
}

.rating-row {
  display: grid;
  grid-template-columns: 6.5rem 1fr;
  gap: 1rem;
  align-items: center;
  padding: 0.5rem 0;
}

.rating-row + .rating-row {
  border-top: var(--line) solid var(--line-color);
}

.rating-row label {
  font-size: 1rem;
  font-weight: 400;
}

/* On a narrow window the review goes under the ratings. */
@media (max-width: 48rem) {
  .report {
    grid-template-columns: 1fr;
  }

  .report > .write {
    grid-column: 1;
  }
}

@media (max-width: 30rem) {
  .place {
    grid-template-columns: 1fr;
  }

  #unitNumber {
    width: 10rem;
  }

  .rating-row {
    grid-template-columns: 5.5rem 1fr;
  }
}

/* Only the review modal scrolls: a line shows where the form passes under the buttons. */
:global(.review-modal .p-dialog-footer) {
  gap: 0.75rem;
  border-top: var(--line) solid var(--line-color);
  /* On a narrow window the error or notice gets a line of its own above the buttons. */
  flex-wrap: wrap;
  align-items: center;
}

/* The error or notice starts at the form's left edge; the buttons stay on the right. */
.blocker {
  margin-right: auto;
  border-width: var(--line);
  /* The error's line is an outline: kept inside the box, so its edge lines up with the form. */
  outline-offset: calc(-1 * var(--line));
}

:global(.p-dialog.review-modal .p-dialog-footer > .p-button) {
  border: var(--line) solid var(--line-color);
  border-radius: 10px;
}

/* The score sits at the end of its slider. */
.track {
  display: flex;
  align-items: center;
  gap: 1.5rem;
}

/* The track is only 6px tall: make the whole row height clickable. */
.rating-row .p-slider {
  flex: 1;
  cursor: pointer;
  --p-slider-range-background: var(--score);
  --p-slider-handle-background: var(--score);
  --p-slider-handle-hover-background: var(--score);
}

/* The score reads as a plain number until it is clicked, then it is a box to type in. */
.rating-row :deep(.p-inputnumber-input) {
  width: 3.5rem;
  padding: 0.125rem 0.25rem;
  text-align: center;
  color: var(--star);
  background: var(--field);
  font-size: 1.25rem;
  font-weight: 700;
  font-variant-numeric: tabular-nums;
}

.rating-row :deep(.p-inputnumber-input:not(:focus)) {
  border-color: transparent;
  background: transparent;
  cursor: pointer;
}

.rating-row .p-slider::before {
  content: "";
  position: absolute;
  /* Also 10px past each end, where the handle sits at 0 and 100: a click there reaches them. */
  inset: -13px -10px;
}

/* Glide to a clicked spot; off while dragging so the handle keeps up with the mouse. */
.rating-row .p-slider[data-p-sliding="false"] :deep(.p-slider-handle),
.rating-row .p-slider[data-p-sliding="false"] :deep(.p-slider-range) {
  transition: all 0.4s cubic-bezier(0.22, 1, 0.36, 1);
}
</style>
