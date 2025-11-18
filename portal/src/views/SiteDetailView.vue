<template>
  <div class="min-h-screen bg-slate-50 dark:bg-slate-900 transition-colors duration-300">
    <div class="container mx-auto px-4 py-10">
      <!-- Botón Volver al listado -->
      <div class="mx-auto mb-6">
        <button
          @click="goBack"
          class="inline-flex items-center gap-3 px-6 py-3 bg-white/80 dark:bg-slate-800/80 backdrop-blur-md hover:bg-white dark:hover:bg-slate-700 border border-white/20 dark:border-slate-600 text-indigo-600 dark:text-indigo-400 font-semibold rounded-xl transition-all duration-300 hover:shadow-lg hover:scale-105 active:scale-95 shadow-md"
        >
          <font-awesome-icon :icon="['fas', 'arrow-left']" class="w-5 h-5" />
          <span>Volver al listado</span>
        </button>
      </div>

      <!-- Loading state -->
      <div v-if="loading" class="mx-auto">
        <div class="bg-white/80 dark:bg-slate-800/80 backdrop-blur-md rounded-3xl shadow-xl overflow-hidden border border-white/20 dark:border-slate-700 animate-pulse">
          <div class="bg-slate-200 dark:bg-slate-700 h-96"></div>
          <div class="p-8 space-y-4">
            <div class="h-6 bg-slate-200 dark:bg-slate-700 rounded w-3/4"></div>
            <div class="h-4 bg-slate-200 dark:bg-slate-700 rounded w-1/2"></div>
          </div>
        </div>
      </div>

      <!-- Error state -->
      <div v-else-if="error" class="mx-auto">
        <div class="bg-red-50/80 dark:bg-red-900/20 backdrop-blur-md border border-red-200/50 dark:border-red-800 rounded-3xl p-8 text-center">
          <font-awesome-icon :icon="['fas', 'exclamation-circle']" class="w-16 h-16 text-red-500 dark:text-red-400 mb-4" />
          <h2 class="text-2xl font-bold text-red-800 dark:text-red-300 mb-2">Error al cargar el sitio</h2>
          <p class="text-red-600 dark:text-red-400">{{ error }}</p>
        </div>
      </div>

      <!-- Content -->
      <div v-else-if="site" class="mx-auto">
        <!-- Hero Card con Glassmorphism -->
        <div class="relative rounded-3xl overflow-hidden shadow-2xl mb-8">
          <!-- Imagen de portada como fondo -->
          <div class="relative h-80 md:h-96 lg:h-[450px]">
            <img
              :src="site.cover.url"
              :alt="site.cover.alt"
              class="absolute inset-0 w-full h-full object-cover cursor-pointer"
              @click="openImageModal(site.cover)"
            />
            <!-- Overlay gradiente -->
            <div class="absolute inset-0 bg-gradient-to-t from-black/80 via-black/40 to-transparent"></div>

            <!-- Contenido superpuesto con glassmorphism -->
            <div class="absolute bottom-0 left-0 right-0 p-6 md:p-8">
              <!-- Card glassmorphism -->
              <div class="bg-white/10 dark:bg-slate-900/30 backdrop-blur-xl rounded-2xl p-6 border border-white/20 dark:border-slate-700/50">
                <h1 class="text-3xl md:text-4xl lg:text-5xl font-bold text-white mb-3 drop-shadow-lg">
                  {{ site.name }}
                </h1>

                <!-- Ubicación -->
                <div class="flex items-center text-white/90">
                  <font-awesome-icon :icon="['fas', 'location-dot']" class="w-5 h-5 mr-2 flex-shrink-0" />
                  <span class="text-lg md:text-xl">
                    {{ site.city }}, {{ site.province }}
                  </span>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- Layout de dos columnas -->
        <div class="flex flex-col lg:flex-row gap-8">
          <!-- Sidebar sticky (30%) -->
          <aside class="lg:w-[30%] flex-shrink-0">
            <div class="lg:sticky lg:top-8 space-y-6">
              <!-- Card de información -->
              <div class="bg-white/80 dark:bg-slate-800/80 backdrop-blur-md rounded-2xl shadow-lg border border-white/20 dark:border-slate-700 p-6">
                <!-- Botón de Favoritos -->
                <div class="flex justify-center mb-6">
                  <FavoriteButton
                    :site-id="site.id"
                    :initial-is-favorite="isFavorite"
                    :initial-favorites-count="favoritesCount"
                  />
                </div>

                <!-- Rating -->
                <div v-if="site.reviews_average" class="flex items-center justify-between p-4 bg-amber-500/10 backdrop-blur-sm rounded-xl border border-amber-400/30 mb-4">
                  <div class="flex items-center gap-2">
                    <font-awesome-icon :icon="['fas', 'star']" class="w-5 h-5 text-amber-500" />
                    <span class="font-semibold text-slate-800 dark:text-slate-200">Calificación</span>
                  </div>
                  <div class="flex items-center gap-2">
                    <span class="text-2xl font-bold text-amber-600 dark:text-amber-400">{{ site.reviews_average.toFixed(1) }}</span>
                    <span class="text-sm text-slate-500 dark:text-slate-400">/ 5</span>
                  </div>
                </div>

                <!-- Cantidad de reseñas -->
                <div v-if="site.reviews_count !== undefined" class="flex items-center justify-between p-4 bg-slate-500/10 backdrop-blur-sm rounded-xl border border-slate-400/30 mb-4">
                  <div class="flex items-center gap-2">
                    <font-awesome-icon :icon="['fas', 'comments']" class="w-5 h-5 text-slate-600 dark:text-slate-400" />
                    <span class="font-semibold text-slate-800 dark:text-slate-200">Reseñas</span>
                  </div>
                  <span class="text-xl font-bold text-slate-700 dark:text-slate-300">{{ site.reviews_count }}</span>
                </div>

                <!-- Estado de conservación -->
                <div class="flex items-center justify-between p-4 bg-slate-500/10 backdrop-blur-sm rounded-xl border border-slate-400/30 mb-4">
                  <span class="font-semibold text-slate-800 dark:text-slate-200">Estado</span>
                  <span
                    :class="getStatusColorSidebar(site.conservation_status)"
                    class="px-3 py-1 rounded-full text-sm font-semibold"
                  >
                    {{ site.conservation_status }}
                  </span>
                </div>

                <!-- Ubicación -->
                <div class="p-4 bg-slate-500/10 backdrop-blur-sm rounded-xl border border-slate-400/30 mb-4">
                  <div class="flex items-center gap-2 mb-2">
                    <font-awesome-icon :icon="['fas', 'location-dot']" class="w-4 h-4 text-slate-600 dark:text-slate-400" />
                    <span class="font-semibold text-slate-800 dark:text-slate-200">Ubicación</span>
                  </div>
                  <p class="text-slate-600 dark:text-slate-400">{{ site.city }}, {{ site.province }}</p>
                </div>

                <!-- Descripción breve -->
                <div class="p-4 bg-blue-500/10 backdrop-blur-sm rounded-xl border border-blue-400/30">
                  <div class="flex items-center gap-2 mb-3">
                    <font-awesome-icon :icon="['fas', 'file-lines']" class="w-4 h-4 text-blue-600 dark:text-blue-400" />
                    <span class="font-semibold text-slate-800 dark:text-slate-200">Resumen</span>
                  </div>
                  <p
                    :class="[
                      'text-slate-600 dark:text-slate-400 text-sm leading-relaxed',
                      !isBriefDescriptionExpanded ? 'line-clamp-4' : ''
                    ]"
                  >
                    {{ site.brief_description }}
                  </p>
                  <button
                    v-if="site.brief_description && site.brief_description.length > 150"
                    @click="isBriefDescriptionExpanded = !isBriefDescriptionExpanded"
                    class="mt-2 text-blue-600 dark:text-blue-400 text-sm font-semibold hover:underline"
                  >
                    {{ isBriefDescriptionExpanded ? 'Ver menos' : 'Ver más' }}
                  </button>
                </div>
              </div>

              <!-- Tags -->
              <div v-if="site.tags && site.tags.length > 0" class="bg-white/80 dark:bg-slate-800/80 backdrop-blur-md rounded-2xl shadow-lg border border-white/20 dark:border-slate-700 p-6">
                <div class="flex items-center gap-2 mb-4">
                  <font-awesome-icon :icon="['fas', 'tags']" class="w-5 h-5 text-indigo-600 dark:text-indigo-400" />
                  <h3 class="font-semibold text-slate-800 dark:text-slate-200">Etiquetas</h3>
                </div>
                <div class="flex flex-wrap gap-2">
                  <a
                    v-for="(tag, index) in site.tags"
                    :key="index"
                    href="#"
                    @click.prevent="handleTagClick(tag)"
                    class="px-3 py-1.5 bg-indigo-500/10 dark:bg-indigo-900/30 backdrop-blur-sm hover:bg-indigo-500/20 dark:hover:bg-indigo-900/50 text-indigo-700 dark:text-indigo-300 rounded-full text-sm font-medium transition-all duration-300 border border-indigo-400/30 dark:border-indigo-700/50 hover:scale-105 active:scale-95"
                  >
                    {{ tag.name }}
                  </a>
                </div>
              </div>
            </div>
          </aside>

          <!-- Contenido principal (70%) -->
          <main class="lg:w-[70%] space-y-8">
            <!-- Galería de Imágenes -->
            <div v-if="site.images && site.images.length > 0" class="bg-white/80 dark:bg-slate-800/80 backdrop-blur-md rounded-2xl shadow-lg border border-white/20 dark:border-slate-700 p-6">
              <div class="flex items-center gap-3 mb-6">
                <div class="p-2 bg-emerald-500/20 backdrop-blur-sm rounded-lg border border-emerald-400/30">
                  <font-awesome-icon :icon="['fas', 'images']" class="w-5 h-5 text-emerald-600 dark:text-emerald-400" />
                </div>
                <h2 class="text-xl font-semibold text-slate-800 dark:text-slate-200">
                  Galería de Imágenes
                </h2>
              </div>

              <div class="relative bg-slate-100/50 dark:bg-slate-900/50 backdrop-blur-sm rounded-xl p-4 border border-slate-200/50 dark:border-slate-700/50">
                <div class="overflow-hidden rounded-lg">
                  <div
                    class="flex transition-transform duration-500 ease-in-out"
                    :style="{ transform: `translateX(-${currentImageIndex * 100}%)` }"
                  >
                    <div
                      v-for="(image, index) in site.images"
                      :key="index"
                      class="min-w-full"
                    >
                      <div class="relative group cursor-pointer" @click="openImageModal(image)">
                        <img
                          :src="image.url"
                          :alt="image.alt"
                          class="w-full h-64 md:h-80 object-cover rounded-lg"
                        />
                        <div class="absolute bottom-0 left-0 right-0 bg-black/60 backdrop-blur-sm p-4 rounded-b-lg opacity-0 group-hover:opacity-100 transition-opacity duration-300">
                          <p class="text-white text-sm font-medium">{{ image.caption }}</p>
                        </div>
                      </div>
                    </div>
                  </div>
                </div>

                <!-- Controles del Carrusel -->
                <button
                  @click="previousImage(site.images.length)"
                  class="absolute size-14 left-6 top-1/2 -translate-y-1/2 bg-white/60 dark:bg-slate-800/40 backdrop-blur-md hover:bg-white/90 dark:hover:bg-slate-700/90 rounded-full p-3 shadow-lg transition-all duration-300 hover:scale-110 focus:outline-none focus:ring-2 focus:ring-emerald-500 border border-white/20 dark:border-slate-600"
                  aria-label="Imagen anterior"
                >
                  <font-awesome-icon :icon="['fas', 'chevron-left']" class="w-4 h-4 text-slate-700 dark:text-slate-200" />
                </button>

                <button
                  @click="nextImage(site.images.length)"
                  class="absolute size-14 right-6 top-1/2 -translate-y-1/2 bg-white/40 dark:bg-slate-800/60 backdrop-blur-md hover:bg-white/40 dark:hover:bg-slate-700/90 rounded-full p-3 shadow-lg transition-all duration-300 hover:scale-110 focus:outline-none focus:ring-2 focus:ring-emerald-500 border border-white/20 dark:border-slate-600"
                  aria-label="Imagen siguiente"
                >
                  <font-awesome-icon :icon="['fas', 'chevron-right']" class="w-4 h-4 text-slate-700 dark:text-slate-200" />
                </button>

                <!-- Indicadores -->
                <div class="flex justify-center gap-2 mt-4">
                  <button
                    v-for="(image, index) in site.images"
                    :key="index"
                    @click="currentImageIndex = index"
                    :class="[
                      'h-2 rounded-full transition-all duration-300',
                      currentImageIndex === index
                        ? 'bg-emerald-600 dark:bg-emerald-500 w-6'
                        : 'bg-slate-300 dark:bg-slate-600 hover:bg-slate-400 dark:hover:bg-slate-500 w-2'
                    ]"
                    :aria-label="`Ir a imagen ${index + 1}`"
                  ></button>
                </div>
              </div>
            </div>

            <!-- Descripción completa -->
            <div class="bg-white/80 dark:bg-slate-800/80 backdrop-blur-md rounded-2xl shadow-lg border border-white/20 dark:border-slate-700 p-6">
              <div class="flex items-center gap-3 mb-6">
                <div class="p-2 bg-purple-500/20 backdrop-blur-sm rounded-lg border border-purple-400/30">
                  <font-awesome-icon :icon="['fas', 'book-open']" class="w-5 h-5 text-purple-600 dark:text-purple-400" />
                </div>
                <h2 class="text-xl font-semibold text-slate-800 dark:text-slate-200">
                  Acerca de este sitio
                </h2>
              </div>

              <div class="prose prose-slate dark:prose-invert max-w-none">
                <p
                  :class="[
                    'text-slate-700 dark:text-slate-300 leading-relaxed text-base',
                    !isDescriptionExpanded ? 'line-clamp-6' : ''
                  ]"
                >
                  {{ site.full_description }}
                </p>
                <button
                  v-if="site.full_description && site.full_description.length > 400"
                  @click="isDescriptionExpanded = !isDescriptionExpanded"
                  class="mt-4 text-purple-600 dark:text-purple-400 font-semibold hover:underline flex items-center gap-2"
                >
                  <span>{{ isDescriptionExpanded ? 'Ver menos' : 'Ver más' }}</span>
                  <font-awesome-icon
                    :icon="['fas', isDescriptionExpanded ? 'chevron-up' : 'chevron-down']"
                    class="w-4 h-4"
                  />
                </button>
              </div>
            </div>

            <!-- Mapa -->
            <div v-if="site.latitude && site.longitude" class="bg-white/80 dark:bg-slate-800/80 backdrop-blur-md rounded-2xl shadow-lg border border-white/20 dark:border-slate-700 p-6">
              <div class="flex items-center gap-3 mb-6">
                <div class="p-2 bg-green-500/20 backdrop-blur-sm rounded-lg border border-green-400/30">
                  <font-awesome-icon :icon="['fas', 'map-location-dot']" class="w-5 h-5 text-green-600 dark:text-green-400" />
                </div>
                <h2 class="text-xl font-semibold text-slate-800 dark:text-slate-200">
                  Ubicación en el Mapa
                </h2>
              </div>
              <div class="rounded-xl overflow-hidden border border-slate-200/50 dark:border-slate-700/50">
                <l-map
                  ref="map"
                  v-model:zoom="zoom"
                  :center="[site.latitude, site.longitude]"
                  style="height: 400px; width: 100%"
                  class="z-0"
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
                      {{ site.brief_description }}
                    </l-popup>
                  </l-marker>
                </l-map>
              </div>
            </div>
          </main>
        </div>
      </div>
    </div>

    <!-- Sección de Reseñas -->
    <ReviewsWrapper v-if="site" :site-id="route.params.siteId" />

    <!-- Modal de Imagen Ampliada -->
    <div
      v-if="showImageModal && selectedImage"
      class="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/90 backdrop-blur-sm"
      @click.self="closeImageModal"
    >
      <div class="relative max-w-7xl w-full max-h-[90vh]">
        <!-- Botón cerrar -->
        <button
          @click="closeImageModal"
          class="absolute -top-12 right-0 p-2 bg-white/10 hover:bg-white/20 rounded-lg transition-colors z-10"
        >
          <font-awesome-icon :icon="['fas', 'times']" class="w-6 h-6 text-white" />
        </button>

        <!-- Imagen -->
        <div class="bg-gray-100 dark:bg-gray-800 rounded-2xl overflow-hidden shadow-2xl">
          <img
            :src="selectedImage.url"
            :alt="selectedImage.alt"
            class="w-full h-auto max-h-[80vh] object-contain"
          />
          <div v-if="selectedImage.caption" class="p-4 bg-slate-50 dark:bg-slate-700">
            <p class="text-slate-700 dark:text-slate-300 text-center">{{ selectedImage.caption }}</p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick } from 'vue'
