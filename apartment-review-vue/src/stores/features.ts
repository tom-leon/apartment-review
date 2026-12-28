import { ref } from "vue";
import { defineStore } from "pinia";
import { apiUrl } from "@/stores/apartment";

/** What an admin has switched on in the admin page, by the names the API gives them. */
export const useFeatureStore = defineStore("features", () => {
  const switchedOn = ref<string[]>([]);

  async function fetchFeatures() {
    try {
      const response = await fetch(apiUrl("/features"));
      if (response.ok) switchedOn.value = await response.json();
    } catch {
      // No answer from the API: everything stays switched off.
    }
  }

  return { switchedOn, fetchFeatures };
});
