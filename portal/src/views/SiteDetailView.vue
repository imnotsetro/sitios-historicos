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
    <div class="container mx-auto px-4 py-10">
      <div class="max-w-4xl mx-auto bg-white dark:bg-gray-900 rounded-2xl shadow-xl overflow-hidden border border-slate-200 dark:border-slate-700">
        <div class="bg-gradient-to-r from-amber-500 to-orange-500 dark:from-amber-600 dark:to-orange-600 p-6 md:p-8">
          <div class="flex items-center justify-between flex-wrap gap-4">
            <div class="flex items-center gap-4">
              <div class="p-3 rounded-xl backdrop-blur-sm">
                <font-awesome-icon :icon="['fas', 'star']" class="w-7 h-7 text-gray-900 dark:text-gray-300" />
              </div>
              <div>
                <h2 class="text-3xl md:text-4xl font-bold text-gray-900 dark:text-white mb-1">
                  Reseñas
                </h2>
                <p class="text-gray-900 dark:text-gray-400 text-sm md:text-base">
                  Lo que dicen los visitantes
                </p>
              </div>
            </div>
            <div class="flex items-center gap-4">
              <!-- Calificación promedio -->
              <div v-if="averageRating !== null" class="text-center rounded-xl px-4 py-3 backdrop-blur-sm">
                <div class="flex items-center gap-2 mb-1">
                  <font-awesome-icon :icon="['fas', 'star']" class="w-5 h-5 text-yellow-300" />
                  <span class="text-3xl font-bold text-gray-600 dark:text-white">{{ averageRating.toFixed(1) }}</span>
                </div>
                <div class="text-gray-600 dark:text-gray-300 text-xs">de 5.0</div>
              </div>

              <!-- Total de reseñas -->
              <div v-if="reviewsData" class="text-center">
                <div class="text-3xl font-bold text-gray-600 dark:text-white">{{ reviewsData.total }}</div>
                <div class="text-gray-600 dark:text-white text-sm">reseñas</div>
              </div>
            </div>
          </div>

          <!-- Botón Escribir Reseña -->
          <div class="mt-6">
            <button
              @click="showReviewModal = true"
              :disabled="!isLoggedIn || !canUserReview"
              class="w-full md:w-auto px-6 py-3 bg-amber-100 hover:bg-amber-200 text-amber-600 dark:bg-blue-950 dark:hover:bg-blue-800 dark:text-blue-100 font-semibold
                     rounded-xl transition-all duration-300 hover:shadow-lg hover:scale-105 active:scale-95
                     disabled:opacity-50 disabled:cursor-not-allowed disabled:hover:scale-100
                     flex items-center justify-center gap-2"
              :title="getReviewButtonTitle()"
            >
              <font-awesome-icon :icon="['fas', 'pen-to-square']" class="w-5 h-5" />
              <span v-if="!isLoggedIn">Inicia sesión para escribir una reseña</span>
              <span v-else-if="!canUserReview">Ya tienes una reseña para este sitio</span>
              <span v-else>Escribir una reseña</span>
            </button>
          </div>
        </div>

        <div class="p-6 md:p-8">
          <!-- Loading state para reseñas -->
          <div v-if="reviewsLoading" class="space-y-4">
            <div v-for="i in 3" :key="i" class="animate-pulse">
              <div class="border border-slate-200 dark:border-slate-700 rounded-xl p-5">
                <div class="flex items-center gap-3 mb-3">
                  <div class="w-12 h-12 bg-slate-200 dark:bg-slate-700 rounded-full"></div>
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

          <!-- Error state para reseñas -->
          <div v-else-if="reviewsError" class="text-center py-12">
            <font-awesome-icon :icon="['fas', 'exclamation-triangle']" class="w-12 h-12 text-orange-500 dark:text-orange-400 mb-4" />
            <p class="text-slate-600 dark:text-slate-400">{{ reviewsError }}</p>
          </div>

          <!-- Sin reseñas -->
          <div v-else-if="!reviews || reviews.length === 0" class="text-center py-12">
            <font-awesome-icon :icon="['fas', 'comment-slash']" class="w-16 h-16 text-slate-300 dark:text-slate-600 mb-4" />
            <h3 class="text-xl font-semibold text-slate-700 dark:text-slate-300 mb-2">Aún no hay reseñas</h3>
            <p class="text-slate-500 dark:text-slate-400">Sé el primero en compartir tu experiencia</p>
          </div>

          <!-- Lista de reseñas -->
          <div v-else class="space-y-4">
            <div
              v-for="review in reviews"
              :key="review.id"
              :class="[
                'border rounded-xl p-5 transition-shadow duration-300',
                review.is_own && review.status !== 'aceptada'
                  ? 'border-amber-300 dark:border-amber-700 bg-amber-50/50 dark:bg-amber-900/10'
                  : 'border-slate-200 dark:border-slate-700 hover:shadow-md bg-gradient-to-br from-white to-slate-50 dark:from-slate-800 dark:to-slate-750'
              ]"
            >
              <!-- Badge de estado (solo para reseñas propias no aceptadas) -->
              <div v-if="review.is_own && review.status !== 'aceptada'" class="mb-3">
                <span
                  :class="[
                    'inline-flex items-center gap-2 px-3 py-1.5 rounded-full text-sm font-semibold',
                    review.status === 'pendiente'
                      ? 'bg-yellow-100 dark:bg-yellow-900/30 text-yellow-800 dark:text-yellow-300 border border-yellow-300 dark:border-yellow-700'
                      : 'bg-red-100 dark:bg-red-900/30 text-red-800 dark:text-red-300 border border-red-300 dark:border-red-700'
                  ]"
                >
                  <font-awesome-icon
                    :icon="['fas', review.status === 'pendiente' ? 'clock' : 'times-circle']"
                    class="w-4 h-4"
                  />
                  {{ review.status === 'pendiente' ? 'Pendiente de aprobación' : 'Rechazada' }}
                </span>
              </div>

              <!-- Header de la reseña -->
              <div class="flex items-start justify-between mb-4">
                <div class="flex items-center gap-3">
                  <div class="w-12 h-12 bg-gradient-to-br from-indigo-500 to-purple-500 rounded-full
                             flex items-center justify-center text-gray-800 dark:text-white font-bold text-lg">
                    {{ getInitials(review.user_name) }}
                  </div>
                  <div>
                    <h4 class="font-semibold text-slate-800 dark:text-slate-200">
                      {{ review.user_name }}
                      <span v-if="review.is_own" class="ml-2 text-xs text-indigo-600 dark:text-indigo-400">(Tú)</span>
                    </h4>
                    <p class="text-sm text-slate-500 dark:text-slate-400">{{ formatDate(review.created_at) }}</p>
                  </div>
                </div>

                <!-- Calificación con estrellas -->
                <div class="flex items-center gap-1">
                  <font-awesome-icon
                    v-for="star in 5"
                    :key="star"
                    :icon="['fas', 'star']"
                    :class="star <= review.rating ? 'text-amber-400' : 'text-slate-300 dark:text-slate-600'"
                    class="w-4 h-4"
                  />
                </div>
              </div>

              <!-- Comentario -->
              <p class="text-slate-700 dark:text-slate-300 leading-relaxed mb-3">
                {{ review.comment }}
              </p>

              <!-- Motivo de rechazo (solo si está rechazada) -->
              <div v-if="review.is_own && review.status === 'rechazada' && review.rejection_reason"
                   class="mt-3 p-3 bg-red-50 dark:bg-red-900/20 border-l-4 border-red-500 dark:border-red-400 rounded">
                <p class="text-sm font-semibold text-red-800 dark:text-red-300 mb-1">
                  <font-awesome-icon :icon="['fas', 'info-circle']" class="w-4 h-4 mr-1" />
                  Motivo del rechazo:
                </p>
                <p class="text-sm text-red-700 dark:text-red-400">{{ review.rejection_reason }}</p>
              </div>
            </div>
          </div>

          <!-- Paginación -->
          <div v-if="reviewsData && reviewsData.total_pages > 1" class="mt-8 flex justify-center gap-2">
            <button
              @click="loadReviews(currentPage - 1)"
              :disabled="currentPage === 1"
              class="px-4 py-2 rounded-lg border border-slate-300 dark:border-slate-600 hover:bg-slate-50 dark:hover:bg-slate-700
                     dark:text-slate-200 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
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
                    : 'border-slate-300 dark:border-slate-600 hover:bg-slate-50 dark:hover:bg-slate-700 dark:text-slate-200'
                ]"
              >
                {{ page }}
              </button>
            </div>

            <button
              @click="loadReviews(currentPage + 1)"
              :disabled="currentPage === reviewsData.total_pages"
              class="px-4 py-2 rounded-lg border border-slate-300 dark:border-slate-600 hover:bg-slate-50 dark:hover:bg-slate-700
                     dark:text-slate-200 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
            >
              <font-awesome-icon :icon="['fas', 'chevron-right']" class="w-4 h-4" />
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- Modal de Nueva Reseña -->
    <transition name="modal">
      <div v-if="showReviewModal" class="fixed inset-0 z-[99999] flex items-center justify-center p-4 bg-black/50 backdrop-blur-sm"
           @click.self="showReviewModal = false">
        <div class="bg-white dark:bg-gray-800 rounded-2xl shadow-2xl max-w-3xl w-full max-h-[90vh] overflow-y-auto">
          <!-- Header del Modal -->
          <div class="bg-gradient-to-r from-amber-500 to-orange-500 dark:from-amber-600 dark:to-orange-600 p-6 flex items-center justify-between">
            <div class="flex items-center gap-3">
              <div class="p-2 bg-white/20 rounded-lg backdrop-blur-sm">
                <font-awesome-icon :icon="['fas', 'pen-to-square']" class="w-6 h-6 text-gray-900 dark:text-white" />
              </div>
              <h3 class="text-2xl font-bold text-gray-900 dark:text-white">Escribir una reseña</h3>
            </div>
            <button
              @click="showReviewModal = false"
              class="p-2 hover:bg-white/20 rounded-lg transition-colors"
            >
              <font-awesome-icon :icon="['fas', 'times']" class="w-6 h-6 text-white" />
            </button>
          </div>

          <!-- Contenido del Modal -->
          <div class="p-6 space-y-6">
            <!-- Calificación -->
            <div>
              <label class="block text-sm font-semibold text-slate-700 dark:text-slate-300 mb-3">
                Calificación
              </label>
              <div class="flex items-center gap-2">
                <button
                  v-for="star in 5"
                  :key="star"
                  @click="newReview.rating = star"
                  type="button"
                  class="transition-all duration-200 hover:scale-110"
                >
                  <font-awesome-icon
                    :icon="['fas', 'star']"
                    :class="star <= newReview.rating ? 'text-amber-400' : 'text-slate-300 dark:text-slate-600'"
                    class="w-8 h-8"
                  />
                </button>
                <span v-if="newReview.rating" class="ml-2 text-slate-600 dark:text-slate-400 font-medium">
                  {{ newReview.rating }} de 5
                </span>
              </div>
            </div>

            <!-- Comentario -->
            <div>
              <label class="block text-sm font-semibold text-slate-700 dark:text-slate-300 mb-2">
                Tu comentario
              </label>
              <textarea
                v-model="newReview.comment"
                rows="6"
                placeholder="Comparte tu experiencia visitando este sitio histórico..."
                class="w-full px-4 py-3 border-2 border-slate-300 dark:border-slate-600 rounded-xl
                       focus:border-amber-500 dark:focus:border-amber-400 focus:ring-2 focus:ring-amber-200 dark:focus:ring-amber-900/50
                       bg-white dark:bg-gray-700 text-slate-800 dark:text-slate-200
                       placeholder-slate-400 dark:placeholder-gray-400
                       transition-colors duration-200 resize-none"
              ></textarea>
              <p class="mt-2 text-sm text-slate-500 dark:text-slate-400">
                Mínimo 20 caracteres, máximo 1000
                <span :class="[
                  'font-medium',
                  newReview.comment.length < 20 ? 'text-red-500' :
                  newReview.comment.length > 1000 ? 'text-red-500' : 'text-green-500'
                ]">
                  ({{ newReview.comment.length }})
                </span>
              </p>
            </div>

            <!-- Botones -->
            <div class="flex gap-3 pt-4">
              <button
                @click="showReviewModal = false"
                type="button"
                class="flex-1 px-6 py-3 border-2 border-slate-300 dark:border-slate-600 text-slate-700 dark:text-slate-300
                       hover:bg-slate-50 dark:hover:bg-slate-700 rounded-xl font-semibold
                       transition-all duration-300 hover:shadow-md"
              >
                Cancelar
              </button>
              <button
                @click="submitReview"
                type="button"
                :disabled="!isReviewValid"
                class="flex-1 px-6 py-3 bg-gradient-to-bl from-amber-500 to-orange-500 hover:from-amber-600 hover:to-orange-600
                       text-gray-900 dark:text-white font-semibold rounded-xl transition-all duration-300 hover:shadow-lg
                       disabled:opacity-50 disabled:cursor-not-allowed disabled:hover:shadow-none
                       hover:scale-105 active:scale-95 disabled:hover:scale-100"
              >
                Enviar reseña
              </button>
            </div>
          </div>
        </div>
      </div>
    </transition>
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
import { ref, onMounted, nextTick, computed } from 'vue'
import { useRoute } from 'vue-router'
import "leaflet/dist/leaflet.css"
import { LMap, LTileLayer, LMarker, LPopup } from "@vue-leaflet/vue-leaflet"
import L from 'leaflet'
import { storeToRefs } from 'pinia'
import { useAuthStore } from '@/stores'

