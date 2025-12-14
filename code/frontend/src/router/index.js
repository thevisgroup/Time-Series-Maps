import { createRouter, createWebHistory } from "vue-router";
import Home from "../views/Home.vue";
import ThresholdEvents from "../views/ThresholdEvents.vue";
import SharpChanges from "../views/SharpChanges.vue";
import BellCurves from "../views/BellCurves.vue";

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: "/",
      name: "Home",
      component: Home,
    },
    {
      path: "/threshold",
      name: "threshold",
      component: ThresholdEvents,
    },
    {
      path: "/sharp-changes",
      name: "sharp changes",
      component: SharpChanges,
      props: (route) => ({ query: route.query.m }),
    },
    {
      path: "/bell-curves",
      name: "bell curves",
      component: BellCurves,
    },
  ],
});

export default router;
