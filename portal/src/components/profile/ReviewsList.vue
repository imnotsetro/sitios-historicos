<template>
 <div class="user-reviews-wrapper">
    <!-- Header con título y controles -->
    <div class="reviews-header">
      <div class="header-content">
        <div class="title-section">
          <i class="fas fa-star text-purple-500"></i>
          <h2>Mis Reseñas</h2>
        </div>
      </div>

      <!-- Control de ordenamiento -->
      <div class="sort-control">
        <label for="sort-order">
          <i class="fas fa-sort"></i>
          Ordenar:
        </label>
        <select
          id="sort-order"
          :value="currentSort"
          @change="$emit('sort-change', $event.target.value)"
        >
          <option value="desc">Más recientes</option>
          <option value="asc">Más antiguas</option>
        </select>
      </div>
    </div>

    <!-- Loading state -->
    <div v-if="loading" class="loading-state">
      <div class="loading-spinner"></div>
      <p>Cargando tus reseñas...</p>
    </div>

    <!-- Empty state -->
    <div v-else-if="reviews.length === 0" class="empty-state">
      <div class="empty-content">
        <i class="fas fa-comment-slash"></i>
        <h3>Aún no tienes reseñas</h3>
        <p>Comienza a explorar sitios históricos y comparte tus experiencias</p>
        <router-link to="/sites" class="explore-btn">
          <i class="fas fa-compass"></i>
          Explorar sitios
        </router-link>
      </div>
    </div>

    <!-- Lista de reseñas -->
    <div v-else class="reviews-grid">
      <div
        v-for="review in reviews"
        :key="review.id"
        class="review-card"
      >
        <!-- Header de la card -->
        <div class="card-header">
          <h3 class="site-name">{{ review.site_name }}</h3>

          <!-- Calificación con estrellas -->
          <div class="rating-display">
            <font-awesome-icon
              v-for="star in 5"
              :key="star"
              :icon="['fas', 'star']"
              :class="star <= review.rating ? 'star-filled' : 'star-empty'"
              class="star-icon"
            />
          </div>
        </div>

        <!-- Fecha -->
        <div class="review-meta">
          <font-awesome-icon :icon="['fas', 'calendar-alt']" class="meta-icon" />
          <span class="review-date">{{ formatDate(review.created_at) }}</span>
        </div>

        <!-- Extracto del comentario -->
        <div class="comment-section">
          <p class="comment-text">{{ truncateText(review.comment) }}</p>
        </div>

        <!-- Badge de estado mejorado -->
        <div class="status-section">
          <span
            :class="[
              'status-badge',
              getStatusClass(review.status_name)
            ]"
          >
            <span class="status-icon-wrapper">
              <font-awesome-icon
                :icon="['fas', getStatusIcon(review.status_name)]"
                class="status-icon"
              />
            </span>
            <span class="status-text">{{ getStatusText(review.status_name) }}</span>
          </span>
        </div>

        <!-- Razón de rechazo si existe -->
        <div v-if="review.rejection_reason" class="rejection-box">
          <div class="rejection-header">
            <font-awesome-icon :icon="['fas', 'exclamation-triangle']" class="rejection-icon" />
            <span class="rejection-title">Motivo del rechazo</span>
          </div>
          <p class="rejection-text">{{ review.rejection_reason }}</p>
        </div>

        <!-- Botón para ver sitio -->
        <div class="card-footer">
          <router-link
            :to="{ name: 'detail', params: { siteId: review.historic_site_id } }"
            class="view-site-button"
          >
            <span>Ver sitio histórico</span>
            <font-awesome-icon :icon="['fas', 'arrow-right']" class="button-icon" />
          </router-link>
        </div>
      </div>
    </div>

    <!-- Paginación -->
    <div v-if="pagination.total_pages > 1" class="pagination-container">
      <button
        @click="$emit('page-change', pagination.current_page - 1)"
        :disabled="pagination.current_page === 1"
        class="pagination-button"
        aria-label="Página anterior"
      >
        <font-awesome-icon :icon="['fas', 'chevron-left']" />
      </button>

      <div class="pagination-info">
        <span class="pagination-text">
          Página <strong>{{ pagination.current_page }}</strong> de <strong>{{ pagination.total_pages }}</strong>
        </span>
        <span class="pagination-total">
          ({{ pagination.total_items }} {{ pagination.total_items === 1 ? 'reseña' : 'reseñas' }})
        </span>
      </div>

      <button
        @click="$emit('page-change', pagination.current_page + 1)"
        :disabled="pagination.current_page === pagination.total_pages"
        class="pagination-button"
        aria-label="Página siguiente"
      >
        <font-awesome-icon :icon="['fas', 'chevron-right']" />
      </button>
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

