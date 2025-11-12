<template>
  <div class="min-h-screen bg-slate-50 dark:bg-slate-900 transition-colors duration-300">
    <div class="container mx-auto px-4 py-10">
      <!-- Loading state -->
      <div v-if="loading" class="max-w-4xl mx-auto">
        <div class="bg-white dark:bg-slate-800 rounded-2xl shadow-xl overflow-hidden border border-slate-200 dark:border-slate-700 animate-pulse">
          <div class="bg-slate-200 dark:bg-slate-700 h-64"></div>
          <div class="p-8 space-y-4">
            <div class="h-6 bg-slate-200 dark:bg-slate-700 rounded w-3/4"></div>
            <div class="h-4 bg-slate-200 dark:bg-slate-700 rounded w-1/2"></div>
          </div>
        </div>
      </div>

      <!-- Error state -->
      <div v-else-if="error" class="max-w-4xl mx-auto">
        <div class="bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-2xl p-8 text-center">
          <font-awesome-icon :icon="['fas', 'exclamation-circle']" class="w-16 h-16 text-red-500 dark:text-red-400 mb-4" />
          <h2 class="text-2xl font-bold text-red-800 dark:text-red-300 mb-2">Error al cargar el sitio</h2>
          <p class="text-red-600 dark:text-red-400">{{ error }}</p>
        </div>
      </div>

      <!-- Content -->
      <div v-else-if="site" class="max-w-4xl mx-auto">
        <!-- Card principal -->
        <div class="dark:bg-slate-800 rounded-2xl shadow-xl overflow-hidden border border-slate-200 dark:border-slate-700">
          <!-- Encabezado -->
          <div class="bg-gradient-to-r from-indigo-600 to-purple-600 dark:from-indigo-700 dark:to-purple-700 p-6 md:p-8">
            <div class="flex justify-between items-start mb-4">
              <h1 class="text-3xl md:text-4xl lg:text-5xl font-bold text-gray-900 dark:text-white flex-1">
                {{ site.name }}
              </h1>

              <!-- Botón de Favoritos -->
              <button
                @click="toggleFavorite"
                :class="[
                  'ml-4 p-3 rounded-full transition-all duration-300 hover:scale-110',
                  isFavorite
                    ? 'bg-red-500 hover:bg-red-600'
                    : 'bg-gray-700 hover:bg-gray-600 backdrop-blur-sm'
                ]"
                :title="isFavorite ? 'Quitar de favoritos' : 'Añadir a favoritos'"
              >
                <font-awesome-icon
                  :icon="['fas', isFavorite ? 'heart' : 'heart']"
                  :class="['w-6 h-6', isFavorite ? 'text-white' : 'text-white']"
                />
              </button>
            </div>

            <!-- Ubicación -->
            <div class="flex items-center text-gray-700 dark:text-gray-200 mb-4">
              <font-awesome-icon :icon="['fas', 'location-dot']" class="w-5 h-5 mr-2 flex-shrink-0" />
              <span class="text-lg md:text-xl">
                {{ site.city }}, {{ site.province }}
              </span>
            </div>

            <!-- Estado de conservación -->
            <div class="inline-flex items-center">
              <span
                :class="getStatusColor(site.conservation_status)"
                class="px-4 py-2 rounded-full text-sm font-semibold border-2 backdrop-blur-sm bg-white/10 dark:bg-gray-900"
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
                <div class="p-2 bg-emerald-100 dark:bg-emerald-900/30 rounded-lg mr-3">
                  <font-awesome-icon :icon="['fas', 'images']" class="w-5 h-5 text-emerald-600 dark:text-emerald-400" />
                </div>
                <h2 class="text-xl md:text-2xl font-semibold text-slate-800 dark:text-slate-200">
                  Galería de Imágenes
                </h2>
              </div>

              <!-- Loading state para imágenes -->
              <div v-if="imagesLoading" class="space-y-4">
                <div class="animate-pulse">
                  <div class="bg-slate-200 dark:bg-slate-700 h-64 md:h-96 rounded-xl"></div>
                </div>
              </div>

              <!-- Error state para imágenes -->
              <div v-else-if="imagesError" class="text-center py-12 bg-red-50 dark:bg-red-900/20 rounded-xl">
                <font-awesome-icon :icon="['fas', 'exclamation-triangle']" class="w-12 h-12 text-red-500 dark:text-red-400 mb-4" />
                <p class="text-red-600 dark:text-red-400">{{ imagesError }}</p>
              </div>

              <!-- Imágenes cargadas -->
              <div v-else>
                <!-- Imagen de Portada -->
                <div v-if="coverImage" class="mb-6 rounded-xl overflow-hidden shadow-lg border-2 border-slate-200 dark:border-slate-700 cursor-pointer group"
                   @click="openImageModal(coverImage)">
                  <img
                    :src="coverImage.url"
                    :alt="coverImage.alt"
                    class="w-full h-64 md:h-96 object-cover group-hover:scale-105 transition-transform duration-500"
                  />
                  <div class="bg-slate-50 dark:bg-slate-700 px-4 py-3 border-t border-slate-200 dark:border-slate-600">
                    <p class="text-sm text-slate-600 dark:text-slate-300 italic">{{ coverImage.caption }}</p>
                  </div>
              </div>

                <!-- Carrusel de Imágenes -->
                <div v-if="carouselImages.length > 0" class="relative">
                  <div class="overflow-hidden rounded-xl">
                    <div class="flex transition-transform duration-500 ease-in-out"
                         :style="{ transform: `translateX(-${currentImageIndex * 100}%)` }">
                      <div
                        v-for="(image, index) in carouselImages"
                        :key="index"
                        class="min-w-full"
                      >
                        <div class="relative group cursor-pointer" @click="openImageModal(image)">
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
                    class="absolute left-2 top-1/2 -translate-y-1/2 bg-white/90 dark:bg-slate-800/90 hover:bg-white dark:hover:bg-slate-700
                           rounded-full p-3 shadow-lg transition-all duration-300 hover:scale-110
                           focus:outline-none focus:ring-2 focus:ring-emerald-500"
                    aria-label="Imagen anterior"
                  >
                    <font-awesome-icon :icon="['fas', 'chevron-left']" class="w-5 h-5 text-slate-700 dark:text-slate-200" />
                  </button>

                  <button
                    @click="nextImage"
                    class="absolute right-2 top-1/2 -translate-y-1/2 bg-white/90 dark:bg-slate-800/90 hover:bg-white dark:hover:bg-slate-700
                           rounded-full p-3 shadow-lg transition-all duration-300 hover:scale-110
                           focus:outline-none focus:ring-2 focus:ring-emerald-500"
                    aria-label="Imagen siguiente"
                  >
                    <font-awesome-icon :icon="['fas', 'chevron-right']" class="w-5 h-5 text-slate-700 dark:text-slate-200" />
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
                          ? 'bg-emerald-600 dark:bg-emerald-500 w-8'
                          : 'bg-slate-300 dark:bg-slate-600 hover:bg-slate-400 dark:hover:bg-slate-500'
                      ]"
                      :aria-label="`Ir a imagen ${index + 1}`"
                    ></button>
                  </div>
                </div>

                <!-- Mensaje si no hay imágenes -->
                <div v-if="!coverImage && carouselImages.length === 0" class="text-center py-12 bg-slate-50 dark:bg-slate-800 rounded-xl">
                  <font-awesome-icon :icon="['fas', 'image']" class="w-16 h-16 text-slate-300 dark:text-slate-600 mb-4" />
                  <p class="text-slate-500 dark:text-slate-400">No hay imágenes disponibles para este sitio</p>
                </div>
              </div>
            </div>

            <!-- Descripción breve -->
            <div class="mb-6">
              <button
                @click="isbriefDescriptionExpanded = !isbriefDescriptionExpanded"
                class="w-full flex items-center justify-between p-4 bg-blue-50
                       hover:from-blue-100 hover:to-cyan-100 dark:bg-gray-900
                       dark:hover:bg-blue-900/30 rounded-xl transition-all duration-300
                       border-2 border-blue-200 dark:border-blue-800 hover:border-blue-300 dark:hover:border-blue-700 hover:shadow-md group"
              >
                <h2 class="text-xl md:text-2xl font-semibold text-blue-800 dark:text-blue-300 flex items-center gap-3">
                  <div class="p-2 bg-blue-100 dark:bg-blue-900 rounded-lg group-hover:bg-blue-200 dark:group-hover:bg-blue-950 transition-colors">
                    <font-awesome-icon :icon="['fas', 'file-lines']" class="w-5 h-5 text-blue-600 dark:text-blue-400" />
                  </div>
                  Descripción Breve
                </h2>
                <font-awesome-icon
                  :icon="['fas', isbriefDescriptionExpanded ? 'chevron-up' : 'chevron-down']"
                  class="w-6 h-6 text-blue-600 dark:text-blue-400 flex-shrink-0 transition-transform duration-300"
                  :class="{ 'rotate-180': isbriefDescriptionExpanded }"
                />
              </button>

              <transition name="fade-slide">
                <div
                  v-if="isbriefDescriptionExpanded"
                  class="mt-4 p-6 bg-gradient-to-r from-blue-50/50 to-cyan-50/50 dark:from-blue-900/10 dark:to-cyan-900/10
                         border-l-4 border-blue-500 dark:border-blue-400 rounded-r-xl shadow-sm"
                >
                  <p class="text-slate-700 dark:text-slate-300 leading-relaxed text-base md:text-lg">
                    {{ site.brief_description }}
                  </p>
                </div>
              </transition>
            </div>

            <!-- Descripción completa -->
            <div class="mb-8">
              <button
                @click="isDescriptionExpanded = !isDescriptionExpanded"
                class="w-full flex items-center justify-between p-4 bg-purple-50
                       dark:bg-gray-900 hover:bg-purple-100
                       dark:hover:bg-purple-950 rounded-xl transition-all duration-300
                       border-2 border-purple-200 dark:border-purple-800 hover:border-purple-300 dark:hover:border-purple-700 hover:shadow-md group"
              >
                <h2 class="text-xl md:text-2xl font-semibold text-purple-800 dark:text-purple-300 flex items-center gap-3">
                  <div class="p-2 bg-purple-100 dark:bg-purple-900 rounded-lg group-hover:bg-purple-200 dark:group-hover:bg-purple-900/60 transition-colors">
                    <font-awesome-icon :icon="['fas', 'book-open']" class="w-5 h-5 text-purple-600 dark:text-purple-400" />
                  </div>
                  Descripción Completa
                </h2>
                <font-awesome-icon
                  :icon="['fas', isDescriptionExpanded ? 'chevron-up' : 'chevron-down']"
                  class="w-6 h-6 text-purple-600 dark:text-purple-400 flex-shrink-0 transition-transform duration-300"
                  :class="{ 'rotate-180': isDescriptionExpanded }"
                />
              </button>

              <transition name="fade-slide">
                <div
                  v-if="isDescriptionExpanded"
                  class="mt-4 p-6 bg-gradient-to-r from-purple-50/50 to-pink-50/50 dark:from-purple-900/10 dark:to-pink-900/10
                         border-l-4 border-purple-500 dark:border-purple-400 rounded-r-xl shadow-sm"
                >
                  <p class="text-slate-700 dark:text-slate-300 leading-relaxed text-base md:text-lg">
                    {{ site.full_description }}
                  </p>
                </div>
              </transition>
            </div>

            <!-- Mapa -->
            <div v-if="site.latitude && site.longitude" class="mb-8">
              <div class="flex items-center mb-4">
                <div class="p-2 bg-green-100 dark:bg-green-900 rounded-lg mr-3">
                  <font-awesome-icon :icon="['fas', 'map-location-dot']" class="w-5 h-5 text-green-600 dark:text-green-400" />
                </div>
                <h2 class="text-xl md:text-2xl font-semibold text-slate-800 dark:text-slate-200">
                  Ubicación en el Mapa
                </h2>
              </div>
              <div class="rounded-xl overflow-hidden shadow-lg border-2 border-slate-200 dark:border-slate-700">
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
                <div class="p-2 bg-indigo-100 dark:bg-indigo-900 rounded-lg mr-3">
                  <font-awesome-icon :icon="['fas', 'tags']" class="w-5 h-5 text-indigo-600 dark:text-indigo-400" />
                </div>
                <h2 class="text-xl md:text-2xl font-semibold text-slate-800 dark:text-slate-200">
                  Etiquetas
                </h2>
              </div>

              <div class="flex flex-wrap gap-2 md:gap-3">
                <a
                  v-for="(tag, index) in site.tags"
                  :key="index"
                  href="#"
                  @click.prevent="handleTagClick(tag)"
                  class="px-4 py-2 bg-indigo-50 dark:bg-indigo-900 hover:bg-indigo-100 dark:hover:bg-indigo-900/50
                         text-indigo-700 dark:text-indigo-300 rounded-full text-sm md:text-base font-medium
                         transition-all duration-300 hover:shadow-lg hover:shadow-indigo-200/50 dark:hover:shadow-indigo-900/50
                         border border-indigo-100 dark:border-indigo-800 hover:border-indigo-300 dark:hover:border-indigo-600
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
          <p class="text-sm text-slate-600 dark:text-slate-400 bg-white/60 dark:bg-slate-800/60 backdrop-blur-sm inline-block px-6 py-3 rounded-full border border-slate-200 dark:border-slate-700">
            <font-awesome-icon :icon="['fas', 'hand-pointer']" class="w-4 h-4 mr-2 text-indigo-500 dark:text-indigo-400" />
            Haz clic en las etiquetas para explorar sitios relacionados
          </p>
        </div>
      </div>
    </div>

    <!-- Sección de Reseñas -->
    <ReviewsSection v-if="site" :site-id="route.params.siteId" />

    <!-- Modal de Imagen Ampliada -->
    <transition name="modal">
      <div v-if="showImageModal && selectedImage"
           class="fixed inset-0 z-[99999] flex items-center justify-center p-4 bg-black/90 backdrop-blur-sm"
           @click.self="closeImageModal">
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
    </transition>
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick } from 'vue'
import { useRoute } from 'vue-router'
import "leaflet/dist/leaflet.css"
import { LMap, LTileLayer, LMarker, LPopup } from "@vue-leaflet/vue-leaflet"
import L from 'leaflet'
import { apiService } from "@/api.js"
import ReviewsSection from '@/components/section/ReviewsSection.vue'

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

