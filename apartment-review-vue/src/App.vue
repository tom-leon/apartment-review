<script setup lang="ts">
import { onMounted, ref } from "vue";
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

const auth = useAuthStore();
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
  await auth.fetchMe();
  // Not signed in here but signed in to Google: Google's small corner card saves them the sign-in window.
  if (!user.value && typeof google !== "undefined") google.accounts.id.prompt();
});
</script>

<template>
  <NightSky />
  <header>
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
      <GoogleSignIn v-else />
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
  right: var(--side);
}

.account {
  display: flex;
  align-items: center;
  gap: 0.75rem;
}
</style>