import { useRoute } from 'vue-router'
import "leaflet/dist/leaflet.css"
import { LMap, LTileLayer, LMarker, LPopup } from "@vue-leaflet/vue-leaflet"
import L from 'leaflet'
import { apiService } from "@/api.js"
import ReviewsWrapper from '@/components/section/ReviewsWrapper.vue'
import router from "@/router/index.js"
import FavoriteButton from '@/components/buttons/FavoriteButton.vue'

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
const isBriefDescriptionExpanded = ref(false)
const zoom = ref(13)
const map = ref(null)

// Imágenes desde la API
const currentImageIndex = ref(0)

// Estado para modal de imagen ampliada
const showImageModal = ref(false)
const selectedImage = ref(null)

// Estados de favoritos
const isFavorite = ref(false)
const favoritesCount = ref(0)

// Función para volver al listado
const goBack = () => {
  router.go(-1)
}

// Función para abrir imagen en grande
const openImageModal = (image) => {
  selectedImage.value = image
  showImageModal.value = true
}

// Función para cerrar modal de imagen
const closeImageModal = () => {
  showImageModal.value = false
  selectedImage.value = null
}

const nextImage = (length) => {
  currentImageIndex.value = (currentImageIndex.value + 1) % length
}

const previousImage = (length) => {
  currentImageIndex.value = currentImageIndex.value === 0
    ? length - 1
    : currentImageIndex.value - 1
}

