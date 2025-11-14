<template>
  <div class="profile-favorites-view">
    <FavoritesList
      :favorites="profileStore.favorites"
      :loading="profileStore.loadingFavorites"
      :pagination="profileStore.favoritesPagination"
      @page-change="handleFavoritesPageChange"
      @sort-change="handleFavoritesSortChange"
    />
  </div>
</template>

<script setup>
import { onMounted } from 'vue'
import { useAuthStore } from '@/stores/modules/auth'
import { useProfileStore } from '@/stores/modules/profile'
import FavoritesList from '@/components/profile/FavoritesList.vue'

const authStore = useAuthStore()
const profileStore = useProfileStore()

onMounted(() => {
  if (authStore.isLoggedIn) {
    if (profileStore.favorites.length === 0) {
      profileStore.fetchFavorites()
    }
  }
})

const handleFavoritesPageChange = (page) => {
  profileStore.fetchFavorites(page)
}

const handleFavoritesSortChange = (order) => {
  profileStore.favoritesSort = order
  profileStore.fetchFavorites(1)
}
</script>

<style scoped>
.profile-favorites-view {
  max-width: 100%;
  padding: 1rem;
}

@media (min-width: 768px) {
  .profile-favorites-view {
    max-width: 1200px;
    margin: 0 auto;
    padding: 2rem;
  }
}
</style>
