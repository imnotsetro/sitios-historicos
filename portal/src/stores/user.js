import { defineStore } from "pinia";
import axios from "axios";

export const useUserStore = defineStore("user", {
  state: () => ({
    user: {}, // { name, email, picture }
    isLoggedIn: false,
  }),
  actions: {


    async fetchUser() {
      try {
        const response = await axios.get(
          import.meta.env.VITE_API_URL + "/api/user",
          { withCredentials: true }
        );
        this.user = response.data;
      } catch (error) {
        this.user = null; // No hay sesión
      }
    },
    logout() {
      this.user = null;
      window.location.href = import.meta.env.VITE_API_URL + "/api/logout";
    },
  },
});
