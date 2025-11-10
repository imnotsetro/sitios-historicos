<script setup>
import { ref, onMounted, computed, watch } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import SiteCard from '@/components/card/SiteCard.vue'

const router = useRouter()
const route = useRoute()

const sites = ref([])
const loading = ref(true)
const error = ref(null)
const currentPage = ref(1)
const totalPages = ref(1)
const perPage = ref(12)
const totalSites = ref(0)

// Filtros
const filters = ref({
  text: '',
  city: '',
  province_id: null,
  tags: [],
  favorites: false,
  order_by: 'created_at',
  order_direction: 'desc'
})

// Datos para selectores
const provinces = ref([])
const availableTags = ref([])
const showFilters = ref(false)

// Opciones de ordenamiento
const sortOptions = [
  { value: 'created_at', label: 'Fecha de registro', icon: 'M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z' },
  { value: 'name', label: 'Nombre', icon: 'M3 4h13M3 8h9m-9 4h9m5-4v12m0 0l-4-4m4 4l4-4' },
  { value: 'reviews_average', label: 'Mejor valorados', icon: 'M11.049 2.927c.3-.921 1.603-.921 1.902 0l1.519 4.674a1 1 0 00.95.69h4.915c.969 0 1.371 1.24.588 1.81l-3.976 2.888a1 1 0 00-.363 1.118l1.518 4.674c.3.922-.755 1.688-1.538 1.118l-3.976-2.888a1 1 0 00-1.176 0l-3.976 2.888c-.783.57-1.838-.197-1.538-1.118l1.518-4.674a1 1 0 00-.363-1.118l-3.976-2.888c-.784-.57-.38-1.81.588-1.81h4.914a1 1 0 00.951-.69l1.519-4.674z' }
]

// Función para navegar al detalle del sitio
const goToSiteDetail = (siteId) => {
  router.push({ name: 'detail', params: { siteId } })
}

// Inicializar filtros desde URL
const initFiltersFromURL = () => {
  const query = route.query

  filters.value.text = query.text || ''
  filters.value.city = query.city || ''
  filters.value.province_id = query.province_id ? parseInt(query.province_id) : null
  filters.value.tags = query.tags ? query.tags.split(',').map(id => parseInt(id)) : []
  filters.value.favorites = query.favorites === 'true'
  filters.value.order_by = query.order_by || 'created_at'
  filters.value.order_direction = query.order_direction || 'desc'

  currentPage.value = query.page ? parseInt(query.page) : 1
}

// Actualizar URL con filtros actuales
const updateURL = (resetPage = false) => {
  const query = {}

  if (resetPage) {
    currentPage.value = 1
  }

  // Solo agregar parámetros que tienen valor
  if (filters.value.text.trim()) query.text = filters.value.text.trim()
  if (filters.value.city.trim()) query.city = filters.value.city.trim()
  if (filters.value.province_id) query.province_id = filters.value.province_id.toString()
  if (filters.value.tags.length > 0) query.tags = filters.value.tags.join(',')
  if (filters.value.favorites) query.favorites = 'true'
  if (filters.value.order_by !== 'created_at') query.order_by = filters.value.order_by
  if (filters.value.order_direction !== 'desc') query.order_direction = filters.value.order_direction
  if (currentPage.value > 1) query.page = currentPage.value.toString()

  router.push({ query })
}

const fetchSites = async () => {
  loading.value = true
  error.value = null

  try {
    // Construir query params
    const params = new URLSearchParams({
      page: currentPage.value.toString(),
      per_page: perPage.value.toString(),
      order_by: filters.value.order_by,
      order_direction: filters.value.order_direction
    })

    // Agregar filtros si existen
    if (filters.value.text.trim()) {
      params.append('text', filters.value.text.trim())
    }
    if (filters.value.city.trim()) {
      params.append('city', filters.value.city.trim())
    }
    if (filters.value.province_id) {
      params.append('province_id', filters.value.province_id.toString())
    }
    if (filters.value.tags.length > 0) {
      params.append('tags', filters.value.tags.join(','))
    }
    if (filters.value.favorites) {
      params.append('favorites', 'true')
    }

    // CORRECCIÓN: Agregar el ? antes de los parámetros
    const response = await fetch(`http://localhost:5000/api/sites?${params}`)

    if (!response.ok) {
      throw new Error('Error al cargar los sitios históricos')
    }

    const data = await response.json()
    sites.value = data.sites
    currentPage.value = data.page
    totalPages.value = data.total_pages
    totalSites.value = data.total
    provinces.value = data.provinces || []
    availableTags.value = data.tags || []

    // Scroll suave al inicio
    window.scrollTo({ top: 0, behavior: 'smooth' })
  } catch (err) {
    error.value = err.message
    console.error('Error fetching sites:', err)
  } finally {
    loading.value = false
  }
}

