<template>
  <div class="h-full user-reviews-view">
    <UserReviewsList
      :reviews="profileStore.reviews"
      :loading="profileStore.loadingReviews"
      :pagination="profileStore.reviewsPagination"
      @page-change="handlePageChange"
      @sort-change="handleSortChange"
    />
  </div>
</template>

<script setup>
import { onMounted } from 'vue'
import { useAuthStore } from '@/stores/modules/auth'
import { useProfileStore } from '@/stores/modules/profile'
import UserReviewsList from '@/components/profile/ReviewsList.vue'

const authStore = useAuthStore()
const profileStore = useProfileStore()

// Cargar reseñas al montar el componente
onMounted(() => {
  if (authStore.isLoggedIn) {
    // Solo cargar si no hay reseñas ya cargadas
    if (profileStore.reviews.length === 0) {
      profileStore.fetchReviews()
    }
  }
})

// Manejar cambio de página
const handlePageChange = (page) => {
  profileStore.fetchReviews(page)
  // Scroll suave al inicio de la lista
  window.scrollTo({
    top: 0,
    behavior: 'smooth'
  })
}

// Manejar cambio de ordenamiento
const handleSortChange = (order) => {
  profileStore.reviewsSort = order
  profileStore.fetchReviews(1)
}
</script>

<style scoped>
.user-reviews-view {
  background: linear-gradient(to bottom, #f8f9fa 0%, #ffffff 100%);
}

@media (prefers-color-scheme: dark) {
  .user-reviews-view {
    background: linear-gradient(to bottom, #111827 0%, #1f2937 100%);
  }
}

/* Responsive */
@media (max-width: 768px) {
  .user-reviews-view {
    padding: 1rem;
  }
}

@media (min-width: 1025px) {
  .user-reviews-view {
    max-width: 1400px;
    margin: 0 auto;
    padding: 2.5rem;
  }
}
</style>
