<template>
  <Dialog
    v-model:visible="isVisible"
    modal
    dismissableMask
    header="Review an apartment"
    :style="{ width: 'min(60rem, calc(100vw - 1rem))' }"
  >
    <div class="report">
      <div class="field">
        <label for="address">Address</label>
        <AutoComplete
          id="address"
          v-model="address"
          :suggestions="filteredAddresses"
          optionLabel="display_name"
          @complete="searchAddress"
          placeholder="Start typing a street address"
          dropdown
        />
      </div>

      <div class="anonymity">
        <label for="unitNumber">Unit number (optional)</label>
        <InputText
          id="unitNumber"
          v-model="unitNumber"
          placeholder="e.g. 12A"
          aria-describedby="unitNumber-help"
        />
        <div class="check-row">
          <Checkbox v-model="showPostDate" inputId="showPostDate" binary />
          <label for="showPostDate">Share the date I posted this review</label>
        </div>
        <Message id="unitNumber-help" size="small" severity="secondary" variant="simple">
          Leave blank to stay anonymous 😉
        </Message>
        <Message v-if="showPostDate" class="date-caption" size="small" severity="secondary" variant="simple">
          Standing by your review. Respect 🫡
        </Message>
      </div>

      <Fieldset legend="Ratings">
        <div class="rating-row" :style="{ '--score': scoreColor(landlordRating) }">
          <label for="landlordRating">Landlord</label>
          <Slider v-model="landlordRating" :min="0" :max="100" :step="1" />
          <InputNumber v-model="landlordRating" :min="0" :max="100" :allowEmpty="false" :aria-label="`Landlord score`" />
        </div>
        <div class="rating-row" :style="{ '--score': scoreColor(locationRating) }">
          <label for="locationRating">Location</label>
          <Slider v-model="locationRating" :min="0" :max="100" :step="1" />
          <InputNumber v-model="locationRating" :min="0" :max="100" :allowEmpty="false" :aria-label="`Location score`" />
        </div>
        <div class="rating-row" :style="{ '--score': scoreColor(conditionRating) }">
          <label for="conditionRating">Condition</label>
          <Slider v-model="conditionRating" :min="0" :max="100" :step="1" />
          <InputNumber v-model="conditionRating" :min="0" :max="100" :allowEmpty="false" :aria-label="`Condition score`" />
        </div>
        <div class="rating-row" :style="{ '--score': scoreColor(quietnessRating) }">
          <label for="quietnessRating">Quietness</label>
          <Slider v-model="quietnessRating" :min="0" :max="100" :step="1" />
          <InputNumber v-model="quietnessRating" :min="0" :max="100" :allowEmpty="false" :aria-label="`Quietness score`" />
        </div>
      </Fieldset>

      <div class="field">
        <label for="review">Review</label>
        <Textarea
          id="review"
          v-keep-bottom-in-view
          v-model="reviewText"
          rows="5"
          maxlength="2000"
          placeholder="What should the next tenant know?"
        />
      </div>

      <div v-if="askedToSignIn && !user" class="field">
        <Message severity="info">
          Sign in to post. Your name is never shown with your review.
        </Message>
        <GoogleSignIn />
      </div>
      <Message v-if="error" severity="error">{{ error }}</Message>
    </div>

    <template #footer>
      <Button label="Cancel" severity="secondary" variant="outlined" @click="closeModal" />
      <Button label="Post review" :loading="posting" @click="submitReview" />
    </template>
  </Dialog>
</template>

<script setup lang="ts">
import { computed, ref, watch } from "vue";
import Dialog from "primevue/dialog";
import Fieldset from "primevue/fieldset";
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
import { postReview, type NewReview, type Place } from "@/stores/review";
import { storeToRefs } from "pinia";
import GoogleSignIn from "@/components/GoogleSignIn.vue";