const goToPage = (page) => {
  if (page >= 1 && page <= totalPages.value && page !== currentPage.value) {
    currentPage.value = page
    updateURL()
  }
}

const nextPage = () => {
  if (currentPage.value < totalPages.value) {
    goToPage(currentPage.value + 1)
  }
}

const prevPage = () => {
  if (currentPage.value > 1) {
    goToPage(currentPage.value - 1)
  }
}

const applyFilters = () => {
  updateURL(true) // Reset page to 1
}

const clearFilters = () => {
  filters.value = {
    text: '',
    city: '',
    province_id: null,
    tags: [],
    favorites: false,
    order_by: 'created_at',
    order_direction: 'desc'
  }
  updateURL(true)
}

const toggleSortDirection = () => {
  filters.value.order_direction = filters.value.order_direction === 'asc' ? 'desc' : 'asc'
  updateURL(true)
}

const hasActiveFilters = computed(() => {
  return filters.value.text.trim() !== '' ||
         filters.value.city.trim() !== '' ||
         filters.value.province_id !== null ||
         filters.value.tags.length > 0 ||
         filters.value.favorites ||
         filters.value.order_by !== 'created_at' ||
         filters.value.order_direction !== 'desc'
})

// Generar números de página para mostrar
const pageNumbers = computed(() => {
  const pages = []
  const maxVisible = 5

  if (totalPages.value <= maxVisible) {
    for (let i = 1; i <= totalPages.value; i++) {
      pages.push(i)
    }
  } else {
    pages.push(1)

    let start = Math.max(2, currentPage.value - 1)
    let end = Math.min(totalPages.value - 1, currentPage.value + 1)

    if (currentPage.value <= 3) {
      end = 4
    }

    if (currentPage.value >= totalPages.value - 2) {
      start = totalPages.value - 3
    }

    if (start > 2) {
      pages.push('...')
    }

    for (let i = start; i <= end; i++) {
      pages.push(i)
    }

    if (end < totalPages.value - 1) {
      pages.push('...')
    }

    pages.push(totalPages.value)
  }

  return pages
})

// Watch route changes
watch(() => route.query, () => {
  initFiltersFromURL()
  fetchSites()
}, { deep: true })

onMounted(() => {
  initFiltersFromURL()
  fetchSites()
})
</script>

