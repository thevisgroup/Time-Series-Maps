import { createApp } from "vue";
import "./style.css";
import App from "./App.vue";
import router from "./router";
import "../node_modules/flowbite-vue/dist/index.css";

import { FontAwesomeIcon } from "@fortawesome/vue-fontawesome";
import { library } from "@fortawesome/fontawesome-svg-core";
import { faPalette, faDatabase } from "@fortawesome/free-solid-svg-icons";

library.add(faPalette, faDatabase);

createApp(App)
  .component("font-awesome-icon", FontAwesomeIcon)
  .use(router)
  .mount("#app");