const getStatusColor = (status) => {
  const colors = {
    "Bueno": "bg-green-500/20 text-green-100 border border-green-400/30",
    "Regular": "bg-yellow-500/20 text-yellow-100 border border-yellow-400/30",
    "Malo": "bg-red-500/20 text-red-100 border border-red-400/30",
  }
  return colors[status] || "bg-white/10 text-white border border-white/20"
}

const getStatusColorSidebar = (status) => {
  const colors = {
    "Bueno": "bg-green-100 text-green-800 dark:bg-green-900/50 dark:text-green-300",
    "Regular": "bg-yellow-100 text-yellow-800 dark:bg-yellow-900/50 dark:text-yellow-300",
    "Malo": "bg-red-100 text-red-800 dark:bg-red-900/50 dark:text-red-300",
  }
  return colors[status] || "bg-slate-100 text-slate-800 dark:bg-slate-700 dark:text-slate-300"
}

const handleTagClick = (tag) => {
  router.push({
    path: '/sites',
    query: {
      tags: tag.id
    }
  })
}

onMounted(async () => {
  try {
    loading.value = true

    const res = await apiService.get(`api/sites/${route.params.siteId}`)
    const data = res.data

    if (data.error) {
      throw new Error(data.error)
    }

    site.value = data

    // Establecer estados de favoritos
    isFavorite.value = data.is_favorite || false
    favoritesCount.value = data.favorites_count || 0

    await nextTick()
    if (map.value && map.value.leafletObject) {
      setTimeout(() => {
        map.value.leafletObject.invalidateSize()
      }, 100)
    }
  } catch (err) {
    console.error("Error al obtener el sitio:", err)
    error.value = err.message || "No se pudo cargar el sitio histórico"
  } finally {
    loading.value = false
  }
})
</script>

<style scoped>
.line-clamp-4 {
  display: -webkit-box;
  -webkit-line-clamp: 4;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.line-clamp-6 {
  display: -webkit-box;
  -webkit-line-clamp: 6;
  -webkit-box-orient: vertical;
  overflow: hidden;
}
</style>