<template>
  <div class="container mx-auto px-4 py-10">
    <!-- Loading state -->
    <div v-if="loading" class="max-w-4xl mx-auto">
      <div class="bg-white rounded-2xl shadow-xl overflow-hidden border border-slate-200 animate-pulse">
        <div class="bg-slate-200 h-64"></div>
        <div class="p-8 space-y-4">
          <div class="h-6 bg-slate-200 rounded w-3/4"></div>
          <div class="h-4 bg-slate-200 rounded w-1/2"></div>
        </div>
      </div>
    </div>

    <!-- Error state -->
    <div v-else-if="error" class="max-w-4xl mx-auto">
      <div class="bg-red-50 border border-red-200 rounded-2xl p-8 text-center">
        <font-awesome-icon :icon="['fas', 'exclamation-circle']" class="w-16 h-16 text-red-500 mb-4" />
        <h2 class="text-2xl font-bold text-red-800 mb-2">Error al cargar el sitio</h2>
        <p class="text-red-600">{{ error }}</p>
      </div>
    </div>

    <!-- Content -->
    <div v-else-if="site" class="max-w-4xl mx-auto">
      <!-- Card principal -->
      <div class="bg-white rounded-2xl shadow-xl overflow-hidden border border-slate-200">
        <!-- Encabezado -->
        <div class="bg-gradient-to-r from-indigo-600 to-purple-600 p-6 md:p-8">
          <h1 class="text-3xl md:text-4xl lg:text-5xl font-bold text-gray-900 mb-4">
            {{ site.name }}
          </h1>

          <!-- Ubicación -->
          <div class="flex items-center text-gray-700 mb-4">
            <font-awesome-icon :icon="['fas', 'location-dot']" class="w-5 h-5 mr-2 flex-shrink-0" />
            <span class="text-lg md:text-xl">
              {{ site.city }}, {{ site.province }}
            </span>
          </div>

          <!-- Estado de conservación -->
          <div class="inline-flex items-center">
            <span
              :class="getStatusColor(site.conservation_status)"
              class="px-4 py-2 rounded-full text-sm font-semibold border-2 backdrop-blur-sm bg-white/10"
            >
              Estado: {{ site.conservation_status }}
            </span>
          </div>
        </div>

        <!-- Contenido -->
        <div class="p-6 md:p-8">
          <!-- Galería de Imágenes -->
          <div class="mb-8">
            <div class="flex items-center mb-5">
              <div class="p-2 bg-emerald-100 rounded-lg mr-3">
                <font-awesome-icon :icon="['fas', 'images']" class="w-5 h-5 text-emerald-600" />
              </div>
              <h2 class="text-xl md:text-2xl font-semibold text-slate-800">
                Galería de Imágenes
              </h2>
            </div>

            <!-- Imagen de Portada -->
            <div class="mb-6 rounded-xl overflow-hidden shadow-lg border-2 border-slate-200">
              <img
                :src="coverImage.url"
                :alt="coverImage.alt"
                class="w-full h-64 md:h-96 object-cover hover:scale-105 transition-transform duration-500"
              />
              <div class="bg-slate-50 px-4 py-3 border-t border-slate-200">
                <p class="text-sm text-slate-600 italic">{{ coverImage.caption }}</p>
              </div>
            </div>

            <!-- Carrusel de Imágenes -->
            <div class="relative">
              <div class="overflow-hidden rounded-xl">
                <div class="flex transition-transform duration-500 ease-in-out"
                     :style="{ transform: `translateX(-${currentImageIndex * 100}%)` }">
                  <div
                    v-for="(image, index) in carouselImages"
                    :key="index"
                    class="min-w-full"
                  >
                    <div class="relative group">
                      <img
                        :src="image.url"
                        :alt="image.alt"
                        class="w-full h-48 md:h-64 object-cover rounded-xl shadow-md"
                      />
                      <div class="absolute bottom-0 left-0 right-0 bg-gradient-to-t from-black/70 to-transparent
                                  p-4 rounded-b-xl opacity-0 group-hover:opacity-100 transition-opacity duration-300">
                        <p class="text-white text-sm font-medium">{{ image.caption }}</p>
                      </div>
                    </div>
                  </div>
                </div>
              </div>

              <!-- Controles del Carrusel -->
              <button
                @click="previousImage"
                class="absolute left-2 top-1/2 -translate-y-1/2 bg-white/90 hover:bg-white
                       rounded-full p-3 shadow-lg transition-all duration-300 hover:scale-110
                       focus:outline-none focus:ring-2 focus:ring-emerald-500"
                aria-label="Imagen anterior"
              >
                <font-awesome-icon :icon="['fas', 'chevron-left']" class="w-5 h-5 text-slate-700" />
              </button>

              <button
                @click="nextImage"
                class="absolute right-2 top-1/2 -translate-y-1/2 bg-white/90 hover:bg-white
                       rounded-full p-3 shadow-lg transition-all duration-300 hover:scale-110
                       focus:outline-none focus:ring-2 focus:ring-emerald-500"
                aria-label="Imagen siguiente"
              >
                <font-awesome-icon :icon="['fas', 'chevron-right']" class="w-5 h-5 text-slate-700" />
              </button>

              <!-- Indicadores -->
              <div class="flex justify-center gap-2 mt-4">
                <button
                  v-for="(image, index) in carouselImages"
                  :key="index"
                  @click="currentImageIndex = index"
                  :class="[
                    'w-2.5 h-2.5 rounded-full transition-all duration-300',
                    currentImageIndex === index
                      ? 'bg-emerald-600 w-8'
                      : 'bg-slate-300 hover:bg-slate-400'
                  ]"
                  :aria-label="`Ir a imagen ${index + 1}`"
                ></button>
              </div>
            </div>
          </div>

          <!-- Descripción breve -->
          <div class="mb-6">
            <button
              @click="isbriefDescriptionExpanded = !isbriefDescriptionExpanded"
              class="w-full flex items-center justify-between p-4 bg-gradient-to-r from-blue-50 to-cyan-50
                     hover:from-blue-100 hover:to-cyan-100 rounded-xl transition-all duration-300
                     border-2 border-blue-200 hover:border-blue-300 hover:shadow-md group"
            >
              <h2 class="text-xl md:text-2xl font-semibold text-blue-800 flex items-center gap-3">
                <div class="p-2 bg-blue-100 rounded-lg group-hover:bg-blue-200 transition-colors">
                  <font-awesome-icon :icon="['fas', 'file-lines']" class="w-5 h-5 text-blue-600" />
                </div>
                Descripción Breve
              </h2>
              <font-awesome-icon
                :icon="['fas', isbriefDescriptionExpanded ? 'chevron-up' : 'chevron-down']"
                class="w-6 h-6 text-blue-600 flex-shrink-0 transition-transform duration-300"
                :class="{ 'rotate-180': isbriefDescriptionExpanded }"
              />
            </button>

            <transition name="fade-slide">
              <div
                v-if="isbriefDescriptionExpanded"
                class="mt-4 p-6 bg-gradient-to-r from-blue-50/50 to-cyan-50/50 border-l-4 border-blue-500
                       rounded-r-xl shadow-sm"
              >
                <p class="text-slate-700 leading-relaxed text-base md:text-lg">
                  {{ site.brief_description }}
                </p>
              </div>
            </transition>
          </div>

          <!-- Descripción completa -->
          <div class="mb-8">
            <button
              @click="isDescriptionExpanded = !isDescriptionExpanded"
              class="w-full flex items-center justify-between p-4 bg-gradient-to-r from-purple-50 to-pink-50
                     hover:from-purple-100 hover:to-pink-100 rounded-xl transition-all duration-300
                     border-2 border-purple-200 hover:border-purple-300 hover:shadow-md group"
            >
              <h2 class="text-xl md:text-2xl font-semibold text-purple-800 flex items-center gap-3">
                <div class="p-2 bg-purple-100 rounded-lg group-hover:bg-purple-200 transition-colors">
                  <font-awesome-icon :icon="['fas', 'book-open']" class="w-5 h-5 text-purple-600" />
                </div>
                Descripción Completa
              </h2>
              <font-awesome-icon
                :icon="['fas', isDescriptionExpanded ? 'chevron-up' : 'chevron-down']"
                class="w-6 h-6 text-purple-600 flex-shrink-0 transition-transform duration-300"
                :class="{ 'rotate-180': isDescriptionExpanded }"
              />
            </button>

            <transition name="fade-slide">
              <div
                v-if="isDescriptionExpanded"
                class="mt-4 p-6 bg-gradient-to-r from-purple-50/50 to-pink-50/50 border-l-4 border-purple-500
                       rounded-r-xl shadow-sm"
              >
                <p class="text-slate-700 leading-relaxed text-base md:text-lg">
                  {{ site.full_description }}
                </p>
              </div>
            </transition>
          </div>

          <!-- Mapa -->
          <div v-if="site.latitude && site.longitude" class="mb-8">
            <div class="flex items-center mb-4">
              <div class="p-2 bg-green-100 rounded-lg mr-3">
                <font-awesome-icon :icon="['fas', 'map-location-dot']" class="w-5 h-5 text-green-600" />
              </div>
              <h2 class="text-xl md:text-2xl font-semibold text-slate-800">
                Ubicación en el Mapa
              </h2>
            </div>
            <div class="rounded-xl overflow-hidden shadow-lg border-2 border-slate-200">
              <l-map
                ref="map"
                v-model:zoom="zoom"
                :center="[site.latitude, site.longitude]"
                style="height: 400px; width: 100%"
              >
                <l-tile-layer
                  url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
                  layer-type="base"
                  name="OpenStreetMap"
                  attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
                ></l-tile-layer>
                <l-marker :lat-lng="[site.latitude, site.longitude]">
                  <l-popup>
                    <strong>{{ site.name }}</strong><br>
                    {{ site.city }}, {{ site.province }}
                  </l-popup>
                </l-marker>
              </l-map>
            </div>
          </div>

          <!-- Tags -->
          <div v-if="site.tags && site.tags.length > 0" class="mt-8">
            <div class="flex items-center mb-5">
              <div class="p-2 bg-indigo-100 rounded-lg mr-3">
                <font-awesome-icon :icon="['fas', 'tags']" class="w-5 h-5 text-indigo-600" />
              </div>
              <h2 class="text-xl md:text-2xl font-semibold text-slate-800">
                Etiquetas
              </h2>
            </div>

            <div class="flex flex-wrap gap-2 md:gap-3">
              <a
                v-for="(tag, index) in site.tags"
                :key="index"
                href="#"
                @click.prevent="handleTagClick(tag)"
                class="px-4 py-2 bg-indigo-50 hover:bg-indigo-100 text-indigo-700
                       rounded-full text-sm md:text-base font-medium
                       transition-all duration-300 hover:shadow-lg hover:shadow-indigo-200/50
                       border border-indigo-100 hover:border-indigo-300
                       hover:scale-105 active:scale-95"
              >
                {{ tag }}
              </a>
            </div>
          </div>
        </div>
      </div>

      <!-- Footer informativo -->
      <div class="mt-8 text-center">
        <p class="text-sm text-slate-600 bg-white/60 backdrop-blur-sm inline-block px-6 py-3 rounded-full border border-slate-200">
          <font-awesome-icon :icon="['fas', 'hand-pointer']" class="w-4 h-4 mr-2 text-indigo-500" />
          Haz clic en las etiquetas para explorar sitios relacionados
        </p>
      </div>
    </div>
  </div>

  <!-- Sección de Reseñas -->
  <div class="container mx-auto px-4 py-10">
    <div class="max-w-4xl mx-auto bg-white rounded-2xl shadow-xl overflow-hidden border border-slate-200">
      <div class="bg-gradient-to-r from-amber-500 to-orange-500 p-6 md:p-8">
        <div class="flex items-center justify-between">
          <div class="flex items-center gap-4">
            <div class="p-3 bg-white/20 rounded-xl backdrop-blur-sm">
              <font-awesome-icon :icon="['fas', 'star']" class="w-7 h-7 text-gray-900" />
            </div>
            <div>
              <h2 class="text-3xl md:text-4xl font-bold text-gray-900 mb-1">
                Reseñas
              </h2>
              <p class="text-gray-900 text-sm md:text-base">
                Lo que dicen los visitantes
              </p>
            </div>
          </div>
          <div v-if="reviewsData" class="text-right">
            <div class="text-3xl font-bold text-gray-800">{{ reviewsData.total }}</div>
            <div class="text-gray-800 text-sm">reseñas</div>
          </div>
        </div>
      </div>

      <div class="p-6 md:p-8">
        <!-- Loading state para reseñas -->
        <div v-if="reviewsLoading" class="space-y-4">
          <div v-for="i in 3" :key="i" class="animate-pulse">
            <div class="border border-slate-200 rounded-xl p-5">
              <div class="flex items-center gap-3 mb-3">
                <div class="w-12 h-12 bg-slate-200 rounded-full"></div>
                <div class="flex-1">
                  <div class="h-4 bg-slate-200 rounded w-32 mb-2"></div>
                  <div class="h-3 bg-slate-200 rounded w-24"></div>
                </div>
              </div>
              <div class="h-3 bg-slate-200 rounded w-full mb-2"></div>
              <div class="h-3 bg-slate-200 rounded w-3/4"></div>
            </div>
          </div>
        </div>

        <!-- Error state para reseñas -->
        <div v-else-if="reviewsError" class="text-center py-12">
          <font-awesome-icon :icon="['fas', 'exclamation-triangle']" class="w-12 h-12 text-orange-500 mb-4" />
          <p class="text-slate-600">{{ reviewsError }}</p>
        </div>

        <!-- Sin reseñas -->
        <div v-else-if="!reviews || reviews.length === 0" class="text-center py-12">
          <font-awesome-icon :icon="['fas', 'comment-slash']" class="w-16 h-16 text-slate-300 mb-4" />
          <h3 class="text-xl font-semibold text-slate-700 mb-2">Aún no hay reseñas</h3>
          <p class="text-slate-500">Sé el primero en compartir tu experiencia</p>
        </div>

        <!-- Lista de reseñas -->
        <div v-else class="space-y-4">
          <div
            v-for="review in reviews"
            :key="review.id"
            class="border border-slate-200 rounded-xl p-5 hover:shadow-md transition-shadow duration-300
                   bg-gradient-to-br from-white to-slate-50"
          >
            <!-- Header de la reseña -->
            <div class="flex items-start justify-between mb-4">
              <div class="flex items-center gap-3">
                <div class="w-12 h-12 bg-gradient-to-br from-indigo-500 to-purple-500 rounded-full
                           flex items-center justify-center text-gray-950 font-bold text-lg">
                  {{ getInitials(review.user_name) }}
                </div>
                <div>
                  <h4 class="font-semibold text-slate-800">{{ review.user_name }}</h4>
                  <p class="text-sm text-slate-500">{{ formatDate(review.created_at) }}</p>
                </div>
              </div>

              <!-- Calificación con estrellas -->
              <div class="flex items-center gap-1">
                <font-awesome-icon
                  v-for="star in 5"
                  :key="star"
                  :icon="['fas', 'star']"
                  :class="star <= review.rating ? 'text-amber-400' : 'text-slate-300'"
                  class="w-4 h-4"
                />
              </div>
            </div>

            <!-- Comentario -->
            <p class="text-slate-700 leading-relaxed">
              {{ review.comment }}
            </p>
          </div>
        </div>

        <!-- Paginación -->
        <div v-if="reviewsData && reviewsData.total_pages > 1" class="mt-8 flex justify-center gap-2">
          <button
            @click="loadReviews(currentPage - 1)"
            :disabled="currentPage === 1"
            class="px-4 py-2 rounded-lg border border-slate-300 hover:bg-slate-50
                   disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
          >
            <font-awesome-icon :icon="['fas', 'chevron-left']" class="w-4 h-4" />
          </button>

          <div class="flex items-center gap-1">
            <button
              v-for="page in displayPages"
              :key="page"
              @click="loadReviews(page)"
              :class="[
                'px-4 py-2 rounded-lg border transition-colors',
                page === currentPage
                  ? 'bg-amber-500 text-white border-amber-500'
                  : 'border-slate-300 hover:bg-slate-50'
              ]"
            >
              {{ page }}
            </button>
          </div>

          <button
            @click="loadReviews(currentPage + 1)"
            :disabled="currentPage === reviewsData.total_pages"
            class="px-4 py-2 rounded-lg border border-slate-300 hover:bg-slate-50
                   disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
          >
            <font-awesome-icon :icon="['fas', 'chevron-right']" class="w-4 h-4" />
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick, computed } from 'vue'
import { useRoute } from 'vue-router'
import "leaflet/dist/leaflet.css"
import { LMap, LTileLayer, LMarker, LPopup } from "@vue-leaflet/vue-leaflet"
import L from 'leaflet'

