<template>
  <main>
    <h1>My reviews</h1>
    <Message v-if="error" severity="error">{{ error }}</Message>
    <SignInNotice v-if="reviews === null"><strong>Sign in to see your reviews.</strong></SignInNotice>
    <p v-else-if="reviews?.length === 0">You haven’t reviewed a place yet.</p>
    <section v-for="review in reviews" :key="review.uid">
      <header>
        <h2>{{ review.address }}</h2>
        <Button label="Edit" icon="pi pi-pencil" severity="secondary" variant="text" @click="editing = review" />
        <Button label="Delete" icon="pi pi-trash" severity="secondary" variant="text" @click="deleting = review" />
      </header>
      <ReviewInFull :review="review" />
    </section>

    <CreateReviewModal
      :visible="editing !== null"
      :editing="editing"
      @update:visible="editing = $event ? editing : null"
      @submit="load"
    />

    <Dialog
      :visible="deleting !== null"
      modal
      header="Delete this review?"
      :style="{ width: 'min(26rem, calc(100vw - 1rem))' }"
      @update:visible="deleting = null"
    >
      <Message v-if="deleteError" severity="error">{{ deleteError }}</Message>
      <template #footer>
        <Button label="Cancel" severity="secondary" @click="deleting = null" />
        <Button label="Delete" severity="danger" @click="deleteIt" />
      </template>
    </Dialog>
  </main>
</template>

<script setup lang="ts">
import { ref, watch } from "vue";
import { storeToRefs } from "pinia";
import Button from "primevue/button";
import Dialog from "primevue/dialog";
import Message from "primevue/message";
import CreateReviewModal from "@/components/CreateReviewModal.vue";
import ReviewInFull from "@/components/ReviewInFull.vue";
import SignInNotice from "@/components/SignInNotice.vue";
import { useAuthStore } from "@/stores/auth";
import { deleteReview, fetchMyReviews, type MyReview } from "@/stores/review";

const { user } = storeToRefs(useAuthStore());

// Not set until the server has answered; null when it says nobody is signed in.
const reviews = ref<MyReview[] | null>();
const error = ref("");
// The review open in the review modal, and the one the Delete question is about.
const editing = ref<MyReview | null>(null);
const deleting = ref<MyReview | null>(null);
const deleteError = ref("");

async function load() {
  error.value = "";
  try {
    reviews.value = await fetchMyReviews();
  } catch (e) {
    error.value = e instanceof Error ? e.message : "Your reviews could not be loaded.";
  }
}

// Asked again whenever someone signs in or out: the server knows whose reviews to give.
watch(user, load, { immediate: true });

async function deleteIt() {
  deleteError.value = "";
  try {
    await deleteReview(deleting.value!.uid);
  } catch (e) {
    deleteError.value = e instanceof Error ? e.message : "Your review could not be deleted.";
    return;
  }
  deleting.value = null;
  await load();
}
</script>

<style scoped>
/* One column in the middle of the window, as wide as the review modal. */
main {
  width: 100%;
  max-width: 60rem;
  margin: 0 auto;
}

h1 {
  margin-bottom: 1.5rem;
  font-size: 2rem;
  line-height: 1.2;
}

/* A line between one review and the next. */
section {
  padding: 1.5rem 0;
  border-top: 1px solid var(--edge-faint);
  /* Beside a long review the scores stay in view, a little under the top of the window. */
  --scores-top: 1rem;
}

/* The address on the left; Edit and Delete at the right-hand end of its line,
   or on a line of their own under a long address on a narrow window. */
header {
  display: flex;
  flex-wrap: wrap;
  justify-content: flex-end;
  align-items: center;
  gap: 0.25rem;
  margin-bottom: 1rem;
}

h2 {
  flex: 1 1 20rem;
  font-size: 1.25rem;
  line-height: 1.3;
}
</style>