<template>
  <div class="min-h-screen bg-gray-50 dark:bg-gray-900 transition-colors duration-200">
    <!-- Header -->
    <div class="bg-white dark:bg-gray-800 shadow-sm border-b border-gray-200 dark:border-gray-700">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div class="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
          <div>
            <h1 class="text-3xl sm:text-4xl font-bold text-gray-900 dark:text-white mb-2">
              Sitios Históricos
            </h1>
            <p class="text-base sm:text-lg text-gray-600 dark:text-gray-400">
              Explora y descubre lugares con historia
            </p>
          </div>

          <!-- Botón de filtros -->
          <button
            @click="showFilters = !showFilters"
            class="inline-flex items-center px-4 py-2 text-sm font-medium rounded-lg border transition-colors duration-200"
            :class="showFilters || hasActiveFilters
              ? 'bg-blue-600 text-white border-blue-600 hover:bg-blue-700 dark:bg-blue-500 dark:hover:bg-blue-600'
              : 'bg-white text-gray-700 border-gray-300 hover:bg-gray-50 dark:bg-gray-700 dark:text-gray-300 dark:border-gray-600 dark:hover:bg-gray-600'"
          >
            <svg class="w-5 h-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3 4a1 1 0 011-1h16a1 1 0 011 1v2.586a1 1 0 01-.293.707l-6.414 6.414a1 1 0 00-.293.707V17l-4 4v-6.586a1 1 0 00-.293-.707L3.293 7.293A1 1 0 013 6.586V4z"></path>
            </svg>
            {{ showFilters ? 'Ocultar filtros' : 'Filtros' }}
            <span v-if="hasActiveFilters && !showFilters" class="ml-2 inline-flex items-center justify-center w-5 h-5 text-xs font-bold bg-white text-blue-600 rounded-full">
              !
            </span>
          </button>
        </div>

        <!-- Panel de filtros -->
        <transition
          enter-active-class="transition-all duration-300 ease-out"
          leave-active-class="transition-all duration-200 ease-in"
          enter-from-class="opacity-0 max-h-0"
          enter-to-class="opacity-100 max-h-[1000px]"
          leave-from-class="opacity-100 max-h-[1000px]"
          leave-to-class="opacity-0 max-h-0"
        >
          <div v-if="showFilters" class="mt-6 overflow-hidden">
            <div class="bg-gray-50 dark:bg-gray-700 rounded-lg p-6 border border-gray-200 dark:border-gray-600">
              <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">

                <!-- Ciudad -->
                <div>
                  <label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                    Ciudad
                  </label>
                  <input
                    v-model="filters.city"
                    type="text"
                    placeholder="Ej: Buenos Aires"
                    class="w-full px-4 py-2 text-sm border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-800 border-gray-300 dark:border-gray-600 text-gray-900 dark:text-gray-100 placeholder-gray-400 dark:placeholder-gray-500"
                    @keyup.enter="applyFilters"
                  />
                </div>

                <!-- Provincia -->
                <div>
                  <label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                    Provincia
                  </label>
                  <select
                    v-model="filters.province_id"
                    class="w-full px-4 py-2 text-sm border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-800 border-gray-300 dark:border-gray-600 text-gray-900 dark:text-gray-100"
                  >
                    <option :value="null">Todas las provincias</option>
                    <option v-for="province in provinces" :key="province.id" :value="province.id">
                      {{ province.name }}
                    </option>
                  </select>
                </div>

                <!-- Ordenar por -->
                <div>
                  <label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                    Ordenar por
                  </label>
                  <div class="flex gap-2">
                    <select
                      v-model="filters.order_by"
                      class="flex-1 px-4 py-2 text-sm border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-800 border-gray-300 dark:border-gray-600 text-gray-900 dark:text-gray-100"
                    >
                      <option v-for="option in sortOptions" :key="option.value" :value="option.value">
                        {{ option.label }}
                      </option>
                    </select>
                    <button
                      @click="toggleSortDirection"
                      class="px-3 py-2 text-sm border rounded-lg transition-colors duration-200 bg-white dark:bg-gray-800 border-gray-300 dark:border-gray-600 text-gray-700 dark:text-gray-300 hover:bg-gray-50 dark:hover:bg-gray-700"
                      :title="filters.order_direction === 'asc' ? 'Ascendente' : 'Descendente'"
                    >
                      <svg v-if="filters.order_direction === 'asc'" class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 15l7-7 7 7"></path>
                      </svg>
                      <svg v-else class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7"></path>
                      </svg>
                    </button>
                  </div>
                </div>

                <!-- Tags (multiselección) -->
                <div class="md:col-span-2">
                  <label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                    Etiquetas
                  </label>
                  <div class="flex flex-wrap gap-2">
                    <label
                      v-for="tag in availableTags"
                      :key="tag.id"
                      class="inline-flex items-center px-3 py-1.5 text-sm rounded-full cursor-pointer transition-colors duration-200"
                      :class="filters.tags.includes(tag.id)
                        ? 'bg-blue-600 text-white dark:bg-blue-500'
                        : 'bg-white text-gray-700 border border-gray-300 hover:bg-gray-50 dark:bg-gray-800 dark:text-gray-300 dark:border-gray-600 dark:hover:bg-gray-700'"
                    >
                      <input
                        type="checkbox"
                        :value="tag.id"
                        v-model="filters.tags"
                        class="sr-only"
                      />
                      {{ tag.name }}
                    </label>
                  </div>
                </div>

                <!-- Favoritos (esqueleto) -->
                <div>
                  <label class="flex items-center cursor-pointer">
                    <input
                      type="checkbox"
                      v-model="filters.favorites"
                      class="w-4 h-4 text-blue-600 bg-white border-gray-300 rounded focus:ring-blue-500 dark:bg-gray-800 dark:border-gray-600 dark:focus:ring-blue-600"
                    />
                    <span class="ml-2 text-sm font-medium text-gray-700 dark:text-gray-300">
                      Solo favoritos
                      <span class="ml-1 text-xs text-gray-500 dark:text-gray-400">(próximamente)</span>
                    </span>
                  </label>
                </div>
              </div>

              <!-- Botones de acción -->
              <div class="flex flex-col sm:flex-row gap-3 mt-6">
                <button
                  @click="applyFilters"
                  class="flex-1 sm:flex-none px-6 py-2 bg-blue-600 text-white text-sm font-medium rounded-lg hover:bg-blue-700 focus:ring-4 focus:ring-blue-300 dark:bg-blue-500 dark:hover:bg-blue-600 dark:focus:ring-blue-800 transition-colors duration-200"
                >
                  Aplicar filtros
                </button>
                <button
                  v-if="hasActiveFilters"
                  @click="clearFilters"
                  class="flex-1 sm:flex-none px-6 py-2 bg-gray-200 text-gray-700 text-sm font-medium rounded-lg hover:bg-gray-300 dark:bg-gray-700 dark:text-gray-300 dark:hover:bg-gray-600 transition-colors duration-200"
                >
                  Limpiar filtros
                </button>
              </div>
            </div>
          </div>
        </transition>
      </div>
    </div>

    <!-- Contenido principal -->
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">

      <!-- Loading state -->
      <div v-if="loading" class="flex justify-center items-center py-20">
        <div class="text-center">
          <svg class="animate-spin h-12 w-12 text-blue-600 dark:text-blue-400 mx-auto mb-4" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
            <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
            <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
          </svg>
          <p class="text-gray-600 dark:text-gray-400">Cargando sitios históricos...</p>
        </div>
      </div>

      <!-- Error state -->
      <div v-else-if="error" class="max-w-md mx-auto py-20">
        <div class="bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-lg p-6 text-center">
          <svg class="w-12 h-12 text-red-600 dark:text-red-400 mx-auto mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"></path>
          </svg>
          <h3 class="text-lg font-semibold text-red-800 dark:text-red-300 mb-2">
            Error al cargar los sitios
          </h3>
          <p class="text-red-600 dark:text-red-400 mb-4">{{ error }}</p>
          <button
            @click="fetchSites()"
            class="px-4 py-2 bg-red-600 text-white rounded-lg hover:bg-red-700 dark:bg-red-700 dark:hover:bg-red-800 transition-colors duration-200"
          >
            Intentar nuevamente
          </button>
        </div>
      </div>

      <!-- Empty state -->
      <div v-else-if="sites.length === 0" class="max-w-md mx-auto py-20">
        <div class="bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-lg p-8 text-center">
          <svg class="w-16 h-16 text-gray-400 dark:text-gray-600 mx-auto mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"></path>
          </svg>
          <h3 class="text-lg font-semibold text-gray-900 dark:text-white mb-2">
            No se encontraron resultados
          </h3>
          <p class="text-gray-600 dark:text-gray-400 mb-4">
            Intenta ajustar los filtros de búsqueda
          </p>
          <button
            v-if="hasActiveFilters"
            @click="clearFilters"
            class="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 dark:bg-blue-500 dark:hover:bg-blue-600 transition-colors duration-200"
          >
            Limpiar filtros
          </button>
        </div>
      </div>

      <!-- Grid de sitios -->
      <div v-else>
        <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
          <SiteCard
            v-for="site in sites"
            :key="site.id"
            :id="site.id"
            :name="site.name"
            :image="site.image_url || site.images?.[0]?.url || '/placeholder-image.jpg'"
            :city="site.city"
            :province="site.province"
            :status="site.conservation_status"
            :tags="site.tags || []"
            @click="goToSiteDetail(site.id)"
          />
        </div>

        <!-- Paginación -->
        <div class="mt-8 flex flex-col sm:flex-row items-center justify-between gap-4">
          <!-- Información de resultados -->
          <div class="text-sm text-gray-600 dark:text-gray-400">
            Mostrando
            <span class="font-semibold text-gray-900 dark:text-white">{{ ((currentPage - 1) * perPage) + 1 }}</span>
            -
            <span class="font-semibold text-gray-900 dark:text-white">{{ Math.min(currentPage * perPage, totalSites) }}</span>
            de
            <span class="font-semibold text-gray-900 dark:text-white">{{ totalSites }}</span>
            sitios
          </div>

          <!-- Controles de paginación -->
          <nav class="flex items-center gap-2">
            <!-- Botón anterior -->
            <button
              @click="prevPage"
              :disabled="currentPage === 1"
              class="inline-flex items-center px-3 py-2 text-sm font-medium rounded-lg border transition-colors duration-200"
              :class="currentPage === 1
                ? 'bg-gray-100 text-gray-400 border-gray-200 cursor-not-allowed dark:bg-gray-800 dark:text-gray-600 dark:border-gray-700'
                : 'bg-white text-gray-700 border-gray-300 hover:bg-gray-50 dark:bg-gray-800 dark:text-gray-300 dark:border-gray-600 dark:hover:bg-gray-700'"
            >
              <svg class="w-4 h-4 mr-1" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 19l-7-7 7-7"></path>
              </svg>
              Anterior
            </button>

            <!-- Números de página -->
            <div class="hidden sm:flex items-center gap-1">
              <button
                v-for="page in pageNumbers"
                :key="page"
                @click="typeof page === 'number' ? goToPage(page) : null"
                :disabled="page === '...'"
                class="min-w-[40px] px-3 py-2 text-sm font-medium rounded-lg transition-colors duration-200"
                :class="page === currentPage
                  ? 'bg-blue-600 text-white dark:bg-blue-500'
                  : page === '...'
                  ? 'bg-transparent text-gray-400 cursor-default dark:text-gray-600'
                  : 'bg-white text-gray-700 border border-gray-300 hover:bg-gray-50 dark:bg-gray-800 dark:text-gray-300 dark:border-gray-600 dark:hover:bg-gray-700'"
              >
                {{ page }}
              </button>
            </div>

            <!-- Selector de página en móvil -->
            <div class="sm:hidden">
              <span class="text-sm font-medium text-gray-700 dark:text-gray-300">
                Página {{ currentPage }} de {{ totalPages }}
              </span>
            </div>

            <!-- Botón siguiente -->
            <button
              @click="nextPage"
              :disabled="currentPage === totalPages"
              class="inline-flex items-center px-3 py-2 text-sm font-medium rounded-lg border transition-colors duration-200"
              :class="currentPage === totalPages
                ? 'bg-gray-100 text-gray-400 border-gray-200 cursor-not-allowed dark:bg-gray-800 dark:text-gray-600 dark:border-gray-700'
                : 'bg-white text-gray-700 border-gray-300 hover:bg-gray-50 dark:bg-gray-800 dark:text-gray-300 dark:border-gray-600 dark:hover:bg-gray-700'"
            >
              Siguiente
              <svg class="w-4 h-4 ml-1" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5l7 7-7 7"></path>
              </svg>
            </button>
          </nav>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
/* Animación suave para la aparición de las cards */
.grid > * {
  animation: fadeIn 0.5s ease-in;
}

@keyframes fadeIn {
  from {
    opacity: 0;
    transform: translateY(10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

/* Mejora del spinner en modo oscuro */
@media (prefers-color-scheme: dark) {
  .animate-spin {
    filter: drop-shadow(0 0 8px rgba(59, 130, 246, 0.5));
  }
}

/* Ocultar checkbox visualmente pero mantener accesibilidad */
.sr-only {
  position: absolute;
  width: 1px;
  height: 1px;
  padding: 0;
  margin: -1px;
  overflow: hidden;
  clip: rect(0, 0, 0, 0);
  white-space: nowrap;
  border-width: 0;
}
</style>