defineEmits(['page-change', 'sort-change'])

const currentSort = computed(() => {
  return props.pagination.sort || 'desc'
})

const formatDate = (dateString) => {
  if (!dateString) return ''
  const date = new Date(dateString)
  return date.toLocaleDateString('es-ES', {
    year: 'numeric',
    month: 'long',
    day: 'numeric'
  })
}

const truncateText = (text, maxLength = 180) => {
  if (!text || typeof text !== 'string') return ''
  if (text.length <= maxLength) return text
  return text.substring(0, maxLength) + '...'
}

const getStatusClass = (status) => {
  const statusMap = {
    'aceptada': 'status-accepted',
    'pendiente': 'status-pending',
    'rechazada': 'status-rejected'
  }
  return statusMap[status] || 'status-pending'
}

const getStatusIcon = (status) => {
  const iconMap = {
    'aceptada': 'check-circle',
    'pendiente': 'clock',
    'rechazada': 'times-circle'
  }
  return iconMap[status] || 'clock'
}

const getStatusText = (status) => {
  const textMap = {
    'aceptada': 'Aceptada',
    'pendiente': 'Pendiente',
    'rechazada': 'Rechazada'
  }
  return textMap[status] || status
}
</script>

<style scoped>
.user-reviews-container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 1.5rem;
}

/* Header */
.reviews-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 2.5rem;
  padding-bottom: 1.5rem;
  border-bottom: 2px solid #e9ecef;
  flex-wrap: wrap;
  gap: 1.5rem;
}

.header-content {
  flex: 1;
  min-width: 200px;
}

.title-section {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  margin-bottom: 0.5rem;
}

.title-section i {
  font-size: 1.75rem;
  color: #667eea;
}

.reviews-header h2 {
  margin: 0;
  font-size: 2rem;
  font-weight: 700;
  color: #1a1a1a;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.subtitle {
  color: #6c757d;
  font-size: 0.95rem;
  margin: 0;
  font-weight: 500;
}

/* Sort Control */
.sort-control {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  background: white;
  padding: 0.75rem 1.25rem;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
  transition: box-shadow 0.3s ease;
}

.sort-control:hover {
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.12);
}

.sort-control label {
  font-size: 0.9rem;
  color: #495057;
  font-weight: 600;
  display: flex;
  align-items: center;
  gap: 0.5rem;
  white-space: nowrap;
  margin: 0;
}

.sort-control i {
  color: #667eea;
}

.sort-control select {
  padding: 0.5rem 2.5rem 0.5rem 1rem;
  border: 2px solid #e9ecef;
  border-radius: 8px;
  font-size: 0.9rem;
  font-weight: 500;
  cursor: pointer;
  background: white;
  color: #495057;
  transition: all 0.3s ease;
  appearance: none;
  background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='12' height='12' viewBox='0 0 12 12'%3E%3Cpath fill='%23667eea' d='M6 9L1 4h10z'/%3E%3C/svg%3E");
  background-repeat: no-repeat;
  background-position: right 0.75rem center;
}

.sort-control select:hover {
  border-color: #667eea;
}

.sort-control select:focus {
  outline: none;
  border-color: #667eea;
  box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
}

/* Loading State */
.loading-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 5rem 2rem;
  gap: 1.5rem;
}

.loading-spinner {
  width: 50px;
  height: 50px;
  border: 4px solid #f3f4f6;
  border-top: 4px solid #667eea;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

.loading-state p {
  color: #6c757d;
  font-size: 1.1rem;
  font-weight: 500;
}

/* Empty State */
.empty-state {
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 4rem 2rem;
  min-height: 400px;
}

.empty-content {
  text-align: center;
  max-width: 400px;
}

.empty-content i {
  font-size: 5rem;
  color: #dee2e6;
  margin-bottom: 1.5rem;
  display: block;
}

.empty-content h3 {
  font-size: 1.75rem;
  font-weight: 700;
  color: #495057;
  margin: 0 0 1rem 0;
}

.empty-content p {
  font-size: 1.05rem;
  color: #6c757d;
  margin: 0 0 2rem 0;
  line-height: 1.6;
}

.explore-btn {
  display: inline-flex;
  align-items: center;
  gap: 0.75rem;
  padding: 0.875rem 2rem;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  text-decoration: none;
  border-radius: 12px;
  font-weight: 600;
  font-size: 1rem;
  transition: all 0.3s ease;
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
}

.explore-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 16px rgba(102, 126, 234, 0.4);
}

