<template>
  <div class="profile-reviews-view">
    <ReviewsList
      :reviews="profileStore.reviews"
      :loading="profileStore.loadingReviews"
      :pagination="profileStore.reviewsPagination"
      @page-change="handleReviewsPageChange"
      @sort-change="handleReviewsSortChange"
      @delete-review="handleDeleteReview"
    />
  </div>
</template>

<script setup>
import { onMounted } from 'vue'
import { useAuthStore } from '@/stores/modules/auth'
import { useProfileStore } from '@/stores/modules/profile'
import ReviewsList from '@/components/profile/ReviewsList.vue'

const authStore = useAuthStore()
const profileStore = useProfileStore()

onMounted(() => {
  if (authStore.isLoggedIn && profileStore.reviews.length === 0) {
    if (profileStore.reviews.length === 0) {
      profileStore.fetchReviews()
    }
  }
})

const handleReviewsPageChange = (page) => {
  profileStore.fetchReviews(page)
}

const handleReviewsSortChange = (order) => {
  profileStore.reviewsSort = order
  profileStore.fetchReviews(1)
}

const handleDeleteReview = async (reviewId) => {
  if (confirm('¿Estás seguro de que querés eliminar esta reseña?')) {
    await profileStore.deleteReview(reviewId)
  }
}
</script>

<style scoped>
.profile-reviews-view {
  max-width: 100%;
  padding: 1rem;
  margin: 0 auto;
}

@media (min-width: 768px) {
  .profile-reviews-view {
    max-width: 900px;
    margin: 0 auto;
    padding: 2rem;
  }
}
</style>
