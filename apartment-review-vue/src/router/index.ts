import { createRouter, createWebHistory } from "vue-router";
import AboutView from "../views/AboutView.vue";
import ContactView from "../views/ContactView.vue";
import HomeView from "../views/HomeView.vue";
import MyReviewsView from "../views/MyReviewsView.vue";
import NotFoundView from "../views/NotFoundView.vue";
import PrivacyView from "../views/PrivacyView.vue";
import RentalView from "../views/RentalView.vue";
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
      meta: { title: "My reviews" },
      component: MyReviewsView,
    },
    {
      path: "/rental/:slug",
      name: "rental",
      component: RentalView,
      props: true,
    },
    {
      path: "/about",
      name: "about",
      meta: { title: "About" },
      component: AboutView,
    },
    {
      path: "/terms",
      name: "terms",
      meta: { title: "Terms" },
      component: TermsView,
    },
    {
      path: "/privacy",
      name: "privacy",
      meta: { title: "Privacy" },
      component: PrivacyView,
    },
    {
      path: "/contact",
      name: "contact",
      meta: { title: "Contact" },
      component: ContactView,
    },
    {
      path: "/:missing(.*)*",
      name: "not-found",
      meta: { title: "Page not found" },
      component: NotFoundView,
    },
  ],
});

// The words in the browser tab: the page's own name, or the full site line on the home page.
router.afterEach((to) => {
  document.title = to.meta.title
    ? `${to.meta.title} – NoBSRent`
    : "NoBSRent – honest rental reviews in Australia";
});

export default router;