// Imágenes desde la API
const coverImage = ref(null)
const carouselImages = ref([])
const currentImageIndex = ref(0)
const imagesLoading = ref(true)
const imagesError = ref(null)

// Estado de favoritos
const isFavorite = ref(false)

// Estado para modal de imagen ampliada
const showImageModal = ref(false)
const selectedImage = ref(null)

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
    "Bueno": "bg-green-100 text-green-800 border-green-300 dark:bg-green-900/30 dark:text-green-300 dark:border-green-700",
    "Regular": "bg-yellow-100 text-yellow-800 border-yellow-300 dark:bg-yellow-900/30 dark:text-yellow-300 dark:border-yellow-700",
    "Malo": "bg-red-100 text-red-800 border-red-300 dark:bg-red-900/30 dark:text-red-300 dark:border-red-700",
  }
  return colors[status] || "bg-slate-100 text-slate-800 border-slate-300 dark:bg-slate-700 dark:text-slate-300 dark:border-slate-600"
}

const handleTagClick = (tag) => {
  console.log('Tag clicked:', tag)
}

// Función para alternar favorito
const toggleFavorite = () => {
  isFavorite.value = !isFavorite.value
  console.log('Favorito toggled:', isFavorite.value)
  // IMPLEMENTAR LOGICA DE FAVORITOS ACA
}

