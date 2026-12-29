<script setup lang="ts">
import { nextTick, onMounted, ref } from "vue";
import { storeToRefs } from "pinia";
import { useRouter } from "vue-router";
import Button from "primevue/button";
import Dialog from "primevue/dialog";
import Menu from "primevue/menu";
import Message from "primevue/message";
import GoogleSignIn from "@/components/GoogleSignIn.vue";
import NightSky from "@/components/NightSky.vue";
import SiteFooter from "@/components/SiteFooter.vue";
import { useAuthStore } from "@/stores/auth";
import { useFeatureStore } from "@/stores/features";

const auth = useAuthStore();
const features = useFeatureStore();
const { user } = storeToRefs(auth);
const router = useRouter();

const menu = ref<InstanceType<typeof Menu>>();
const askingToDelete = ref(false);
const deleteError = ref("");

const choices = [
  { label: "My reviews", command: () => router.push("/my-reviews") },
  { label: "Delete my account", command: () => (askingToDelete.value = true) },
  { separator: true },
  { label: "Sign out", command: auth.logout },
];

async function deleteAccount() {
  deleteError.value = "";
  try {
    await auth.deleteAccount();
  } catch (e) {
    deleteError.value = e instanceof Error ? e.message : "Your account could not be deleted.";
    return;
  }
  askingToDelete.value = false;
  router.push("/");
}

onMounted(async () => {
  await Promise.all([auth.fetchMe(), features.fetchFeatures()]);
  // The header's Google button sets Google up, so it has to be on the page before the card is asked for.
  await nextTick();
  // Not signed in here but signed in to Google: Google's small corner card saves them the sign-in window.
  // Left out while anyone can post, so that nobody thinks they have to sign in.
  if (!user.value && features.switchedOn.includes("sign_in_to_post") && typeof google !== "undefined") {
    google.accounts.id.prompt();
  }
});
</script>

<template>
  <NightSky />
  <header>
    <RouterLink v-if="$route.path !== '/'" to="/" class="home">
      <img src="/favicon.svg" alt="" />
      NoBSRent
    </RouterLink>
    <div class="account">
      <template v-if="user">
        <Button
          :label="`G’day ${user.name.split(' ')[0]}`"
          icon="pi pi-chevron-down"
          iconPos="right"
          severity="secondary"
          text
          aria-haspopup="true"
          @click="menu?.toggle($event)"
        />
        <Menu ref="menu" :model="choices" popup />
      </template>
      <!-- Hidden while anyone can post: nobody has to sign in. -->
      <GoogleSignIn v-else-if="features.switchedOn.includes('sign_in_to_post')" />
    </div>
  </header>
  <RouterView />
  <SiteFooter />

  <Dialog
    v-model:visible="askingToDelete"
    modal
    header="Delete your account and all your reviews?"
  >
    <Message v-if="deleteError" severity="error">{{ deleteError }}</Message>
    <template #footer>
      <Button label="Cancel" severity="secondary" @click="askingToDelete = false" />
      <Button label="Delete" severity="danger" @click="deleteAccount" />
    </template>
  </Dialog>
</template>

<style scoped>
header {
  position: absolute;
  top: 1rem;
  left: var(--side);
  right: var(--side);
  display: flex;
  align-items: center;
}

/* The way back to the home page, on every other page. */
.home {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  /* The footer's link colours: pale at rest, the text colour under the pointer. */
  color: var(--p-surface-100);
  font-weight: 600;
  text-decoration: none;
}

.home:hover {
  color: var(--p-surface-0);
}

.home img {
  width: 1.75rem;
  height: 1.75rem;
}

.account {
  margin-left: auto;
  display: flex;
  align-items: center;
  gap: 0.75rem;
}
</style>
