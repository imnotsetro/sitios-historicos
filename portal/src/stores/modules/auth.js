import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { apiService } from "@/api.js";
import router from "@/router/index.js";

export const useAuthStore = defineStore('auth', () => {
  const user = ref(null)
  const isLoading = ref(true)
  const isLoggedIn = computed(() => user.value !== null)

  async function check() {
    isLoading.value = true
    try {
      const response = await apiService.get('/api/auth/user')
      const result = response.data

      user.value = result.user || null

    } catch (error) {
      user.value = null
    } finally {
      isLoading.value = false
    }
  }

  async function logout() {
    try {
      await apiService.get('/api/auth/logout')
      user.value = null

      // Limpiar otros stores
      const { useProfileStore } = await import('./profile')
      const profileStore = useProfileStore()
      profileStore.clearProfile()
      if (router.currentRoute.value.meta.requiresAuth) {
        router.push({ name: 'home' })
      }
    } catch (error) {
      console.error('Error al cerrar sesión:', error)
    }
  }

  return {
    user,
    isLoading,
    isLoggedIn,
    check,
    logout
  }
})
