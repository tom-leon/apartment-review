import { createRouter, createWebHistory } from "vue-router";
import AboutView from "../views/AboutView.vue";
import ContactView from "../views/ContactView.vue";
import HomeView from "../views/HomeView.vue";
import MyReviewsView from "../views/MyReviewsView.vue";
import PrivacyView from "../views/PrivacyView.vue";
import TermsView from "../views/TermsView.vue";

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  // A page opened from a link starts at its top; back and forward return to where the visitor was.
  scrollBehavior: (_to, _from, savedPosition) => savedPosition ?? { top: 0 },
  routes: [
    {
      path: "/",
      name: "home",
      component: HomeView,
    },
    {
      path: "/my-reviews",
      name: "my-reviews",
      component: MyReviewsView,
    },
    {
      path: "/about",
      name: "about",
      component: AboutView,
    },
    {
      path: "/terms",
      name: "terms",
      component: TermsView,
    },
    {
      path: "/privacy",
      name: "privacy",
      component: PrivacyView,
    },
    {
      path: "/contact",
      name: "contact",
      component: ContactView,
    },
  ],
});

export default router;