// Auth Store
const authStore = useAuthStore()
const { user, isLoggedIn } = storeToRefs(authStore)

// Estado para controlar si el usuario puede hacer review
const canUserReview = ref(true)
const userReviewStatus = ref(null)
const userReviewId = ref(null)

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

// Estados para reseñas
const reviews = ref([])
const reviewsData = ref(null)
const reviewsLoading = ref(false)
const reviewsError = ref(null)
const currentPage = ref(1)
const averageRating = ref(null)

// Estados para el modal de nueva reseña
const showReviewModal = ref(false)
const newReview = ref({
  rating: 0,
  comment: ''
})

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
    "Excelente": "bg-green-100 text-green-800 border-green-300 dark:bg-green-900/30 dark:text-green-300 dark:border-green-700",
    "Bueno": "bg-blue-100 text-blue-800 border-blue-300 dark:bg-blue-900/30 dark:text-blue-300 dark:border-blue-700",
    "Regular": "bg-yellow-100 text-yellow-800 border-yellow-300 dark:bg-yellow-900/30 dark:text-yellow-300 dark:border-yellow-700",
    "Malo": "bg-orange-100 text-orange-800 border-orange-300 dark:bg-orange-900/30 dark:text-orange-300 dark:border-orange-700",
    "Crítico": "bg-red-100 text-red-800 border-red-300 dark:bg-red-900/30 dark:text-red-300 dark:border-red-700"
  }
  return colors[status] || "bg-slate-100 text-slate-800 border-slate-300 dark:bg-slate-700 dark:text-slate-300 dark:border-slate-600"
}

