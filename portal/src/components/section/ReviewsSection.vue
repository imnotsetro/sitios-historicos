<template>
  <div class="container mx-auto px-4 py-10">
    <div class="max-w-5xl mx-auto">
      <!-- Mensaje de Mantenimiento -->
      <div v-if="isMaintenanceMode" class="bg-blue-50 dark:bg-blue-900/20 border-2 border-blue-300 dark:border-blue-700 rounded-2xl p-8 mb-8 text-center">
        <font-awesome-icon :icon="['fas', 'wrench']" class="w-16 h-16 text-blue-500 dark:text-blue-400 mb-4" />
        <h3 class="text-2xl font-bold text-blue-800 dark:text-blue-300 mb-2">
          Modo Mantenimiento
        </h3>
        <p class="text-blue-600 dark:text-blue-400 text-lg">
          Las reseñas están temporalmente deshabilitadas por mantenimiento
        </p>
      </div>

      <!-- Header Compacto con estadísticas destacadas -->
      <div v-else class="bg-gradient-to-br from-amber-400 via-orange-400 to-red-400 dark:from-amber-600 dark:via-orange-600 dark:to-red-600
                  rounded-3xl shadow-2xl p-8 mb-8 relative overflow-hidden">
        <!-- Patrón decorativo de fondo -->
        <div class="absolute inset-0 opacity-10">
          <div class="absolute top-0 right-0 w-64 h-64 bg-white rounded-full -mr-32 -mt-32"></div>
          <div class="absolute bottom-0 left-0 w-48 h-48 bg-white rounded-full -ml-24 -mb-24"></div>
        </div>

        <div class="relative">
          <div class="flex flex-col md:flex-row items-center justify-between gap-6">
            <!-- Título y estadísticas -->
            <div class="flex items-center gap-6">
              <div class="bg-white/20 backdrop-blur-md p-4 rounded-2xl shadow-lg">
                <font-awesome-icon :icon="['fas', 'star']" class="w-10 h-10 text-gray-800 dark:text-white" />
              </div>

              <div>
                <h2 class="text-4xl md:text-5xl font-black text-gray-800 dark:text-white mb-2 drop-shadow-lg">
                  Reseñas
                </h2>
                <p class="text-gray-700 dark:text-white text-base md:text-lg font-medium">
                  Experiencias de nuestros visitantes
                </p>
              </div>
            </div>

            <!-- Estadísticas en cards -->
            <div class="flex items-center gap-4">
              <!-- Calificación promedio -->
              <div v-if="averageRating !== null"
                   class="bg-white/95 dark:bg-gray-800/95 backdrop-blur-md rounded-2xl px-6 py-4 shadow-xl">
                <div class="flex flex-col items-center">
                  <div class="flex items-center gap-2 mb-1">
                    <font-awesome-icon :icon="['fas', 'star']" class="w-5 h-5 text-amber-500" />
                    <span class="text-4xl font-black text-gray-800 dark:text-white">
                      {{ averageRating.toFixed(1) }}
                    </span>
                  </div>
                  <div class="text-gray-500 dark:text-gray-400 text-sm font-semibold">de 5.0</div>
                </div>
              </div>

              <!-- Total de reseñas -->
              <div v-if="totalAcceptedReviews !== null"
                   class="bg-white/95 dark:bg-gray-800/95 backdrop-blur-md rounded-2xl px-6 py-4 shadow-xl">
                <div class="flex flex-col items-center">
                  <div class="text-4xl font-black text-gray-800 dark:text-white mb-1">
                    {{ totalAcceptedReviews }}
                  </div>
                  <div class="text-gray-500 dark:text-gray-400 text-sm font-semibold">
                    {{ totalAcceptedReviews === 1 ? 'reseña' : 'reseñas' }}
                  </div>
                </div>
              </div>
            </div>
          </div>

          <!-- Botón Escribir Reseña -->
          <div class="mt-6">
            <button
              @click="!isLoggedIn ? loginWithGoogle() : showReviewModal = true"
              :disabled="!canUserReview"
              class="w-full md:w-auto px-8 py-4 bg-white hover:bg-gray-50 text-gray-800 font-bold text-lg
                     rounded-2xl transition-all duration-300 hover:shadow-2xl hover:scale-105 active:scale-95
                     disabled:opacity-50 disabled:cursor-not-allowed disabled:hover:scale-100
                     flex items-center justify-center gap-3 shadow-xl"
              :title="getReviewButtonTitle()"
            >
              <font-awesome-icon :icon="['fas', 'pen-to-square']" class="w-6 h-6" />
              <span v-if="!isLoggedIn">Inicia sesión para escribir</span>
              <span v-else-if="!canUserReview">Ya tienes una reseña</span>
              <span v-else>Escribir una reseña</span>
            </button>
          </div>
        </div>
      </div>

      <!-- Loading state -->
      <div v-if="loading" class="grid md:grid-cols-2 gap-6">
        <div v-for="i in 2" :key="i" class="animate-pulse">
          <div class="bg-white dark:bg-gray-800 rounded-2xl p-6 shadow-lg">
            <div class="flex items-center gap-4 mb-4">
              <div class="w-14 h-14 bg-slate-200 dark:bg-slate-700 rounded-full"></div>
              <div class="flex-1">
                <div class="h-4 bg-slate-200 dark:bg-slate-700 rounded w-32 mb-2"></div>
                <div class="h-3 bg-slate-200 dark:bg-slate-700 rounded w-24"></div>
              </div>
            </div>
            <div class="h-3 bg-slate-200 dark:bg-slate-700 rounded w-full mb-2"></div>
            <div class="h-3 bg-slate-200 dark:bg-slate-700 rounded w-3/4"></div>
          </div>
        </div>
      </div>

      <!-- Error state (NO mostrar si es mantenimiento) -->
      <div v-else-if="error && !isMaintenanceMode" class="bg-white dark:bg-gray-800 rounded-2xl p-12 text-center shadow-lg">
        <font-awesome-icon :icon="['fas', 'exclamation-triangle']" class="w-16 h-16 text-orange-500 dark:text-orange-400 mb-4" />
        <p class="text-slate-600 dark:text-slate-400 text-lg">{{ error }}</p>
      </div>

      <!-- Sin reseñas -->
      <div v-else-if="displayedReviews.length === 0 && !isMaintenanceMode"
           class="bg-gradient-to-br from-slate-50 to-slate-100 dark:from-gray-800 dark:to-gray-850
                  rounded-2xl p-16 text-center shadow-lg border border-slate-200 dark:border-slate-700">
        <font-awesome-icon :icon="['fas', 'comment-slash']"
                          class="w-20 h-20 text-slate-300 dark:text-slate-600 mb-6" />
        <h3 class="text-2xl font-bold text-slate-700 dark:text-slate-300 mb-3">
          Aún no hay reseñas
        </h3>
        <p class="text-slate-500 dark:text-slate-400 text-lg">
          Sé el primero en compartir tu experiencia
        </p>
      </div>

      <!-- Lista de reseñas en grid compacto -->
      <div v-else-if="!isMaintenanceMode" class="grid md:grid-cols-2 gap-6">
        <div
          v-for="review in displayedReviews"
          :key="review.id"
          :class="[
            'group relative rounded-2xl p-6 transition-all duration-300 hover:scale-[1.02] shadow-lg hover:shadow-2xl',
            review.is_own && review.status !== 'aceptada'
              ? 'bg-gradient-to-br from-amber-50 to-orange-50 dark:from-amber-900/20 dark:to-orange-900/20 border-2 border-amber-300 dark:border-amber-700'
              : 'bg-white dark:bg-gray-800 border border-slate-200 dark:border-slate-700'
          ]"
        >
          <!-- Badge de estado (solo para reseñas propias no aceptadas) -->
          <div v-if="review.is_own && review.status !== 'aceptada'" class="absolute -top-3 -right-3">
            <span
              :class="[
                'inline-flex items-center gap-2 px-4 py-2 rounded-full text-sm font-bold shadow-lg',
                review.status === 'pendiente'
                  ? 'bg-yellow-400 text-yellow-900'
                  : 'bg-red-500 text-white'
              ]"
            >
              <font-awesome-icon
                :icon="['fas', review.status === 'pendiente' ? 'clock' : 'times-circle']"
                class="w-4 h-4"
              />
              {{ review.status === 'pendiente' ? 'Pendiente' : 'Rechazada' }}
            </span>
          </div>

          <!-- Header de la reseña -->
          <div class="flex items-start justify-between mb-4">
            <div class="flex items-center gap-3">
              <div class="relative">
                <img
                  :src="review.user_avatar"
                  :alt="review.user_name"
                  class="w-14 h-14 rounded-full object-cover ring-4 ring-amber-400/30 dark:ring-amber-600/30"
                />
                <div v-if="review.is_own"
                     class="absolute -bottom-1 -right-1 bg-indigo-500 rounded-full p-1">
                  <font-awesome-icon :icon="['fas', 'user']" class="w-3 h-3 text-white" />
                </div>
              </div>
              <div>
                <h4 class="font-bold text-slate-800 dark:text-slate-200 text-lg">
                  {{ review.user_name }}
                </h4>
                <p class="text-sm text-slate-500 dark:text-slate-400">
                  {{ formatDate(review.created_at) }}
                </p>
              </div>
            </div>

            <!-- Calificación con estrellas -->
            <div class="flex items-center gap-1 bg-amber-100 dark:bg-amber-900/30 px-3 py-2 rounded-xl">
              <font-awesome-icon
                v-for="star in 5"
                :key="star"
                :icon="['fas', 'star']"
                :class="star <= review.rating ? 'text-amber-500' : 'text-slate-300 dark:text-slate-600'"
                class="w-4 h-4"
              />
            </div>
          </div>

          <!-- Comentario -->
          <p class="text-slate-700 dark:text-slate-300 leading-relaxed mb-4 line-clamp-3">
            {{ review.comment }}
          </p>

          <!-- Botones de acción (solo para reseñas propias) -->
          <div v-if="review.is_own && canShowActions(review)"
               class="flex items-center gap-2 pt-4 border-t border-slate-200 dark:border-slate-700">
            <!-- Botón Editar -->
            <button
              v-if="review.status === 'aceptada' || review.status === 'rechazada'"
              @click="openEditModal(review)"
              class="flex-1 flex items-center justify-center gap-2 px-4 py-2.5
                     bg-blue-50 hover:bg-blue-100 dark:bg-blue-900/30 dark:hover:bg-blue-800/50
                     text-blue-600 dark:text-blue-400 font-semibold
                     rounded-xl transition-all duration-200 hover:shadow-md"
              title="Editar reseña"
            >
              <font-awesome-icon :icon="['fas', 'edit']" class="w-4 h-4" />
              Editar
            </button>

            <!-- Botón Eliminar -->
            <button
              v-if="review.status === 'aceptada'"
              @click="confirmDelete(review)"
              class="flex-1 flex items-center justify-center gap-2 px-4 py-2.5
                     bg-red-50 hover:bg-red-100 dark:bg-red-900/30 dark:hover:bg-red-800/50
                     text-red-600 dark:text-red-400 font-semibold
                     rounded-xl transition-all duration-200 hover:shadow-md"
              title="Eliminar reseña"
            >
              <font-awesome-icon :icon="['fas', 'trash']" class="w-4 h-4" />
              Eliminar
            </button>
          </div>

          <!-- Motivo de rechazo (solo si está rechazada) -->
          <div v-if="review.is_own && review.status === 'rechazada' && review.rejection_reason"
               class="mt-4 p-4 bg-red-100 dark:bg-red-900/50 border-l-4 border-red-500 dark:border-red-400 rounded-lg">
            <p class="text-sm font-bold text-red-800 dark:text-red-300 mb-2 flex items-center gap-2">
              <font-awesome-icon :icon="['fas', 'info-circle']" class="w-4 h-4" />
              Motivo del rechazo:
            </p>
            <p class="text-sm text-red-700 dark:text-red-400">{{ review.rejection_reason }}</p>
          </div>
        </div>
      </div>

      <!-- Botón Ver Todas las Reseñas -->
      <div v-if="shouldShowViewAllButton && !isMaintenanceMode" class="mt-10 text-center">
        <button
          @click="viewAllReviews"
          class="group inline-flex items-center gap-3 px-10 py-5
                 bg-gradient-to-r from-amber-500 via-orange-500 to-red-500
                 hover:from-amber-600 hover:via-orange-600 hover:to-red-600 text-gray-800
                 dark:text-white font-bold text-lg
                 rounded-2xl transition-all duration-300 hover:shadow-2xl
                 hover:scale-105 active:scale-95 shadow-xl"
        >
          <span>Ver todas las reseñas</span>
          <span class="bg-white/20 px-3 py-1 rounded-full font-black">
            {{ totalAcceptedReviews }}
          </span>
          <font-awesome-icon :icon="['fas', 'arrow-right']"
                            class="w-5 h-5 transition-transform group-hover:translate-x-1" />
        </button>
      </div>
    </div>

    <!-- Modal de Nueva/Editar Reseña -->
    <ReviewFormModal
      v-if="!isMaintenanceMode"
      :is-visible="showReviewModal"
      :is-edit-mode="isEditMode"
      :initial-rating="newReview.rating"
      :initial-comment="newReview.comment"
      @close="closeReviewModal"
      @submit="handleReviewSubmit"
    />

    <!-- Modal de Confirmación de Eliminación -->
    <DeleteReviewModal
      v-if="!isMaintenanceMode"
      :is-visible="showDeleteModal"
      :review-id="deletingReviewId"
      @close="showDeleteModal = false; deletingReviewId = null"
      @confirm="handleDeleteConfirm"
    />
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { storeToRefs } from 'pinia'
import { useAuthStore } from '@/stores'
import {apiService, baseURL} from '@/api.js'
import DeleteReviewModal from '@/components/modal/ReviewElimination.vue'
import ReviewFormModal from '@/components/modal/ReviewEditCreate.vue'

