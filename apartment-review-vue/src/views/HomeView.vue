<template>
  <main>
    <h1>Tell the next tenant <br />what it’s <span class="rainbow">really</span> like.</h1>
    <Button
      icon="pi pi-pencil"
      :label="hasDraft ? 'Keep writing your review' : 'Review an apartment'"
      size="large"
      class="start"
      @click="showModal = true"
    />
    <Message v-if="posted" severity="success">
      Thanks. Your review is live.
    </Message>
    <Message v-if="error" severity="error">{{ error }}</Message>
    <section v-if="recentApartments.length" aria-labelledby="recent-heading">
      <h2 id="recent-heading">Recently reviewed</h2>
      <ul class="cards">
        <li v-for="apartment in recentApartments" :key="apartment.uid">
          <ApartmentCard :apartment="apartment" />
        </li>
      </ul>
    </section>

    <CreateReviewModal ref="reviewModal" v-model:visible="showModal" @submit="showPostedReview" />
  </main>
</template>

<script setup lang="ts">
import { ref, onMounted, useTemplateRef, watch } from "vue";
import { useApartmentStore } from "@/stores/apartment";
import { storeToRefs } from "pinia";
import Button from "primevue/button";
import Message from "primevue/message";
import ApartmentCard from "@/components/ApartmentCard.vue";
import CreateReviewModal from "@/components/CreateReviewModal.vue";

// One row of cards on a computer. Each card with a photo is one counted request
// to Google per visitor, so this number is also what the photo allowance is spent on.
const RECENT_CARDS = 4;

const store = useApartmentStore();
const { recentApartments, error } = storeToRefs(store);
const showModal = ref(false);
const reviewModal = useTemplateRef("reviewModal");
// Checked only as the popup closes, so the button never changes its words in view.
const hasDraft = ref(false);
watch(showModal, (open) => {
  if (!open) hasDraft.value = Boolean(reviewModal.value?.hasDraft);
});
const posted = ref(false);

onMounted(() => {
  store.fetchRecentApartments(RECENT_CARDS);
});

function showPostedReview() {
  posted.value = true;
  store.fetchRecentApartments(RECENT_CARDS);
}
</script>

<style scoped>
h1 {
  max-width: 14em;
  font-size: clamp(2.25rem, 6vw, 3.75rem);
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
  background: linear-gradient(90deg, #ff5f6d, #ffb347, #ffe66d, #5ee27a, #4fc3f7, #b388ff);
  background-clip: text;
  -webkit-background-clip: text;
  color: transparent;
}

.start {
  padding: 1rem 1.75rem;
  font-size: 1.375rem;
}

.start :deep(.p-button-icon) {
  font-size: 1.25rem;
}

.p-message,
section {
  margin-top: 3rem;
}

h2 {
  margin-bottom: 1rem;
  font-size: 1.5rem;
  font-weight: 700;
  line-height: 1.2;
  letter-spacing: -0.01em;
}

/* Four across at full width, fewer as the window narrows, one per row on a phone. */
.cards {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(13rem, 1fr));
  gap: 1rem;
  padding: 0;
  list-style: none;
}
</style>
