import { defineStore } from "pinia";
import { apiService } from "../api";

export const useUserStore = defineStore("user", {
  state: () => ({
    user: {}, // { name, email, picture }
    isLoggedIn: false,
  }),
  getters: {
    isLoggedIn: (state) => state.isLoggedIn,
    user: (state) => state.user,
  },
  actions: {
    async loginSuccess () {
      await this.fetchUser();
    },
    async fetchUser() {
      try {
        const { data } = await apiService.get(
          import.meta.env.VITE_API_URL + "/api/user"
        );
        this.user = data;
        this.isLoggedIn = true;
      } catch (error) {
        console.error('Error al cargar datos del usuario: ',error);
        //Si falla la carga (ej: JWT expirado), se fuerza el logout
        this.logoutUserState();
      }
    },
    async logoutUser() {
      await apiService.get('/api/logout');
      this.logoutUserState();
    },
    logoutUserState() {
      this.isLoggedIn = false;
      this.user = {};
    }
  },
});