// Props
const props = defineProps({
  siteId: {
    type: [String, Number],
    required: true
  }
})

// Auth Store
const authStore = useAuthStore()
const { user, isLoggedIn } = storeToRefs(authStore)

// Estados principales
const latestReviews = ref([])
const userReview = ref(null)
const totalAcceptedReviews = ref(null)
const averageRating = ref(null)
const loading = ref(false)
const error = ref(null)

// Estado de mantenimiento
const isMaintenanceMode = ref(false)

// Estados para controlar si el usuario puede hacer review
const canUserReview = ref(true)

// Estados para modales
const showReviewModal = ref(false)
const isEditMode = ref(false)
const editingReviewId = ref(null)
const newReview = ref({
  rating: 0,
  comment: ''
})

const showDeleteModal = ref(false)
const deletingReviewId = ref(null)

// Computed para las reseñas a mostrar
const displayedReviews = computed(() => {
  const reviews = []

  // Si hay reseña del usuario, la mostramos primero
  if (userReview.value) {
    reviews.push(userReview.value)
  }

  // Agregamos las últimas reseñas (máximo 3)
  reviews.push(...latestReviews.value)

  return reviews
})

// Computed para saber si mostrar el botón "Ver todas"
const shouldShowViewAllButton = computed(() => {
  // Si hay más reseñas aceptadas que las que estamos mostrando
  if (totalAcceptedReviews.value === null) return false

  const displayedCount = displayedReviews.value.filter(r => r.status === 'aceptada').length
  return totalAcceptedReviews.value > displayedCount
})