// Fix para los iconos de Leaflet
delete L.Icon.Default.prototype._getIconUrl
L.Icon.Default.mergeOptions({
  iconRetinaUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-icon-2x.png',
  iconUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-icon.png',
  shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-shadow.png',
})

const route = useRoute()
const site = ref(null)
const loading = ref(true)
const error = ref(null)
const isDescriptionExpanded = ref(false)
const isbriefDescriptionExpanded = ref(false)
const zoom = ref(13)
const map = ref(null)

// Imágenes hardcodeadas
const coverImage = ref({
  url: 'https://images.unsplash.com/photo-1568454537842-d933259bb258?w=1200&h=800&fit=crop',
  alt: 'Vista panorámica del sitio histórico',
  caption: 'Vista principal del sitio histórico y sus alrededores'
})

const carouselImages = ref([
  {
    url: 'https://images.unsplash.com/photo-1513635269975-59663e0ac1ad?w=800&h=600&fit=crop',
    alt: 'Detalle arquitectónico del sitio',
    caption: 'Detalles arquitectónicos del período colonial'
  },
  {
    url: 'https://images.unsplash.com/photo-1555881400-74d7acaacd8b?w=800&h=600&fit=crop',
    alt: 'Interior del edificio histórico',
    caption: 'Interior preservado con elementos originales'
  },
  {
    url: 'https://images.unsplash.com/photo-1518005020951-eccb494ad742?w=800&h=600&fit=crop',
    alt: 'Elementos decorativos antiguos',
    caption: 'Ornamentación característica de la época'
  },
  {
    url: 'https://images.unsplash.com/photo-1504609773096-104ff2c73ba4?w=800&h=600&fit=crop',
    alt: 'Fachada lateral del sitio',
    caption: 'Fachada lateral con elementos restaurados'
  }
])