.explore-btn i {
  font-size: 1.1rem;
}

/* Reviews grid */
.reviews-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(350px, 1fr));
  gap: 1.5rem;
  margin-bottom: 2rem;
}

/* Review card */
.review-card {
  background: white;
  border: 1px solid #e5e7eb;
  border-radius: 1rem;
  padding: 1.5rem;
  transition: all 0.3s ease;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
  display: flex;
  flex-direction: column;
}

.review-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 12px 24px rgba(0, 0, 0, 0.1);
  border-color: #667eea;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: start;
  margin-bottom: 1rem;
  gap: 1rem;
}

.site-name {
  font-size: 1.25rem;
  font-weight: 700;
  color: #1f2937;
  margin: 0;
  flex: 1;
  line-height: 1.3;
}

.rating-display {
  display: flex;
  gap: 0.25rem;
  background: #fef3c7;
  padding: 0.5rem 0.75rem;
  border-radius: 0.75rem;
  flex-shrink: 0;
}

.star-icon {
  width: 1rem;
  height: 1rem;
}

.star-filled {
  color: #f59e0b;
}

.star-empty {
  color: #d1d5db;
}

/* Meta info */
.review-meta {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  margin-bottom: 1rem;
}

.meta-icon {
  width: 0.875rem;
  height: 0.875rem;
  color: #9ca3af;
}

.review-date {
  font-size: 0.875rem;
  color: #6b7280;
  font-weight: 500;
}

/* Comment section */
.comment-section {
  background: #f9fafb;
  border-radius: 0.75rem;
  padding: 1rem;
  margin-bottom: 1rem;
  flex: 1;
}

.comment-text {
  font-size: 0.95rem;
  color: #374151;
  line-height: 1.6;
  margin: 0;
}

/* Status badge mejorado */
.status-section {
  margin-bottom: 1rem;
}

.status-badge {
  display: inline-flex;
  align-items: center;
  gap: 0.625rem;
  padding: 0.625rem 1.125rem;
  border-radius: 0.875rem;
  font-size: 0.9rem;
  font-weight: 600;
  transition: all 0.3s ease;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
}

.status-icon-wrapper {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 1.5rem;
  height: 1.5rem;
  border-radius: 50%;
  transition: transform 0.3s ease;
}

.status-icon {
  width: 0.875rem;
  height: 0.875rem;
}

.status-text {
  letter-spacing: 0.01em;
}

