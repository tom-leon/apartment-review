<script setup lang="ts">
import { onMounted } from "vue";
import { storeToRefs } from "pinia";
import Button from "primevue/button";
import GoogleSignIn from "@/components/GoogleSignIn.vue";
import NightSky from "@/components/NightSky.vue";
import { useAuthStore } from "@/stores/auth";

const auth = useAuthStore();
const { user } = storeToRefs(auth);

onMounted(auth.fetchMe);
</script>

<template>
  <NightSky />
  <header>
    <div class="account">
      <template v-if="user">
        <span>Hi {{ user.name.split(" ")[0] }}</span>
        <Button label="Sign out" severity="secondary" text @click="auth.logout" />
      </template>
      <GoogleSignIn v-else />
    </div>
  </header>
  <RouterView />
</template>

<style scoped>
header {
  display: flex;
  justify-content: flex-end;
  align-items: center;
  margin-bottom: 2rem;
}

.account {
  display: flex;
  align-items: center;
  gap: 0.75rem;
}
</style>
