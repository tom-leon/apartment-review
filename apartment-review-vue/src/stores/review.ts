import { apiUrl, type RecentApartment } from "@/stores/apartment";

/** One result of the OpenStreetMap (Nominatim) address search. */
export interface Place {
  /** Which place on OpenStreetMap this is: "node", "way" or "relation", and its number. */
  osm_type: string;
  osm_id: number;
  display_name: string;
  /** The address in parts: road, house_number, city, postcode, country_code… */
  address: Record<string, string>;
}

/** What the review form collects. */
export interface NewReview {
  place: Place;
  landlordRating: number;
  locationRating: number;
  conditionRating: number;
  quietnessRating: number;
  reviewText: string;
  /** The reviewer's unit in the building, or "" when left blank. Never shown to visitors. */
  unitNumber: string;
  /** The reviewer's own choice: may readers see the day the review was posted? */
  showPostDate: boolean;
}

const FAILURES: Record<number, string> = {
  401: "Sign in again to post your review.",
  409: "You’ve already reviewed this place.",
  429: "You’ve reached today’s limit. Try again tomorrow.",
};

/** Send JSON to the API with the sign-in cookie; throws a message fit to show the user. */
async function send(path: string, body: unknown, method = "POST") {
  const response = await fetch(apiUrl(path), {
    method,
    credentials: "include",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  if (!response.ok) {
    throw new Error(FAILURES[response.status] ?? "Your review could not be saved.");
  }
  return response.json();
}

/** The part of a review its writer can still change after posting. */
function wordsAndScores(review: NewReview) {
  return {
    content: review.reviewText,
    landlord_rating: review.landlordRating,
    location_rating: review.locationRating,
    condition_rating: review.conditionRating,
    quietness_rating: review.quietnessRating,
  };
}

/** Save the apartment at the picked address (the API reuses a known one), then the review of it. */
export async function postReview(review: NewReview) {
  // The API reads the address from OpenStreetMap itself, by osm_type and osm_id. The words
  // of the address still go along for the API version before that one, which needs them.
  const apartment = await send("/apartments/from-osm", {
    osm_type: review.place.osm_type,
    osm_id: review.place.osm_id,
    ...review.place.address,
    display_name: review.place.display_name,
  });
  await send("/reviews", {
    apartment_uid: apartment.uid,
    unit_number: review.unitNumber || null,
    show_post_date: review.showPostDate,
    ...wordsAndScores(review),
  });
}

/** One review as visitors read it. It never says who wrote it. */
export interface Review {
  uid: string;
  content: string | null;
  landlord_rating: number | null;
  location_rating: number | null;
  condition_rating: number | null;
  quietness_rating: number | null;
  /** The day it was posted (2026-12-03), or null when its writer chose not to share it. */
  posted_on: string | null;
}

/** Every review of an apartment, newest first. No sign-in needed. */
export async function fetchReviews(apartmentUid: string): Promise<Review[]> {
  const response = await fetch(apiUrl(`/apartments/${apartmentUid}/reviews`));
  if (!response.ok) throw new Error("The reviews could not be loaded.");
  return response.json();
}

/** A rental's own page: its card details and every review, newest first. */
export interface Rental extends RecentApartment {
  reviews: Review[];
}

/** The rental whose page has these address words; null when there is none. No sign-in needed. */
export async function fetchRental(slug: string): Promise<Rental | null> {
  const response = await fetch(apiUrl(`/apartments/by-slug/${encodeURIComponent(slug)}`));
  if (response.status === 404) return null;
  if (!response.ok) throw new Error("The reviews could not be loaded.");
  return response.json();
}

/** One of the signed-in person's own reviews, with the address it is about. */
export interface MyReview extends Review {
  address: string;
}

/** Your own reviews, newest first; null when nobody is signed in. */
export async function fetchMyReviews(): Promise<MyReview[] | null> {
  const response = await fetch(apiUrl("/reviews/mine"), { credentials: "include" });
  if (response.status === 401) return null;
  if (!response.ok) throw new Error("Your reviews could not be loaded.");
  return response.json();
}

/** Replace the words and scores of your own review. */
export async function updateReview(uid: string, review: NewReview) {
  await send(`/reviews/${uid}`, wordsAndScores(review), "PUT");
}

/** Delete your own review for good. */
export async function deleteReview(uid: string) {
  const response = await fetch(apiUrl(`/reviews/${uid}`), {
    method: "DELETE",
    credentials: "include",
  });
  if (!response.ok) throw new Error("Your review could not be deleted.");
}
