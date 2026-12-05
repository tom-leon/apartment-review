<template>
  <div v-if="googleLoaded" ref="button" class="google-button"></div>
  <p v-else>Google sign-in is not available right now.</p>
</template>

<script setup lang="ts">
import { onMounted, ref } from "vue";
import { useAuthStore } from "@/stores/auth";

// main: the button a form is waiting on, as big as the site's own buttons. Without it, the small one in the header.
const props = defineProps<{ main?: boolean }>();

const auth = useAuthStore();
const button = ref<HTMLElement>();
// Google's script is loaded by index.html; without it there is nothing to draw.
const googleLoaded = typeof google !== "undefined";

onMounted(() => {
  if (!googleLoaded || !button.value) return;
  google.accounts.id.initialize({
    client_id: import.meta.env.VITE_GOOGLE_CLIENT_ID ?? "",
    callback: ({ credential }) => auth.loginWithGoogle(credential),
  });
  google.accounts.id.renderButton(
    button.value,
    props.main
      ? { theme: "outline", shape: "rectangular", size: "large", text: "signin_with" }
      : { theme: "filled_black", shape: "pill", size: "medium", text: "signin" },
  );
});
</script>

<style scoped>
/* Google draws its button in a frame of its own; on a dark page the browser backs that frame with a white box unless told the button is a light one. */
.google-button {
  color-scheme: light;
}
</style>