/* Estados específicos - Modo Claro */
.status-accepted {
  background: linear-gradient(135deg, #d1fae5 0%, #a7f3d0 100%);
  color: #065f46;
  border: 1px solid #6ee7b7;
}

.status-accepted .status-icon-wrapper {
  background: #10b981;
}

.status-accepted .status-icon {
  color: white;
}

.status-accepted:hover {
  box-shadow: 0 4px 12px rgba(16, 185, 129, 0.25);
  transform: translateY(-1px);
}

.status-pending {
  background: linear-gradient(135deg, #fef3c7 0%, #fde68a 100%);
  color: #92400e;
  border: 1px solid #fbbf24;
}

.status-pending .status-icon-wrapper {
  background: #f59e0b;
}

.status-pending .status-icon {
  color: white;
}

.status-pending:hover {
  box-shadow: 0 4px 12px rgba(245, 158, 11, 0.25);
  transform: translateY(-1px);
}

.status-rejected {
  background: linear-gradient(135deg, #fee2e2 0%, #fecaca 100%);
  color: #991b1b;
  border: 1px solid #f87171;
}

.status-rejected .status-icon-wrapper {
  background: #ef4444;
}

.status-rejected .status-icon {
  color: white;
}

.status-rejected:hover {
  box-shadow: 0 4px 12px rgba(239, 68, 68, 0.25);
  transform: translateY(-1px);
}

/* Rejection box mejorado */
.rejection-box {
  background: linear-gradient(135deg, #fef2f2 0%, #fee2e2 100%);
  border-left: 4px solid #ef4444;
  border-radius: 0.75rem;
  padding: 1.125rem;
  margin-bottom: 1rem;
  box-shadow: 0 2px 8px rgba(239, 68, 68, 0.1);
}

.rejection-header {
  display: flex;
  align-items: center;
  gap: 0.625rem;
  margin-bottom: 0.625rem;
}

.rejection-icon {
  width: 1.125rem;
  height: 1.125rem;
  color: #dc2626;
}

.rejection-title {
  font-size: 0.9rem;
  font-weight: 700;
  color: #991b1b;
  letter-spacing: 0.01em;
}

.rejection-text {
  font-size: 0.875rem;
  color: #7f1d1d;
  margin: 0;
  line-height: 1.6;
}

/* Card footer */
.card-footer {
  margin-top: auto;
}

.view-site-button {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0.75rem;
  width: 100%;
  padding: 0.875rem 1.5rem;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  font-weight: 600;
  font-size: 0.95rem;
  border-radius: 0.75rem;
  text-decoration: none;
  transition: all 0.3s ease;
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
}

.view-site-button:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 20px rgba(102, 126, 234, 0.4);
}

.view-site-button:active {
  transform: translateY(0);
}

.button-icon {
  width: 1rem;
  height: 1rem;
  transition: transform 0.3s ease;
}

.view-site-button:hover .button-icon {
  transform: translateX(4px);
}

/* Pagination */
.pagination-container {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 1.5rem;
  padding: 2rem 1rem;
  background: white;
  border-radius: 1rem;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
}

.pagination-button {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 2.5rem;
  height: 2.5rem;
  background: white;
  border: 2px solid #e5e7eb;
  border-radius: 0.75rem;
  color: #374151;
  cursor: pointer;
  transition: all 0.2s;
  font-size: 1rem;
}

.pagination-button:hover:not(:disabled) {
  background: #667eea;
  border-color: #667eea;
  color: white;
  transform: scale(1.05);
}

.pagination-button:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

.pagination-info {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 0.25rem;
}

.pagination-text {
  font-size: 0.95rem;
  color: #374151;
  font-weight: 500;
}

.pagination-total {
  font-size: 0.825rem;
  color: #6b7280;
}

/* Dark mode - Manteniendo el mismo estilo con colores adaptados */
@media (prefers-color-scheme: dark) {
  .reviews-header {
    border-bottom-color: #374151;
  }

  .title-section i {
    color: #818cf8;
  }

  .reviews-header h2 {
    background: linear-gradient(135deg, #818cf8 0%, #a78bfa 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
  }

  .sort-control {
    background: #1f2937;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.3);
  }

  .sort-control:hover {
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.4);
  }

  .sort-control label {
    color: #e5e7eb;
  }

  .sort-control i {
    color: #818cf8;
  }

  .sort-control select {
    background: #374151;
    color: #e5e7eb;
    border-color: #4b5563;
    background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='12' height='12' viewBox='0 0 12 12'%3E%3Cpath fill='%23818cf8' d='M6 9L1 4h10z'/%3E%3C/svg%3E");
    background-repeat: no-repeat;
    background-position: right 0.75rem center;
  }

  .sort-control select:hover {
    border-color: #818cf8;
  }

  .sort-control select:focus {
    border-color: #818cf8;
    box-shadow: 0 0 0 3px rgba(129, 140, 248, 0.2);
  }

  .loading-spinner {
    border-color: #374151;
    border-top-color: #818cf8;
  }

  .loading-state p {
    color: #9ca3af;
  }

  .empty-content i {
    color: #4b5563;
  }

  .empty-content h3 {
    color: #e5e7eb;
  }

  .empty-content p {
    color: #9ca3af;
  }

  .explore-btn {
    background: linear-gradient(135deg, #818cf8 0%, #a78bfa 100%);
    box-shadow: 0 4px 12px rgba(129, 140, 248, 0.3);
  }

  .explore-btn:hover {
    box-shadow: 0 6px 16px rgba(129, 140, 248, 0.4);
  }

  .review-card {
    background: #1f2937;
    border-color: #374151;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
  }

  .review-card:hover {
    box-shadow: 0 12px 24px rgba(0, 0, 0, 0.4);
    border-color: #818cf8;
  }

  .site-name {
    color: #f3f4f6;
  }

  .rating-display {
    background: rgba(251, 191, 36, 0.15);
  }

  .star-filled {
    color: #fbbf24;
  }

  .star-empty {
    color: #4b5563;
  }

  .meta-icon {
    color: #6b7280;
  }

  .review-date {
    color: #9ca3af;
  }

  .comment-section {
    background: #111827;
  }

  .comment-text {
    color: #d1d5db;
  }

  /* Status badges - Dark mode con mismo estilo */
  .status-accepted {
    background: linear-gradient(135deg, rgba(16, 185, 129, 0.2) 0%, rgba(16, 185, 129, 0.15) 100%);
    color: #6ee7b7;
    border-color: rgba(16, 185, 129, 0.4);
    box-shadow: 0 2px 8px rgba(16, 185, 129, 0.15);
  }

  .status-accepted .status-icon-wrapper {
    background: #10b981;
  }

  .status-accepted:hover {
    box-shadow: 0 4px 12px rgba(16, 185, 129, 0.25);
  }

  .status-pending {
    background: linear-gradient(135deg, rgba(245, 158, 11, 0.2) 0%, rgba(245, 158, 11, 0.15) 100%);
    color: #fcd34d;
    border-color: rgba(245, 158, 11, 0.4);
    box-shadow: 0 2px 8px rgba(245, 158, 11, 0.15);
  }

  .status-pending .status-icon-wrapper {
    background: #f59e0b;
  }

  .status-pending:hover {
    box-shadow: 0 4px 12px rgba(245, 158, 11, 0.25);
  }

  .status-rejected {
    background: linear-gradient(135deg, rgba(239, 68, 68, 0.2) 0%, rgba(239, 68, 68, 0.15) 100%);
    color: #fca5a5;
    border-color: rgba(239, 68, 68, 0.4);
    box-shadow: 0 2px 8px rgba(239, 68, 68, 0.15);
  }

  .status-rejected .status-icon-wrapper {
    background: #ef4444;
  }

  .status-rejected:hover {
    box-shadow: 0 4px 12px rgba(239, 68, 68, 0.25);
  }

  /* Rejection box - Dark mode */
  .rejection-box {
    background: linear-gradient(135deg, rgba(127, 29, 29, 0.3) 0%, rgba(127, 29, 29, 0.2) 100%);
    border-left-color: #ef4444;
    box-shadow: 0 2px 8px rgba(239, 68, 68, 0.2);
  }

  .rejection-icon {
    color: #f87171;
  }

  .rejection-title {
    color: #fca5a5;
  }

  .rejection-text {
    color: #fecaca;
  }

  .view-site-button {
    background: linear-gradient(135deg, #818cf8 0%, #a78bfa 100%);
    box-shadow: 0 4px 12px rgba(129, 140, 248, 0.3);
  }

  .view-site-button:hover {
    box-shadow: 0 8px 20px rgba(129, 140, 248, 0.4);
  }

  .pagination-container {
    background: #1f2937;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
  }

  .pagination-button {
    background: #374151;
    border-color: #4b5563;
    color: #e5e7eb;
  }

  .pagination-button:hover:not(:disabled) {
    background: #818cf8;
    border-color: #818cf8;
    color: white;
  }

  .pagination-text {
    color: #e5e7eb;
  }

  .pagination-total {
    color: #9ca3af;
  }
}

/* Responsive */
@media (max-width: 768px) {
  .user-reviews-container {
    padding: 1rem;
  }

  .reviews-header {
    padding: 1.5rem 0;
    flex-direction: column;
    align-items: stretch;
    gap: 1rem;
  }

  .header-content {
    flex-direction: column;
    align-items: stretch;
  }

  .title-section {
    justify-content: center;
  }

  .reviews-header h2 {
    font-size: 1.75rem;
  }

  .sort-control {
    justify-content: space-between;
    width: 100%;
  }

  .sort-control label {
    font-size: 0.875rem;
  }

  .sort-control select {
    flex: 1;
    max-width: 200px;
  }

  .reviews-grid {
    grid-template-columns: 1fr;
    gap: 1.25rem;
  }

  .card-header {
    flex-direction: column;
    align-items: start;
    gap: 0.75rem;
  }

  .rating-display {
    align-self: start;
  }

  .pagination-container {
    flex-wrap: wrap;
    gap: 1rem;
    padding: 1.5rem 1rem;
  }

  .pagination-info {
    order: -1;
    width: 100%;
  }

  .pagination-button {
    width: 2.25rem;
    height: 2.25rem;
  }
}

@media (max-width: 480px) {
  .reviews-header h2 {
    font-size: 1.5rem;
  }

  .title-section i {
    font-size: 1.5rem;
  }

  .reviews-grid {
    gap: 1rem;
  }

  .review-card {
    padding: 1.25rem;
  }

  .site-name {
    font-size: 1.125rem;
  }

  .comment-section {
    padding: 0.875rem;
  }

  .status-badge {
    font-size: 0.85rem;
    padding: 0.5rem 0.875rem;
  }

  .status-icon-wrapper {
    width: 1.25rem;
    height: 1.25rem;
  }

  .status-icon {
    width: 0.75rem;
    height: 0.75rem;
  }

  .rejection-box {
    padding: 1rem;
  }

  .view-site-button {
    padding: 0.75rem 1.25rem;
    font-size: 0.9rem;
  }
}

@media (min-width: 1400px) {
  .reviews-grid {
    grid-template-columns: repeat(3, 1fr);
  }
}
</style>
