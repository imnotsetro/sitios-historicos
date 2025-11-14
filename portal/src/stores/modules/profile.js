import { defineStore } from 'pinia'
import { apiService } from '@/api.js'

export const useProfileStore = defineStore('profile', {
  state: () => ({
    // Reseñas
    reviews: [],
    loadingReviews: false,
    reviewsPagination: {
      current_page: 1,
      total_pages: 1,
      total_items: 0,
      per_page: 25
    },
    reviewsSort: 'desc', // 'asc' o 'desc'

    // Favoritos
    favorites: [],
    loadingFavorites: false,
    favoritesPagination: {
      current_page: 1,
      total_pages: 1,
      total_items: 0,
      per_page: 25
    },
    favoritesSort: 'desc', // 'asc' o 'desc'

    // Mensajes
    message: null,
    messageType: null // 'success', 'error', 'info'
  }),

  actions: {
    /**
     * Obtener reseñas del usuario
     */
    async fetchReviews(page = 1) {
      this.loadingReviews = true
      this.message = null

      try {
        const response = await apiService.get('/api/profile/reviews', {
          params: {
            page,
            per_page: 25,
            sort: this.reviewsSort
          }
        })

        this.reviews = response.data.reviews || []
        this.reviewsPagination = {
          current_page: response.data.current_page || 1,
          total_pages: response.data.total_pages || 1,
          total_items: response.data.total_items || 0,
          per_page: response.data.per_page || 25
        }
      } catch (error) {
        console.error('Error al cargar reseñas:', error)
        this.showMessage('Error al cargar las reseñas', 'error')
        this.reviews = []
      } finally {
        this.loadingReviews = false
      }
    },

    /**
     * Eliminar una reseña
     */
    async deleteReview(reviewId) {
      try {
        await apiService.delete(`/api/reviews/${reviewId}`)

        // Remover del estado local
        this.reviews = this.reviews.filter(r => r.id !== reviewId)

        // Actualizar paginación
        this.reviewsPagination.total_items -= 1

        this.showMessage('Reseña eliminada exitosamente', 'success')

        // Si la página actual quedó vacía y no es la primera, ir a la anterior
        if (this.reviews.length === 0 && this.reviewsPagination.current_page > 1) {
          await this.fetchReviews(this.reviewsPagination.current_page - 1)
        }
      } catch (error) {
        console.error('Error al eliminar reseña:', error)
        const errorMsg = error.response?.data?.message || 'Error al eliminar la reseña'
        this.showMessage(errorMsg, 'error')
      }
    },

    /**
     * Obtener sitios favoritos del usuario
     */
    async fetchFavorites(page = 1) {
      this.loadingFavorites = true
      this.message = null

      try {
        const response = await apiService.get('/api/profile/favorites', {
          params: {
            page,
            per_page: 25,
            sort: this.favoritesSort
          }
        })

        this.favorites = response.data.favorites || []
        this.favoritesPagination = {
          current_page: response.data.current_page || 1,
          total_pages: response.data.total_pages || 1,
          total_items: response.data.total_items || 0,
          per_page: response.data.per_page || 25
        }
      } catch (error) {
        console.error('Error al cargar favoritos:', error)
        this.showMessage('Error al cargar los favoritos', 'error')
        this.favorites = []
      } finally {
        this.loadingFavorites = false
      }
    },

    /**
     * Mostrar mensaje temporal
     */
    showMessage(text, type = 'info') {
      this.message = text
      this.messageType = type

      // Limpiar mensaje después de 5 segundos
      setTimeout(() => {
        this.message = null
        this.messageType = null
      }, 5000)
    },

    /**
     * Limpiar datos del store (al cerrar sesión)
     */
    clearProfile() {
      this.reviews = []
      this.favorites = []
      this.reviewsPagination = {
        current_page: 1,
        total_pages: 1,
        total_items: 0,
        per_page: 25
      }
      this.favoritesPagination = {
        current_page: 1,
        total_pages: 1,
        total_items: 0,
        per_page: 25
      }
      this.message = null
      this.messageType = null
    }
  }
})