const handleTagClick = (tag) => {
  console.log('Tag clicked:', tag)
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

// Computed para validar la reseña
const isReviewValid = computed(() => {
  return newReview.value.rating > 0 &&
         newReview.value.comment.length >= 20 &&
         newReview.value.comment.length <= 1000
})

// Computed para páginas a mostrar en paginación
const displayPages = computed(() => {
  if (!reviewsData.value) return []
  const total = reviewsData.value.total_pages
  const current = currentPage.value
  const pages = []

  let start = Math.max(1, current - 2)
  let end = Math.min(total, start + 4)

  if (end - start < 4) {
    start = Math.max(1, end - 4)
  }

  for (let i = start; i <= end; i++) {
    pages.push(i)
  }

  return pages
})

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

// Función para verificar si el usuario puede hacer una review
const checkUserCanReview = async () => {
  if (!isLoggedIn.value || !user.value?.id) {
    canUserReview.value = false
    return
  }

  try {
    const params = new URLSearchParams()
    params.append('site_id', route.params.siteId)
    params.append('user_id', user.value.id)

    const res = await fetch(`http://localhost:5000/api/site/reviews/can-review?${params}`)

    if (!res.ok) {
      throw new Error(`Error ${res.status}: ${res.statusText}`)
    }

    const data = await res.json()
    canUserReview.value = data.can_review
    userReviewStatus.value = data.existing_status || null
    userReviewId.value = data.review_id || null

  } catch (err) {
    console.error('Error al verificar si puede hacer review:', err)
    canUserReview.value = true // En caso de error, permitir intento
  }
}

// Función para alternar favorito
const toggleFavorite = () => {
  isFavorite.value = !isFavorite.value
  console.log('Favorito toggled:', isFavorite.value)
  // IMPLEMETAR LOGICA DE FAVORITOS ACA
}

// Función para enviar reseña
const submitReview = async () => {
  if (!isReviewValid.value) return

  // Validar que el usuario esté autenticado
  if (!isLoggedIn.value || !user.value?.id) {
    console.error('Usuario no autenticado')
    alert('Debes iniciar sesión para escribir una reseña')
    return
  }

  const reviewData = {
    rating: newReview.value.rating,
    comment: newReview.value.comment,
    userID: user.value.id,
    siteID: route.params.siteId
  }

  console.log('Enviando reseña:', reviewData)

  try {
    const options = {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify(reviewData)
    }

    const res = await fetch('http://localhost:5000/api/site/reviews/create', options)

    // Manejo específico para conflicto (ya existe reseña)
    if (res.status === 409) {
      const data = await res.json()
      alert(`Ya tienes una reseña para este sitio. Solo puedes tener una reseña por sitio histórico.`)
      showReviewModal.value = false
      return
    }

    if (!res.ok) {
      const data = await res.json()
      throw new Error(data.error || `Error ${res.status}: ${res.statusText}`)
    }

    const data = await res.json()

    if (data.error) {
      throw new Error(data.error)
    }

    // Recargar las reseñas y verificar estado
    await Promise.all([
      loadReviews(1),
      loadAverageRating(),
      checkUserCanReview()
    ])

    alert('¡Reseña enviada exitosamente! Será revisada por un administrador antes de publicarse.')
  }
  catch (err) {
    console.error('Error al enviar reseña:', err)
    alert(err.message || 'Error al enviar la reseña. Por favor, intenta nuevamente.')
  }

  // Resetear y cerrar modal
  showReviewModal.value = false
  newReview.value = {
    rating: 0,
    comment: ''
  }
}

// Función para cargar calificación promedio
const loadAverageRating = async () => {
  if (!route.params.siteId) return

  try {
    const params = new URLSearchParams()
    params.append('site_id', route.params.siteId)

    const res = await fetch(`http://localhost:5000/api/site/get?${params}`)

    if (!res.ok) {
      throw new Error(`Error ${res.status}: ${res.statusText}`)
    }

    const data = await res.json()

    if (data.error) {
      throw new Error(data.error)
    }

    averageRating.value = data.reviews_average || null

  } catch (err) {
    console.error('Error al cargar calificación promedio:', err)
  }
}

// Función para cargar reseñas
const loadReviews = async (page = 1) => {
  if (!route.params.siteId) return

  try {
    reviewsLoading.value = true
    reviewsError.value = null

    const params = new URLSearchParams()
    params.append('site_id', route.params.siteId)
    params.append('page', page)

    // Enviar user_id si está logueado
    if (isLoggedIn.value && user.value?.id) {
      params.append('user_id', user.value.id)
    }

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

// Función para cargar imagen de portada
const loadCoverImage = async () => {
  if (!route.params.siteId) return

  try {
    const params = new URLSearchParams()
    params.append('site_id', route.params.siteId)

    const res = await fetch(`http://localhost:5000/api/site/image/cover?${params}`)

    if (!res.ok) {
      if (res.status === 404) {
        console.log('No se encontró imagen de portada')
        return
      }
      throw new Error(`Error ${res.status}: ${res.statusText}`)
    }

    const data = await res.json()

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

    const res = await fetch(`http://localhost:5000/api/site/images/get?${params}`)

    if (!res.ok) {
      throw new Error(`Error ${res.status}: ${res.statusText}`)
    }

    const data = await res.json()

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

    // Cargar calificación promedio, reseñas y verificar si puede hacer review
    await Promise.all([
      loadAverageRating(),
      loadReviews(1),
      checkUserCanReview()
    ])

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
</style>
