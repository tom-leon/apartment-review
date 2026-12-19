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
              <InputNumber :style="{ left: `${conditionRating}%` }" v-model="conditionRating" :min="0" :max="100" :allowEmpty="false" :aria-label="`Condition score`" />
            </div>
          </div>
          <div class="rating-row" :style="{ '--score': scoreColor(quietnessRating) }">
            <label for="quietnessRating">Quietness</label>
            <div class="track">
              <Slider :modelValue="quietnessRating" @update:modelValue="quietnessRating = nearestFive($event)" :min="0" :max="100" :step="5" />
              <InputNumber :style="{ left: `${quietnessRating}%` }" v-model="quietnessRating" :min="0" :max="100" :allowEmpty="false" :aria-label="`Quietness score`" />
            </div>
          </div>
          <div class="rating-row" :style="{ '--score': scoreColor(locationRating) }">
            <label for="locationRating">Location</label>
            <div class="track">
              <Slider :modelValue="locationRating" @update:modelValue="locationRating = nearestFive($event)" :min="0" :max="100" :step="5" />
              <InputNumber :style="{ left: `${locationRating}%` }" v-model="locationRating" :min="0" :max="100" :allowEmpty="false" :aria-label="`Location score`" />
            </div>
          </div>
          <div class="rating-row" :style="{ '--score': scoreColor(landlordRating) }">
            <label for="landlordRating">Landlord</label>
            <div class="track">
              <Slider :modelValue="landlordRating" @update:modelValue="landlordRating = nearestFive($event)" :min="0" :max="100" :step="5" />
              <InputNumber :style="{ left: `${landlordRating}%` }" v-model="landlordRating" :min="0" :max="100" :allowEmpty="false" :aria-label="`Landlord score`" />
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

      <Message v-if="error" severity="error">{{ error }}</Message>
    </div>

    <template #footer>
      <!-- The notice to sign in shows in the button row, where "Post review" was just pressed. -->
      <SignInNotice v-if="askedToSignIn && !user" class="sign-in">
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
import { useApartmentStore } from "@/stores/apartment";
import { useAuthStore } from "@/stores/auth";
import { postReview, updateReview, type MyReview, type NewReview, type Place } from "@/stores/review";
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

const apartmentStore = useApartmentStore();
const { apartments } = storeToRefs(apartmentStore);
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
// Set when "Post review" was pressed while signed out; the form keeps its values meanwhile.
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
  if (!user.value) {
    askedToSignIn.value = true;
    return;
  }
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
    error.value = e instanceof Error ? e.message : "Your review could not be saved.";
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
    // For Google Maps, replace with Google Places API
    const response = await fetch(
      `https://nominatim.openstreetmap.org/search?` +
        `format=json&q=${encodeURIComponent(query)}&` +
        `countrycodes=au&` +
        `addressdetails=1&limit=5`,
      {
        headers: {
          "User-Agent": "ApartmentReviewApp/1.0",
        },
      }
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
/* The address runs across the top; under it the ratings and the review sit side by side. */
.report {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 1.5rem 2rem;
  /* The boxes are dark glass with a thin pale edge, like the search bar on the home page. */
  --p-inputtext-background: var(--field);
  --p-inputtext-border-color: var(--edge);
  --p-inputtext-hover-border-color: var(--edge-strong);
  --p-inputtext-focus-border-color: var(--edge-focus);
  --p-inputtext-border-radius: 8px;
  --p-inputtext-padding-y: 0.75rem;
  --p-inputtext-padding-x: 1rem;
  --p-textarea-background: var(--field);
  --p-textarea-border-color: var(--edge);
  --p-textarea-hover-border-color: var(--edge-strong);
  --p-textarea-focus-border-color: var(--edge-focus);
  --p-textarea-border-radius: 8px;
  --p-textarea-padding-y: 0.75rem;
  --p-textarea-padding-x: 1rem;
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
  color: var(--p-red-400);
}

.ratings {
  min-width: 0;
  padding: 0;
  border: 0;
}

.ratings legend {
  padding: 0 0 0.5rem;
}

/* The four sliders share a darker panel instead of a frame line. */
.rating-panel {
  /* Wider on the right: at 100 the score's typing box hangs past the end of the track. */
  padding: 0.25rem 1.75rem 1.25rem 1.25rem;
  border-radius: 8px;
  background: var(--well);
}

.rating-row {
  display: grid;
  grid-template-columns: 6.5rem 1fr;
  gap: 1rem;
  align-items: center;
  padding: 1.75rem 0 0.375rem;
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

/* Only the review modal scrolls: a thin line shows where the form passes under the buttons. */
:global(.review-modal .p-dialog-footer) {
  padding-top: 1rem;
  border-top: 1px solid var(--edge-faint);
  /* On a narrow window the notice to sign in gets a line of its own above the buttons. */
  flex-wrap: wrap;
  align-items: center;
}

/* The notice starts at the form's left edge; the buttons stay on the right. */
.sign-in {
  margin-right: auto;
}

/* The score rides above the slider handle, so it moves as the handle moves. */
.track {
  position: relative;
}

.track .p-inputnumber {
  position: absolute;
  bottom: 0.75rem;
  transform: translateX(-50%);
}

/* The track is only 3px tall: make the whole row height clickable. */
.rating-row .p-slider {
  cursor: pointer;
  --p-slider-range-background: var(--score);
}

/* The score reads as a plain number until it is clicked, then it is a box to type in. */
.rating-row :deep(.p-inputnumber-input) {
  width: 3rem;
  padding: 0.125rem 0.25rem;
  text-align: center;
  color: var(--score);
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
  inset: -12px -10px;
}

/* Glide to a clicked spot; off while dragging so the handle keeps up with the mouse. */
.rating-row .p-slider[data-p-sliding="false"] :deep(.p-slider-handle),
.rating-row .p-slider[data-p-sliding="false"] :deep(.p-slider-range),
.track:has(.p-slider[data-p-sliding="false"]) .p-inputnumber {
  transition: all 0.4s cubic-bezier(0.22, 1, 0.36, 1);
}
</style>