const currentImageIndex = ref(0)

// Estados para reseñas
const reviews = ref([])
const reviewsData = ref(null)
const reviewsLoading = ref(false)
const reviewsError = ref(null)
const currentPage = ref(1)

const nextImage = () => {
  currentImageIndex.value = (currentImageIndex.value + 1) % carouselImages.value.length
}

const previousImage = () => {
  currentImageIndex.value = currentImageIndex.value === 0
    ? carouselImages.value.length - 1
    : currentImageIndex.value - 1
}

const getStatusColor = (status) => {
  const colors = {
    "Excelente": "bg-green-100 text-green-800 border-green-300",
    "Bueno": "bg-blue-100 text-blue-800 border-blue-300",
    "Regular": "bg-yellow-100 text-yellow-800 border-yellow-300",
    "Malo": "bg-orange-100 text-orange-800 border-orange-300",
    "Crítico": "bg-red-100 text-red-800 border-red-300"
  }
  return colors[status] || "bg-slate-100 text-slate-800 border-slate-300"
}

const handleTagClick = (tag) => {
  console.log('Tag clicked:', tag)
  // Aquí se implementa la lógica para los tags
}

// Función para obtener iniciales del nombre
const getInitials = (name) => {
  if (!name) return '?'
  const parts = name.trim().split(' ')
  if (parts.length >= 2) {
    return (parts[0][0] + parts[1][0]).toUpperCase()
  }
  return name.substring(0, 2).toUpperCase()
}

