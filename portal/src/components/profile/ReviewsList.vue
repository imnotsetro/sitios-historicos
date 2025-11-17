<template>
  <div class="reviews-list">
    <div class="list-header">
      <h2>Mis Reseñas</h2>
      <div class="sort-control">
        <label for="sort-reviews">Ordenar:</label>
        <select
          id="sort-reviews"
          :value="currentSort"
          @change="$emit('sort-change', $event.target.value)"
        >
          <option value="desc">Más recientes</option>
          <option value="asc">Más antiguas</option>
        </select>
      </div>
    </div>

    <!-- Loading state -->
    <div v-if="loading" class="loading">
      Cargando reseñas...
    </div>

    <!-- Empty state -->
    <div v-else-if="reviews.length === 0" class="empty-state">
      <p>Aún no escribiste reseñas.</p>
    </div>

    <!-- Lista de reseñas -->
    <div v-else class="reviews-container">
      <div
        v-for="review in reviews"
        :key="review.id"
        class="review-card"
      >
        <div class="review-header">
          <h3 class="site-name">{{ review.site_name }}</h3>
          <button
            class="delete-btn"
            @click="$emit('delete-review', review.id)"
            title="Eliminar reseña"
          >
            ✕
          </button>
        </div>

        <div class="review-rating">
          <span
            v-for="star in 5"
            :key="star"
            class="star"
            :class="{ filled: star <= review.rating }"
          >
            ★
          </span>
          <span class="rating-number">({{ review.rating }})</span>
        </div>

        <p class="review-date">{{ formatDate(review.created_at) }}</p>

        <p class="review-text">{{ truncateText(review.comment) }}</p>

        <div class="review-actions">
          <router-link
            :to="{ name: 'detail', params: { siteId: review.historic_site_id } }"
            class="view-site-btn"
          >
            Ver sitio
          </router-link>
        </div>
        <!-- Estado de la reseña -->
        <div class="review-status">
          <h1>
          <span>
            Estado de la reseña:
            {{ review.status_name }}
          </span>
            </h1>
        </div>

        <!-- Si fue rechazada, mostrar razón -->
        <p v-if="review.rejection_reason" class="rejection-reason">
          Razón de rechazo: {{ review.rejection_reason }}
        </p>
      </div>

      <!-- Paginación -->
      <div v-if="pagination.total_pages > 1" class="pagination">
        <button
          :disabled="pagination.current_page === 1"
          @click="$emit('page-change', pagination.current_page - 1)"
          class="pagination-btn"
        >
          ← Anterior
        </button>

        <span class="pagination-info">
          Página {{ pagination.current_page }} de {{ pagination.total_pages }}
        </span>

        <button
          :disabled="pagination.current_page === pagination.total_pages"
          @click="$emit('page-change', pagination.current_page + 1)"
          class="pagination-btn"
        >
          Siguiente →
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  reviews: {
    type: Array,
    default: () => []
  },
  loading: {
    type: Boolean,
    default: false
  },
  pagination: {
    type: Object,
    default: () => ({
      current_page: 1,
      total_pages: 1,
      total_items: 0,
      per_page: 25
    })
  }
})

defineEmits(['page-change', 'sort-change', 'delete-review'])

const currentSort = computed(() => {
  return props.pagination.sort || 'desc'
})

const formatDate = (dateString) => {
  const date = new Date(dateString)
  return date.toLocaleDateString('es-AR', {
    year: 'numeric',
    month: 'long',
    day: 'numeric'
  })
}

const truncateText = (text, maxLength = 150) => {
  if (!text || typeof text !== 'string') return ''
  if (text.length <= maxLength) return text
  return text.substring(0, maxLength) + '...'
}
</script>

<style scoped>
.reviews-list {
  max-width: 100%;
  padding: 1rem;
  margin: 0 auto;
}

.list-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1.5rem;
  flex-wrap: wrap;
  gap: 1rem;
}

.list-header h2 {
  margin: 0;
  font-size: 1.5rem;
  color: #333;
}

.sort-control {
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.sort-control label {
  font-size: 0.9rem;
  color: #666;
}

.sort-control select {
  padding: 0.5rem;
  border: 1px solid #ddd;
  border-radius: 4px;
  font-size: 0.9rem;
  cursor: pointer;
}

.loading, .empty-state {
  text-align: center;
  padding: 3rem 1rem;
  color: #666;
  font-size: 1.1rem;
}

.empty-state {
  background: #f0f8ff;
  border-radius: 8px;
  padding: 3rem 1rem;
  color: #666;
  font-size: 1.1rem;
}

.reviews-container {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.review-card {
  background: #f0f8ff;
  border: 1px solid #d9e6f2;
  border-radius: 8px;
  padding: 1.25rem;
  transition: box-shadow 0.3s;
}

.review-card:hover {
  box-shadow: 0 2px 8px rgba(0,0,0,0.15);
}

.review-header {
  display: flex;
  justify-content: space-between;
  align-items: start;
  margin-bottom: 0.75rem;
}

.site-name {
  margin: 0;
  font-size: 1.1rem;
  color: #333;
  flex: 1;
}

.delete-btn {
  background: #dc3545;
  color: white;
  border: none;
  border-radius: 4px;
  width: 28px;
  height: 28px;
  cursor: pointer;
  font-size: 1.1rem;
  line-height: 1;
  transition: background 0.3s;
}

.delete-btn:hover {
  background: #c82333;
}

.review-rating {
  display: flex;
  align-items: center;
  gap: 0.25rem;
  margin-bottom: 0.5rem;
}

.star {
  color: #ddd;
  font-size: 1.25rem;
}

.star.filled {
  color: #ffc107;
}

.rating-number {
  margin-left: 0.5rem;
  color: #666;
  font-size: 0.9rem;
}

.review-date {
  color: #999;
  font-size: 0.85rem;
  margin: 0 0 0.75rem 0;
}

.review-text {
  color: #555;
  line-height: 1.6;
  margin: 0.75rem 0;
}

.review-actions {
  margin-top: 1rem;
  padding-top: 1rem;
  border-top: 1px solid #f0f0f0;
}

.view-site-btn {
  display: inline-block;
  padding: 0.5rem 1rem;
  background: #007bff;
  color: white;
  text-decoration: none;
  border-radius: 4px;
  font-size: 0.9rem;
  transition: background 0.3s;
}

.view-site-btn:hover {
  background: #0056b3;
}

.pagination {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 1rem;
  margin-top: 2rem;
  padding: 1rem;
}

.pagination-btn {
  padding: 0.5rem 1rem;
  background: #007bff;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 0.9rem;
  transition: background 0.3s;
}

.pagination-btn:hover:not(:disabled) {
  background: #0056b3;
}

.pagination-btn:disabled {
  background: #ccc;
  cursor: not-allowed;
}

.pagination-info {
  color: #666;
  font-size: 0.9rem;
}

@media (min-width: 768px) {
  .reviews-container {
    gap: 1.5rem;
  }
  .reviews-list {
    max-width: 900px; /* Ancho consistente con la vista de perfil */
    margin: 0 auto;
    padding: 2rem;
  }
  .review-card {
    padding: 1.5rem;
  }
}

.review-status {
  display: inline-block;
  padding: 0.35rem 0.75rem;
  background: #e8f4ff;
  border-left: 4px solid #1890ff;
  border-radius: 4px;
  margin-top: 0.8rem;

}

.review-status span {
  font-size: 0.85rem;
  color: #034a91;
  font-weight: 500;
  gap: 0.6rem;
}

</style>
