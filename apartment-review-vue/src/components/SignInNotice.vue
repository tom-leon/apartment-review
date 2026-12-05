<template>
  <!-- What the visitor must do before the button they pressed will work, with Google's button right after the sentence. -->
  <div class="notice" role="alert">
    <p><i class="pi pi-lock" aria-hidden="true" /><slot /></p>
    <GoogleSignIn main />
  </div>
</template>

<script setup lang="ts">
import GoogleSignIn from "@/components/GoogleSignIn.vue";
</script>

<style scoped>
/* A gold strip no wider than what is in it; on a narrow window Google's button drops under the sentence. */
.notice {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.5rem 0.75rem;
  width: fit-content;
  padding: 0.5rem 0.5rem 0.5rem 1rem;
  border: 1px solid var(--notice-edge);
  border-radius: 8px;
  background: var(--notice-fill);
}

.pi {
  margin-right: 0.625rem;
  color: var(--notice);
}

p {
  margin: 0;
}

/* The must-do part of the sentence. */
:slotted(strong) {
  color: var(--notice);
  font-weight: 600;
}
</style>