// Función para formatear fecha
const formatDate = (dateString) => {
  if (!dateString) return ''
  const date = new Date(dateString)
  const options = { year: 'numeric', month: 'long', day: 'numeric' }
  return date.toLocaleDateString('es-ES', options)
}

// Computed para páginas a mostrar en paginación
const displayPages = computed(() => {
  if (!reviewsData.value) return []
  const total = reviewsData.value.total_pages
  const current = currentPage.value
  const pages = []

  // Mostrar máximo 5 páginas
  let start = Math.max(1, current - 2)
  let end = Math.min(total, start + 4)

  // Ajustar inicio si estamos cerca del final
  if (end - start < 4) {
    start = Math.max(1, end - 4)
  }

  for (let i = start; i <= end; i++) {
    pages.push(i)
  }

  return pages
})

// Función para cargar reseñas
const loadReviews = async (page = 1) => {
  if (!route.params.siteId) return

  try {
    reviewsLoading.value = true
    reviewsError.value = null

    const params = new URLSearchParams()
    params.append('site_id', route.params.siteId)
    params.append('page', page)

    const res = await fetch(`http://localhost:5000/api/site/reviews?${params}`)

    if (!res.ok) {
      throw new Error(`Error ${res.status}: ${res.statusText}`)
    }

    const data = await res.json()

    if (data.error) {
      throw new Error(data.error)
    }

    reviews.value = data.reviews || []
    reviewsData.value = data
    currentPage.value = page

  } catch (err) {
    console.error('Error al cargar reseñas:', err)
    reviewsError.value = err.message || 'No se pudieron cargar las reseñas'
  } finally {
    reviewsLoading.value = false
  }
}