// Computed para validar la reseña
const isReviewValid = computed(() => {
  return newReview.value.rating > 0 &&
         newReview.value.comment.length >= 20 &&
         newReview.value.comment.length <= 1000
})

const loginWithGoogle = () => {
  window.location.href = baseURL + "/api/auth/login?next=" + encodeURIComponent(window.location.href);
}

// Función para formatear fecha
const formatDate = (dateString) => {
  if (!dateString) return ''
  const date = new Date(dateString)
  const options = { year: 'numeric', month: 'long', day: 'numeric' }
  return date.toLocaleDateString('es-ES', options)
}

// Función para determinar si se pueden mostrar acciones
const canShowActions = (review) => {
  return review.is_own && review.status !== 'pendiente'
}

// Función para obtener el título del botón (tooltip)
const getReviewButtonTitle = () => {
  if (!isLoggedIn.value) {
    return 'Debes iniciar sesión para escribir una reseña'
  }
  if (!canUserReview.value) {
    return 'Ya tienes una reseña para este sitio. Solo puedes tener una reseña por sitio histórico.'
  }
  return 'Haz clic para escribir una reseña'
}

// Función para abrir modal de edición
const openEditModal = (review) => {
  isEditMode.value = true
  editingReviewId.value = review.id
  newReview.value = {
    rating: review.rating,
    comment: review.comment
  }
  showReviewModal.value = true
}

