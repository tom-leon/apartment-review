import { ref } from "vue";
import { defineStore } from "pinia";

/** Prefix a path with the API base URL set at build time (see env.d.ts). */
export function apiUrl(path: string): string {
  return `${import.meta.env.VITE_API_URL ?? ""}${path}`;
}

export interface Apartment {
  uid: string;
  address: string;
}

/** One card on the home page, as GET /apartments/recent returns it. */
export interface RecentApartment {
  uid: string;
  house_number: string | null;
  street: string | null;
  /** null for places saved before suburbs were kept. */
  suburb: string | null;
  city: string;
  state: string | null;
  postcode: string | null;
  display_name: string;
  /** The words in the address of the rental's own page: /rental/<slug>. */
  slug: string | null;
  review_count: number;
  /** 0–100, or null when no review gave a rating. */
  average_score: number | null;
  latest_review_text: string | null;
  /** Street photo of the building, or null when the API has no photo source. */
  photo_url: string | null;
}

/** "12 Brunswick Street", or the full address when the street is unknown. */
export function streetAddress({ house_number, street, display_name }: RecentApartment) {
  if (!street) return display_name;
  return house_number ? `${house_number} ${street}` : street;
}

/** "Fitzroy Victoria 3065" (the city when the suburb is unknown); empty when the street is unknown, as the full address already says it. */
export function suburbOf({ street, suburb, city, state, postcode }: RecentApartment) {
  return street ? [suburb ?? city, state, postcode].filter(Boolean).join(" ") : "";
}

/** Where the rental's own page is. */
export function rentalPage({ slug }: RecentApartment) {
  return `/rental/${slug}`;
}

export const useApartmentStore = defineStore("apartment", () => {
  const apartments = ref<Apartment[]>([]);
  const recentApartments = ref<RecentApartment[]>([]);
  /** The reviewed places the last search found; null while nothing is searched for. */
  const searchResults = ref<RecentApartment[] | null>(null);
  const searchedFor = ref("");
  const loading = ref(false);
  const error = ref<string | null>(null);

  async function fetchRecentApartments(limit: number) {
    loading.value = true;
    error.value = null;
    try {
      const response = await fetch(apiUrl(`/apartments/recent?limit=${limit}`));
      if (!response.ok) throw new Error("Recent reviews could not be loaded");
      recentApartments.value = await response.json();
    } catch (e) {
      error.value = e instanceof Error ? e.message : "Unknown error";
    } finally {
      loading.value = false;
    }
  }

  async function searchApartments(text: string, limit: number) {
    error.value = null;
    try {
      const response = await fetch(
        apiUrl(`/apartments/search?q=${encodeURIComponent(text)}&limit=${limit}`),
      );
      if (!response.ok) throw new Error("Search is not working right now");
      searchResults.value = await response.json();
      searchedFor.value = text;
    } catch (e) {
      error.value = e instanceof Error ? e.message : "Unknown error";
    }
  }

  function clearSearch() {
    searchResults.value = null;
  }

  async function fetchApartments() {
    loading.value = true;
    error.value = null;
    try {
      // TODO: the backend has no list route yet; see the plan for the rename
      const response = await fetch(apiUrl("/api/apartments"));
      if (!response.ok) throw new Error("Failed to fetch apartments");
      apartments.value = await response.json();
    } catch (e) {
      error.value = e instanceof Error ? e.message : "Unknown error";
    } finally {
      loading.value = false;
    }
  }

  async function createApartment(address: string) {
    loading.value = true;
    error.value = null;
    try {
      // TODO: the backend route is POST /apartment; see the plan for the rename
      const response = await fetch(apiUrl("/api/apartments"), {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ address }),
      });
      if (!response.ok) throw new Error("Failed to create apartment");
      const newApartment = await response.json();
      apartments.value.push(newApartment);
      return newApartment;
    } catch (e) {
      error.value = e instanceof Error ? e.message : "Unknown error";
      throw e;
    } finally {
      loading.value = false;
    }
  }

  function getApartmentById(uid: string) {
    return apartments.value.find((apt) => apt.uid === uid);
  }

  return {
    apartments,
    recentApartments,
    searchResults,
    searchedFor,
    loading,
    error,
    fetchRecentApartments,
    searchApartments,
    clearSearch,
    fetchApartments,
    createApartment,
    getApartmentById,
  };
});
