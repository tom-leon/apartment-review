<template>
  <main class="text-page">
    <h1>Contact</h1>
    <Message v-if="sent" severity="success">Thanks. Your message has been sent.</Message>
    <form @submit.prevent="sendMessage">
      <fieldset>
        <legend>What is this about?</legend>
        <div v-for="(choice, i) in CHOICES" :key="choice" class="choice">
          <RadioButton v-model="about" :inputId="`about-${i}`" name="about" :value="choice" />
          <label :for="`about-${i}`">{{ choice }}</label>
        </div>
      </fieldset>

      <div class="field">
        <label for="message">
          {{ about === REPORT ? "Which review, and what is wrong with it?" : "Your message" }}
        </label>
        <Textarea id="message" v-model="message" rows="6" :maxlength="2000" />
      </div>

      <div class="field">
        <label for="email">Your email (optional)</label>
        <InputText id="email" v-model="email" type="email" />
      </div>

      <div v-if="askedToSignIn && !user" class="field">
        <Message severity="info">Sign in to send.</Message>
        <GoogleSignIn />
      </div>
      <Message v-if="error" severity="error">{{ error }}</Message>

      <Button type="submit" label="Send" :loading="sending" class="send" />
    </form>
  </main>
</template>

<script setup lang="ts">
import { ref, watch } from "vue";
import { useRoute } from "vue-router";
import { storeToRefs } from "pinia";
import RadioButton from "primevue/radiobutton";
import Textarea from "primevue/textarea";
import InputText from "primevue/inputtext";
import Button from "primevue/button";
import Message from "primevue/message";
import GoogleSignIn from "@/components/GoogleSignIn.vue";
import { useAuthStore } from "@/stores/auth";

// Formspree emails whatever is posted here to the site's owner.
const FORM_URL = "https://formspree.io/f/mqpbzwyl";

const REPORT = "Report a review";
const CHOICES = ["A suggestion", "Something is broken", REPORT, "Something else"];

const route = useRoute();
const { user } = storeToRefs(useAuthStore());

const about = ref(CHOICES[0]);
const message = ref("");
const email = ref("");
const sending = ref(false);
const sent = ref(false);
const error = ref("");
// Set when Send was pressed while signed out; what was typed stays meanwhile.
const askedToSignIn = ref(false);

// The footer's "Report a review" link can be pressed while this page is already open.
watch(
  () => route.query.about,
  (topic) => (about.value = topic === "review" ? REPORT : CHOICES[0]),
  { immediate: true },
);

// Filled once, when the visitor is known; after that the box is theirs to change or empty.
watch(
  user,
  (signedIn) => {
    if (signedIn && !email.value) email.value = signedIn.email;
  },
  { immediate: true },
);

async function sendMessage() {
  sent.value = false;
  error.value = "";
  if (!message.value.trim()) {
    error.value = "Write a message first.";
    return;
  }
  if (!user.value) {
    askedToSignIn.value = true;
    return;
  }

  const form = new FormData();
  form.append("subject", `Apartment reviews: ${about.value}`);
  form.append("message", message.value);
  if (email.value.trim()) form.append("email", email.value.trim());

  sending.value = true;
  try {
    const response = await fetch(FORM_URL, {
      method: "POST",
      headers: { Accept: "application/json" },
      body: form,
    });
    if (!response.ok) throw new Error();
  } catch {
    error.value = "Your message could not be sent. Please try again.";
    return;
  } finally {
    sending.value = false;
  }
  sent.value = true;
  message.value = "";
}
</script>

<style scoped>
form {
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
}

.p-message {
  margin-bottom: 1.5rem;
}

form .p-message {
  margin-bottom: 0;
}

fieldset {
  border: 0;
  padding: 0;
  margin: 0;
  display: flex;
  flex-direction: column;
  gap: 0.625rem;
}

legend,
.field > label {
  font-weight: 600;
}

legend {
  padding: 0;
  margin-bottom: 0.75rem;
}

.choice {
  display: flex;
  align-items: center;
  gap: 0.625rem;
}

.field {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.field textarea {
  resize: vertical;
}

.send {
  align-self: flex-start;
  min-width: 8rem;
}
</style>