const props = defineProps<{
  visible: boolean;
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
const landlordRating = ref(50);
const locationRating = ref(50);
const conditionRating = ref(50);
const quietnessRating = ref(50);
const reviewText = ref("");
const showPostDate = ref(false);
const filteredAddresses = ref<Place[]>([]);
const posting = ref(false);
const error = ref("");
// Set when "Post review" was pressed while signed out; the form keeps its values meanwhile.
const askedToSignIn = ref(false);

// True while something typed is waiting in the form, open or closed.
const hasDraft = computed(() => Boolean(address.value || unitNumber.value || reviewText.value));
defineExpose({ hasDraft });

// Score → hue on the colour wheel: red, orange, yellow, lime, green.
const SCORE_HUES = [
  [0, 0],
  [40, 25],
  [60, 48],
  [80, 85],
  [100, 140],
] as const;

/** The colour for a score: its band sets the family, the exact number the shade within it. Kept soft, a hint and not a verdict. */
function scoreColor(score: number) {
  const next = SCORE_HUES.findIndex(([stop]) => score <= stop) || 1;
  const [fromScore, fromHue] = SCORE_HUES[next - 1]!;
  const [toScore, toHue] = SCORE_HUES[next]!;
  const hue = fromHue + ((score - fromScore) / (toScore - fromScore)) * (toHue - fromHue);
  return `hsl(${hue.toFixed(1)} 40% 68%)`;
}

// While the review box is dragged taller, scroll the popup so the dragged edge stays in view.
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
    await postReview(data);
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
  landlordRating.value = 50;
  locationRating.value = 50;
  conditionRating.value = 50;
  quietnessRating.value = 50;
  reviewText.value = "";
  showPostDate.value = false;
  filteredAddresses.value = [];
  askedToSignIn.value = false;
  error.value = "";
}

async function searchAddress(event: { query: string }) {
  const query = event.query;

  if (!query || query.length < 3) {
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
.report {
  display: flex;
  flex-direction: column;
  gap: 1.25rem;
}

.field {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

label {
  font-weight: 600;
}

/* The two choices about staying anonymous share a line: a short unit box at the start, the date box at the end. */
.anonymity {
  display: grid;
  grid-template-columns: 10rem 1fr auto;
  gap: 0.5rem 1.5rem;
  align-items: center;
}

.anonymity > label {
  grid-column: 1 / -1;
}

.anonymity > #unitNumber-help {
  grid-column: 1 / 3;
}

.anonymity > .check-row,
.anonymity > .date-caption {
  grid-column: 3;
}

@media (max-width: 640px) {
  .anonymity {
    grid-template-columns: 1fr;
  }

  .anonymity > #unitNumber-help {
    grid-column: 1;
  }

  /* Keep the hint under the unit box it talks about. */
  .anonymity > .check-row,
  .anonymity > .date-caption {
    grid-column: 1;
    order: 1;
  }
}

.check-row {
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

/* The review box can be dragged taller, never wider or narrower. */
#review {
  resize: vertical;
}

.rating-row {
  display: grid;
  grid-template-columns: 8rem 1fr 3rem;
  gap: 1rem;
  align-items: center;
  padding: 0.375rem 0;
}

/* The track is only 3px tall: make the whole row height clickable. */
.rating-row .p-slider {
  cursor: pointer;
  --p-slider-range-background: var(--score);
}

/* The score reads as a plain number until it is clicked, then it is a box to type in. */
.rating-row :deep(.p-inputnumber-input) {
  width: 3rem;
  padding-inline: 0.25rem;
  text-align: center;
  color: var(--score);
}

.rating-row :deep(.p-inputnumber-input:not(:focus)) {
  border-color: transparent;
  background: transparent;
  cursor: pointer;
}

.rating-row .p-slider::before {
  content: "";
  position: absolute;
  inset: -12px 0;
}

/* Glide to a clicked spot; off while dragging so the handle keeps up with the mouse. */
.rating-row .p-slider[data-p-sliding="false"] :deep(.p-slider-handle),
.rating-row .p-slider[data-p-sliding="false"] :deep(.p-slider-range) {
  transition: all 0.4s cubic-bezier(0.22, 1, 0.36, 1);
}
</style>