// Función para cerrar modal de reseña
const closeReviewModal = () => {
  showReviewModal.value = false
  isEditMode.value = false
  editingReviewId.value = null
  newReview.value = {
    rating: 0,
    comment: ''
  }
}

// Función para confirmar eliminación
const confirmDelete = (review) => {
  deletingReviewId.value = review.id
  showDeleteModal.value = true
}

// Función para cargar datos del sitio (promedio)
const loadSiteData = async () => {
  try {
    const res = await apiService.get(`api/sites/${props.siteId}`)
    const data = res.data

    if (data.error) {
      throw new Error(data.error)
    }

    averageRating.value = data.reviews_average || null
  } catch (err) {
    console.error('Error al cargar datos del sitio:', err)
  }
}

// Función para verificar si es error de mantenimiento
const checkMaintenanceError = (err) => {
  if (err.response?.status === 503 && err.response?.data?.maintenance) {
    return true
  }
  if (err.response?.data?.error?.includes('mantenimiento')) {
    return true
  }
  return false
}

// Función para cargar las últimas reseñas
const loadLatestReviews = async () => {
  if (!props.siteId) return

  try {
    loading.value = true
    error.value = null
    isMaintenanceMode.value = false

    const res = await apiService.get(`api/sites/${props.siteId}/reviews/latest`)

    // Verificar si la respuesta es un error de mantenimiento
    if (res.status === 503) {
      isMaintenanceMode.value = true
      return
    }

    const data = res.data

    if (data.error) {
      throw new Error(data.error)
    }

    latestReviews.value = data.latest_reviews || []
    userReview.value = data.user_review || null
    totalAcceptedReviews.value = data.total_accepted_reviews || 0

    // Actualizar canUserReview basado en si el usuario ya tiene una reseña
    canUserReview.value = !userReview.value
  } catch (err) {
    console.error('Error al cargar reseñas:', err)

    // Verificar si es error de mantenimiento
    if (checkMaintenanceError(err)) {
      isMaintenanceMode.value = true
      error.value = null // No mostrar error si es mantenimiento
    } else {
      error.value = err.response?.data?.error || err.message || 'No se pudieron cargar las reseñas'
    }
  } finally {
    loading.value = false
  }
}