onMounted(async () => {
  try {
    loading.value = true
    const params = new URLSearchParams()
    params.append("site_id", route.params.siteId)
    const res = await fetch(`http://localhost:5000/api/site/get?${params}`)

    if (!res.ok) {
      throw new Error(`Error ${res.status}: ${res.statusText}`)
    }

    const data = await res.json()

    if (data.error) {
      throw new Error(data.error)
    }

    site.value = data

    // Esperar a que el DOM se actualice antes de invalidar el tamaño del mapa
    await nextTick()
    if (map.value && map.value.leafletObject) {
      setTimeout(() => {
        map.value.leafletObject.invalidateSize()
      }, 100)
    }

    // Cargar reseñas después de cargar el sitio
    await loadReviews(1)

  } catch (err) {
    console.error("Error al obtener el sitio:", err)
    error.value = err.message || "No se pudo cargar el sitio histórico"
  } finally {
    loading.value = false
  }
})
</script>

<style scoped>
.fade-slide-enter-active {
  transition: all 0.4s ease-out;
}

.fade-slide-leave-active {
  transition: all 0.3s ease-in;
}

.fade-slide-enter-from {
  opacity: 0;
  transform: translateY(-10px);
}

.fade-slide-leave-to {
  opacity: 0;
  transform: translateY(-5px);
}

/* Asegurar que el mapa se renderice correctamente */
:deep(.leaflet-container) {
  font-family: inherit;
}
</style>