// Función para cargar imagen de portada
const loadCoverImage = async () => {
  if (!route.params.siteId) return

  try {
    const params = new URLSearchParams()
    params.append('site_id', route.params.siteId)

    const res = await apiService.get(`api/sites/${route.params.siteId}/images/cover`)
    const data = res.data

    if (data.error) {
      throw new Error(data.error)
    }

    coverImage.value = {
      url: data.url,
      alt: data.alt || 'Imagen de portada del sitio histórico',
      caption: data.caption || 'Imagen principal del sitio'
    }
  } catch (err) {
    console.error('Error al cargar imagen de portada:', err)
    imagesError.value = err.message
  }
}

// Función para cargar imágenes del carrusel
const loadCarouselImages = async () => {
  if (!route.params.siteId) return

  try {
    imagesLoading.value = true
    const params = new URLSearchParams()
    params.append('site_id', route.params.siteId)

    const res = await apiService.get(`api/sites/${route.params.siteId}/images`)
    const data = res.data

    if (data.error) {
      throw new Error(data.error)
    }

    // Filtrar la imagen de portada del carrusel
    carouselImages.value = data
      .filter(img => !img.is_cover)
      .map(img => ({
        url: img.url,
        alt: img.alt || 'Imagen del sitio histórico',
        caption: img.caption || ''
      }))
  } catch (err) {
    console.error('Error al cargar imágenes del carrusel:', err)
    imagesError.value = err.message
  } finally {
    imagesLoading.value = false
  }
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

    // Cargar imágenes
    await Promise.all([
      loadCoverImage(),
      loadCarouselImages()
    ])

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
.modal-leave-to .bg-white {
  transform: scale(0.9);
}

/* Asegurar que el mapa se renderice correctamente */
:deep(.leaflet-container) {
  font-family: inherit;
}

/* Baja el z-index del mapa */
.leaflet-container {
  z-index: 0 !important;
}

</style>