// Función para manejar envío/edición de reseña
const handleReviewSubmit = async (reviewData) => {
  if (isMaintenanceMode.value) {
    throw new Error('Las reseñas están temporalmente deshabilitadas por mantenimiento')
  }

  if (!isLoggedIn.value || !user.value?.id) {
    throw new Error('Debes iniciar sesión para escribir una reseña')
  }

  const payload = {
    rating: reviewData.rating,
    comment: reviewData.comment,
    userID: user.value.id
  }

  try {
    if (isEditMode.value) {
      // Actualizar reseña existente
      const res = await apiService.put(`api/sites/${props.siteId}/reviews/`, payload)
      const data = res.data

      if (data.error) {
        throw new Error(data.error)
      }
    } else {
      // Crear nueva reseña
      const res = await apiService.post(`api/sites/${props.siteId}/reviews`, payload)

      if (res.status === 409) {
        throw new Error('Ya tienes una reseña para este sitio. Solo puedes tener una reseña por sitio histórico.')
      }

      const data = res.data

      if (data.error) {
        throw new Error(data.error)
      }
    }

    // Recargar datos
    await Promise.all([
      loadLatestReviews(),
      loadSiteData()
    ])
  } catch (err) {
    console.error('Error al enviar reseña:', err)

    // Verificar si es error de mantenimiento
    if (checkMaintenanceError(err)) {
      isMaintenanceMode.value = true
    }

    throw err // Re-lanzar el error para que el modal lo maneje
  }
}

// Función para eliminar reseña
const handleDeleteConfirm = async (reviewId) => {
  if (!reviewId) return

  if (isMaintenanceMode.value) {
    throw new Error('Las reseñas están temporalmente deshabilitadas por mantenimiento')
  }

  if (!isLoggedIn.value || !user.value?.id) {
    console.error('Usuario no autenticado')
    throw new Error('Debes iniciar sesión para eliminar una reseña')
  }

  try {
    const res = await apiService.delete(`api/sites/${props.siteId}/reviews/${reviewId}`)
    const data = res.data

    if (data.error) {
      throw new Error(data.error)
    }

    // Recargar datos
    await Promise.all([
      loadLatestReviews(),
      loadSiteData()
    ])

    // Cerrar modal
    showDeleteModal.value = false
    deletingReviewId.value = null
  } catch (err) {
    console.error('Error al eliminar reseña:', err)

    // Verificar si es error de mantenimiento
    if (checkMaintenanceError(err)) {
      isMaintenanceMode.value = true
    }

    throw err // Re-lanzar el error para que el modal lo maneje
  }
}

// Emits
const emit = defineEmits(['toggle-full-view'])

// Función para ver todas las reseñas (navegar al componente completo)
const viewAllReviews = () => {
  emit('toggle-full-view', true)
}

// Cargar datos al montar
onMounted(async () => {
  await Promise.all([
    loadLatestReviews(),
    loadSiteData()
  ])
})
</script>

<style scoped>
/* Transición del modal */
.modal-enter-active,
.modal-leave-active {
  transition: all 0.3s ease;
}

.modal-enter-from,
.modal-leave-to {
  opacity: 0;
}

.modal-enter-from .bg-white,
.modal-leave-to .bg-white,
.modal-enter-from .dark\:bg-gray-800,
.modal-leave-to .dark\:bg-gray-800 {
  transform: scale(0.9);
}

/* Limitar líneas de texto */
.line-clamp-3 {
  display: -webkit-box;
  -webkit-line-clamp: 3;
  -webkit-box-orient: vertical;
  overflow: hidden;
}
</style>
