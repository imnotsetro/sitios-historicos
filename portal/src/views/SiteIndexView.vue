<script setup>
import { ref, onMounted, computed, watch } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import SiteCard from '@/components/card/SiteCard.vue'
import ProximityMapFilter from '@/components/map/ProximityMapFilter.vue'
import { apiService } from "@/api.js"
import { storeToRefs } from 'pinia'
import { useAuthStore } from '@/stores'

// Auth Store
const authStore = useAuthStore()
const { user, isLoggedIn } = storeToRefs(authStore)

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

// Estado del filtro de proximidad
const proximityFilter = ref({
  active: false,
  latitude: -34.9215,
  longitude: -57.9545,
  radius: 10
})

// Datos para selectores
const provinces = ref([])
const availableTags = ref([])
const showFilters = ref(false)
const tagsExpanded = ref(true)

// Opciones de ordenamiento
const sortOptions = [
  { value: 'created_at', label: 'Fecha de registro', icon: 'M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z' },
  { value: 'name', label: 'Nombre', icon: 'M3 4h13M3 8h9m-9 4h9m5-4v12m0 0l-4-4m4 4l4-4' },
  { value: 'reviews_average', label: 'Mejor valorados', icon: 'M11.049 2.927c.3-.921 1.603-.921 1.902 0l1.519 4.674a1 1 0 00.95.69h4.915c.969 0 1.371 1.24.588 1.81l-3.976 2.888a1 1 0 00-.363 1.118l1.518 4.674c.3.922-.755 1.688-1.538 1.118l-3.976-2.888a1 1 0 00-1.176 0l-3.976 2.888c-.783.57-1.838-.197-1.538-1.118l1.518-4.674a1 1 0 00-.363-1.118l-3.976-2.888c-.784-.57-.38-1.81.588-1.81h4.914a1 1 0 00.951-.69l1.519-4.674z' }
]

// Función para navegar al detalle del sitio
const goToSiteDetail = (siteId) => {
  router.push({ name: 'show', params: { siteId } })
}

// Manejador de actualización de ubicación del mapa
const handleMapLocationUpdate = (location) => {
  proximityFilter.value.latitude = location.latitude
  proximityFilter.value.longitude = location.longitude
  proximityFilter.value.radius = location.radius
}

// Manejador de toggle del filtro de proximidad
const handleProximityToggle = (isActive) => {
  proximityFilter.value.active = isActive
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

  // Inicializar filtro de proximidad desde URL
  if (query.proximity_active === 'true') {
    proximityFilter.value.active = true
    proximityFilter.value.latitude = query.proximity_lat ? parseFloat(query.proximity_lat) : -34.9215
    proximityFilter.value.longitude = query.proximity_lng ? parseFloat(query.proximity_lng) : -57.9545
    proximityFilter.value.radius = query.proximity_radius ? parseFloat(query.proximity_radius) : 10
  }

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

  // Agregar parámetros de proximidad si está activo
  if (proximityFilter.value.active) {
    query.proximity_active = 'true'
    query.proximity_lat = proximityFilter.value.latitude.toString()
    query.proximity_lng = proximityFilter.value.longitude.toString()
    query.proximity_radius = proximityFilter.value.radius.toString()
  }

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

    // Solo agregar favoritos si está logueado
    if (filters.value.favorites && isLoggedIn.value && user.value?.id) {
      params.append('favorites', 'true')
    }

    // Agregar parámetros de proximidad si está activo
    if (proximityFilter.value.active) {
      params.append('proximity_lat', proximityFilter.value.latitude.toString())
      params.append('proximity_lng', proximityFilter.value.longitude.toString())
      params.append('proximity_radius', proximityFilter.value.radius.toString())
    }

    const response = await apiService.get('api/sites', { params });

    const data = response.data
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
  if (filters.value.favorites && !isLoggedIn.value) {
    filters.value.favorites = false
    alert('Debes iniciar sesión para filtrar por favoritos')
    return
  }

  updateURL(true) // Reset page to 1
  showFilters.value = false // Cierra filtros en mobile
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
  // También desactivar filtro de proximidad
  proximityFilter.value.active = false
  updateURL(true)
  showFilters.value = false // Cierra filtros en mobile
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
         proximityFilter.value.active ||
         filters.value.order_by !== 'created_at' ||
         filters.value.order_direction !== 'desc'
})

const activeFiltersCount = computed(() => {
  let count = 0
  if (filters.value.text.trim()) count++
  if (filters.value.city.trim()) count++
  if (filters.value.province_id) count++
  if (filters.value.tags.length > 0) count++
  if (filters.value.favorites) count++
  if (proximityFilter.value.active) count++
  return count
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
  <div class="min-h-screen bg-gray-50 dark:bg-gray-900">
    <!-- Header -->
    <div class="bg-white dark:bg-gray-800 shadow-lg border-b border-gray-200 dark:border-gray-700">
      <div class="max-w-8xl mx-auto px-4 sm:px-6 lg:px-8 py-10">
        <div class="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-6">
          <div class="space-y-3">
            <div class="flex items-center gap-3">
              <div class="p-3 bg-gradient-to-br from-blue-600 to-purple-600 rounded-xl shadow-lg">
                <svg class="w-8 h-8 text-gray-900 dark:text-white" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" d="M19 21V5a2 2 0 00-2-2H7a2 2 0 00-2 2v16m14 0h2m-2 0h-5m-9 0H3m2 0h5M9 7h1m-1 4h1m4-4h1m-1 4h1m-5 10v-5a1 1 0 011-1h2a1 1 0 011 1v5m-4 0h4"></path>
                </svg>
              </div>
              <h1 class="text-4xl sm:text-5xl font-extrabold text-transparent bg-clip-text bg-gray-900 dark:bg-white">
                Sitios Históricos
              </h1>
            </div>
            <p class="text-base sm:text-lg text-gray-600 dark:text-gray-400 flex items-center gap-2">
              <svg class="w-5 h-5 text-blue-500" fill="currentColor" viewBox="0 0 20 20">
                <path d="M10.394 2.08a1 1 0 00-.788 0l-7 3a1 1 0 000 1.84L5.25 8.051a.999.999 0 01.356-.257l4-1.714a1 1 0 11.788 1.838L7.667 9.088l1.94.831a1 1 0 00.787 0l7-3a1 1 0 000-1.838l-7-3zM3.31 9.397L5 10.12v4.102a8.969 8.969 0 00-1.05-.174 1 1 0 01-.89-.89 11.115 11.115 0 01.25-3.762zM9.3 16.573A9.026 9.026 0 007 14.935v-3.957l1.818.78a3 3 0 002.364 0l5.508-2.361a11.026 11.026 0 01.25 3.762 1 1 0 01-.89.89 8.968 8.968 0 00-5.35 2.524 1 1 0 01-1.4 0zM6 18a1 1 0 001-1v-2.065a8.935 8.935 0 00-2-.712V17a1 1 0 001 1z"></path>
              </svg>
              Explora y descubre lugares con historia
            </p>
          </div>

          <!-- Botón de filtros (solo mobile/tablet) -->
          <button
            @click="showFilters = !showFilters"
            type="button"
            class="xl:hidden inline-flex items-center px-6 py-3 text-sm font-semibold rounded-xl border-2 transition-all duration-200 shadow-md hover:shadow-xl transform hover:-translate-y-0.5"
            :class="showFilters || hasActiveFilters
              ? 'bg-blue-600 text-white border-blue-600 hover:bg-blue-800 dark:from-blue-500 dark:to-blue-600'
              : 'bg-white text-gray-700 border-gray-300 hover:bg-gray-50 dark:bg-gray-700 dark:text-gray-200 dark:border-gray-600 dark:hover:bg-gray-600'"
          >
            <svg class="w-5 h-5 mr-2" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" d="M12 6V4m0 2a2 2 0 100 4m0-4a2 2 0 110 4m-6 8a2 2 0 100-4m0 4a2 2 0 110-4m0 4v2m0-6V4m6 6v10m6-2a2 2 0 100-4m0 4a2 2 0 110-4m0 4v2m0-6V4"></path>
            </svg>
            {{ showFilters ? 'Ocultar filtros' : 'Filtros y ordenamiento' }}
            <span v-if="hasActiveFilters && !showFilters" class="ml-2 inline-flex items-center justify-center w-6 h-6 text-xs font-bold bg-white text-blue-600 rounded-full animate-pulse">
              {{ activeFiltersCount }}
            </span>
          </button>
        </div>

        <!-- Panel de filtros mobile/tablet (desplegable) -->
        <transition
          enter-active-class="transition-all duration-300 ease-out"
          leave-active-class="transition-all duration-200 ease-in"
          enter-from-class="opacity-0 -translate-y-4"
          enter-to-class="opacity-100 translate-y-0"
          leave-from-class="opacity-100 translate-y-0"
          leave-to-class="opacity-0 -translate-y-4"
        >
          <div v-if="showFilters" class="mt-8 xl:hidden">
            <div class="bg-gradient-to-br from-white to-gray-50 dark:from-gray-800 dark:to-gray-900 rounded-2xl p-8 border-2 border-gray-200 dark:border-gray-700 shadow-xl">

              <!-- Componente de mapa de proximidad -->
              <div class="mb-8">
                <ProximityMapFilter
                  :initial-lat="proximityFilter.latitude"
                  :initial-lng="proximityFilter.longitude"
                  :initial-radius="proximityFilter.radius"
                  :is-active="proximityFilter.active"
                  @update:location="handleMapLocationUpdate"
                  @update:active="handleProximityToggle"
                />
              </div>

              <h3 class="text-lg font-bold text-gray-900 dark:text-white mb-6 flex items-center gap-2">
                <svg class="w-5 h-5 text-blue-600 dark:text-blue-400" fill="currentColor" viewBox="0 0 20 20">
                  <path fill-rule="evenodd" d="M3 3a1 1 0 011-1h12a1 1 0 011 1v3a1 1 0 01-.293.707L12 11.414V15a1 1 0 01-.293.707l-2 2A1 1 0 018 17v-5.586L3.293 6.707A1 1 0 013 6V3z" clip-rule="evenodd"></path>
                </svg>
                Filtros de búsqueda
              </h3>

              <!-- Búsqueda por texto -->
              <div class="md:col-span-2 lg:col-span-3 mb-6">
                <label class="block text-sm font-semibold text-gray-700 dark:text-gray-300 mb-2 flex items-center gap-2">
                  <svg class="w-4 h-4 text-gray-500" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"></path>
                  </svg>
                  Buscar por nombre o descripción
                </label>
                <div class="relative">
                  <input
                    v-model="filters.text"
                    type="text"
                    placeholder="Ej: museo, iglesia, monumento..."
                    class="w-full px-4 py-3 text-sm border-2 rounded-xl focus:ring-2 focus:ring-blue-500 focus:border-blue-500 bg-white dark:bg-gray-900 border-gray-300 dark:border-gray-600 text-gray-900 dark:text-gray-100 placeholder-gray-400 dark:placeholder-gray-500 transition-all duration-200"
                    @keyup.enter="applyFilters"
                  />
                  <button
                    v-if="filters.text"
                    @click="filters.text = ''"
                    type="button"
                    class="absolute right-3 top-1/2 -translate-y-1/2 p-1 hover:bg-gray-100 dark:hover:bg-gray-700 rounded-full transition-colors"
                    title="Limpiar búsqueda"
                  >
                    <svg class="w-4 h-4 text-gray-400 hover:text-gray-600 dark:hover:text-gray-300" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
                      <path stroke-linecap="round" stroke-linejoin="round" d="M6 18L18 6M6 6l12 12"></path>
                    </svg>
                  </button>
                </div>
              </div>

              <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                <!-- Ciudad -->
                <div>
                  <label class="block text-sm font-semibold text-gray-700 dark:text-gray-300 mb-2 flex items-center gap-2">
                    <svg class="w-4 h-4 text-gray-500" fill="currentColor" viewBox="0 0 20 20">
                      <path fill-rule="evenodd" d="M5.05 4.05a7 7 0 119.9 9.9L10 18.9l-4.95-4.95a7 7 0 010-9.9zM10 11a2 2 0 100-4 2 2 0 000 4z" clip-rule="evenodd"></path>
                    </svg>
                    Ciudad
                  </label>
                  <input
                    v-model="filters.city"
                    type="text"
                    placeholder="Ej: Buenos Aires"
                    class="w-full px-4 py-3 text-sm border-2 rounded-xl focus:ring-2 focus:ring-blue-500 focus:border-blue-500 bg-white dark:bg-gray-900 border-gray-300 dark:border-gray-600 text-gray-900 dark:text-gray-100 placeholder-gray-400 dark:placeholder-gray-500 transition-all duration-200"
                    @keyup.enter="applyFilters"
                  />
                </div>

                <!-- Provincia -->
                <div>
                  <label class="block text-sm font-semibold text-gray-700 dark:text-gray-300 mb-2 flex items-center gap-2">
                    <svg class="w-4 h-4 text-gray-500" fill="currentColor" viewBox="0 0 20 20">
                      <path fill-rule="evenodd" d="M4 4a2 2 0 012-2h8a2 2 0 012 2v12a1 1 0 110 2h-3a1 1 0 01-1-1v-2a1 1 0 00-1-1H9a1 1 0 00-1 1v2a1 1 0 01-1 1H4a1 1 0 110-2V4zm3 1h2v2H7V5zm2 4H7v2h2V9zm2-4h2v2h-2V5zm2 4h-2v2h2V9z" clip-rule="evenodd"></path>
                    </svg>
                    Provincia
                  </label>
                  <select
                    v-model="filters.province_id"
                    class="w-full px-4 py-3 text-sm border-2 rounded-xl focus:ring-2 focus:ring-blue-500 focus:border-blue-500 bg-white dark:bg-gray-900 border-gray-300 dark:border-gray-600 text-gray-900 dark:text-gray-100 transition-all duration-200"
                  >
                    <option :value="null">Todas las provincias</option>
                    <option v-for="province in provinces" :key="province.id" :value="province.id">
                      {{ province.name }}
                    </option>
                  </select>
                </div>

                <!-- Ordenar por -->
                <div>
                  <label class="block text-sm font-semibold text-gray-700 dark:text-gray-300 mb-2 flex items-center gap-2">
                    <svg class="w-4 h-4 text-gray-500" fill="currentColor" viewBox="0 0 20 20">
                      <path d="M3 3a1 1 0 000 2h11a1 1 0 100-2H3zM3 7a1 1 0 000 2h7a1 1 0 100-2H3zM3 11a1 1 0 100 2h4a1 1 0 100-2H3zM15 8a1 1 0 10-2 0v5.586l-1.293-1.293a1 1 0 00-1.414 1.414l3 3a1 1 0 001.414 0l3-3a1 1 0 00-1.414-1.414L15 13.586V8z"></path>
                    </svg>
                    Ordenar por
                  </label>
                  <div class="flex gap-2">
                    <select
                      v-model="filters.order_by"
                      class="flex-1 px-4 py-3 text-sm border-2 rounded-xl focus:ring-2 focus:ring-blue-500 focus:border-blue-500 bg-white dark:bg-gray-900 border-gray-300 dark:border-gray-600 text-gray-900 dark:text-gray-100 transition-all duration-200"
                    >
                      <option v-for="option in sortOptions" :key="option.value" :value="option.value">
                        {{ option.label }}
                      </option>
                    </select>
                    <button
                      @click="toggleSortDirection"
                      type="button"
                      class="px-4 py-3 text-sm border-2 rounded-xl transition-all duration-200 bg-white dark:bg-gray-900 border-gray-300 dark:border-gray-600 text-gray-700 dark:text-gray-300 hover:bg-gray-50 dark:hover:bg-gray-800 hover:border-blue-400 dark:hover:border-blue-500"
                      :title="filters.order_direction === 'asc' ? 'Ascendente' : 'Descendente'"
                    >
                      <svg v-if="filters.order_direction === 'asc'" class="w-5 h-5" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
                        <path stroke-linecap="round" stroke-linejoin="round" d="M5 15l7-7 7 7"></path>
                      </svg>
                      <svg v-else class="w-5 h-5" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
                        <path stroke-linecap="round" stroke-linejoin="round" d="M19 9l-7 7-7-7"></path>
                      </svg>
                    </button>
                  </div>
                </div>

                <!-- Tags (multiselección) -->
                <div class="md:col-span-2 lg:col-span-3">
                  <label class="block text-sm font-semibold text-gray-700 dark:text-gray-300 mb-3 flex items-center gap-2">
                    <svg class="w-4 h-4 text-gray-500" fill="currentColor" viewBox="0 0 20 20">
                      <path fill-rule="evenodd" d="M17.707 9.293a1 1 0 010 1.414l-7 7a1 1 0 01-1.414 0l-7-7A.997.997 0 012 10V5a3 3 0 013-3h5c.256 0 .512.098.707.293l7 7zM5 6a1 1 0 100-2 1 1 0 000 2z" clip-rule="evenodd"></path>
                    </svg>
                    Etiquetas
                    <span class="text-xs text-gray-500 dark:text-gray-400 font-normal">(selecciona una o varias)</span>
                  </label>
                  <div class="flex flex-wrap gap-2">
                    <label
                      v-for="tag in availableTags"
                      :key="tag.id"
                      class="inline-flex items-center px-4 py-2 text-sm font-medium rounded-xl cursor-pointer transition-all duration-200 transform hover:scale-105"
                      :class="filters.tags.includes(tag.id)
                        ? 'bg-gradient-to-r from-blue-600 to-blue-700 text-white shadow-lg shadow-blue-500/50 dark:from-blue-500 dark:to-blue-600'
                        : 'bg-white text-gray-700 border-2 border-gray-300 hover:border-blue-400 hover:bg-blue-50 dark:bg-gray-800 dark:text-gray-300 dark:border-gray-600 dark:hover:border-blue-500 dark:hover:bg-gray-700'"
                    >
                      <input
                        type="checkbox"
                        :value="tag.id"
                        v-model="filters.tags"
                        class="sr-only"
                      />
                      <svg class="w-4 h-4 mr-1.5" fill="currentColor" viewBox="0 0 20 20">
                        <path fill-rule="evenodd" d="M17.707 9.293a1 1 0 010 1.414l-7 7a1 1 0 01-1.414 0l-7-7A.997.997 0 012 10V5a3 3 0 013-3h5c.256 0 .512.098.707.293l7 7zM5 6a1 1 0 100-2 1 1 0 000 2z" clip-rule="evenodd"></path>
                      </svg>
                      {{ tag.name }}
                    </label>
                  </div>
                </div>

                <!-- Favoritos (versión toggle para mobile/tablet) -->
                <div class="md:col-span-2 lg:col-span-3">
                  <button
                    @click="!isLoggedIn ? alert('Debes iniciar sesión para filtrar por favoritos') : (filters.favorites = !filters.favorites)"
                    type="button"
                    :disabled="!isLoggedIn"
                    :class="[
                      'w-full flex items-center justify-between p-4 rounded-xl border-2 transition-all duration-200',
                      !isLoggedIn
                        ? 'border-gray-200 dark:border-gray-700 bg-gray-50 dark:bg-gray-800/50 cursor-not-allowed opacity-60'
                        : 'border-gray-200 dark:border-gray-700 hover:border-blue-400 dark:hover:border-blue-500 cursor-pointer bg-white dark:bg-gray-800 hover:bg-blue-50 dark:hover:bg-gray-700'
                    ]"
                  >
                    <div class="flex items-center gap-3">
                      <svg class="w-4 h-4" :class="filters.favorites ? 'text-red-500' : 'text-gray-500'" fill="currentColor" viewBox="0 0 20 20">
                        <path fill-rule="evenodd" d="M3.172 5.172a4 4 0 015.656 0L10 6.343l1.172-1.171a4 4 0 115.656 5.656L10 17.657l-6.828-6.829a4 4 0 010-5.656z" clip-rule="evenodd"></path>
                      </svg>
                      <div class="text-left">
                        <span class="text-sm font-semibold text-gray-900 dark:text-white block">
                          Mis Favoritos
                        </span>
                        <span v-if="!isLoggedIn" class="text-xs text-gray-500 dark:text-gray-400 block">
                          (Inicia sesión para usar esta función)
                        </span>
                      </div>
                    </div>

                    <!-- Toggle Switch -->
                    <div
                      :class="[
                        'relative inline-flex h-6 w-11 items-center rounded-full transition-colors duration-200',
                        filters.favorites
                          ? 'bg-blue-600'
                          : 'bg-gray-300 dark:bg-gray-600',
                        !isLoggedIn && 'opacity-50'
                      ]"
                    >
                      <span
                        :class="[
                          'inline-block h-5 w-5 transform rounded-full bg-white shadow-lg transition-transform duration-200',
                          filters.favorites ? 'translate-x-6' : 'translate-x-0.5'
                        ]"
                      ></span>
                    </div>
                  </button>
                </div>
              </div>

              <!-- Botones de acción -->
              <div class="flex flex-col sm:flex-row gap-3 mt-8 pt-6 border-t-2 border-gray-200 dark:border-gray-700">
                <button
                  @click="applyFilters"
                  type="button"
                  class="flex-1 sm:flex-none relative px-8 py-3 bg-blue-600 text-white text-sm font-bold rounded-xl hover:bg-blue-800 focus:ring-4 focus:ring-blue-300 dark:focus:ring-blue-800 transition-all duration-200 shadow-lg hover:shadow-xl transform hover:-translate-y-0.5 overflow-hidden group"
                >
                  <span class="relative z-10 flex items-center justify-center gap-2">
                    <svg class="w-5 h-5" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
                      <path stroke-linecap="round" stroke-linejoin="round" d="M5 13l4 4L19 7"></path>
                    </svg>
                    Aplicar filtros
                  </span>
                  <div class="absolute inset-0 bg-gradient-to-r from-blue-700 to-blue-800 opacity-0 group-hover:opacity-100 transition-opacity duration-200"></div>
                </button>
                <button
                  v-if="hasActiveFilters"
                  @click="clearFilters"
                  type="button"
                  class="flex-1 sm:flex-none px-8 py-3 bg-white dark:bg-gray-700 text-gray-700 dark:text-gray-300 text-sm font-bold rounded-xl border-2 border-gray-300 dark:border-gray-600 hover:bg-gray-100 dark:hover:bg-gray-600 hover:border-gray-400 dark:hover:border-gray-500 transition-all duration-200 shadow-md hover:shadow-lg flex items-center justify-center gap-2"
                >
                  <svg class="w-5 h-5" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" d="M6 18L18 6M6 6l12 12"></path>
                  </svg>
                  Limpiar filtros
                </button>
              </div>
            </div>
          </div>
        </transition>
      </div>
    </div>

    <!-- Contenido principal con sidebar en desktop -->
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
      <div class="flex gap-8">

    <!-- Sidebar de filtros en desktop (siempre visible) -->
    <aside class="hidden xl:block w-72 flex-shrink-0">
      <div class="sticky top-4 bg-gradient-to-br from-white to-gray-50 dark:from-gray-800 dark:to-gray-900 rounded-2xl p-5 border-2 border-gray-200 dark:border-gray-700 shadow-xl max-h-[calc(100vh-6rem)] overflow-y-auto">

        <!-- Componente de mapa de proximidad -->
        <div class="mb-5">
          <ProximityMapFilter
            :initial-lat="proximityFilter.latitude"
            :initial-lng="proximityFilter.longitude"
            :initial-radius="proximityFilter.radius"
            :is-active="proximityFilter.active"
            @update:location="handleMapLocationUpdate"
            @update:active="handleProximityToggle"
          />
        </div>

        <h3 class="text-base font-bold text-gray-900 dark:text-white mb-4 flex items-center gap-2">
          <svg class="w-4 h-4 text-blue-600 dark:text-blue-400" fill="currentColor" viewBox="0 0 20 20">
            <path fill-rule="evenodd" d="M3 3a1 1 0 011-1h12a1 1 0 011 1v3a1 1 0 01-.293.707L12 11.414V15a1 1 0 01-.293.707l-2 2A1 1 0 018 17v-5.586L3.293 6.707A1 1 0 013 6V3z" clip-rule="evenodd"></path>
          </svg>
          Filtros
        </h3>

        <!-- Búsqueda por texto -->
        <div class="mb-4">
          <label class="block text-xs font-semibold text-gray-700 dark:text-gray-300 mb-1.5 flex items-center gap-1.5">
            <svg class="w-3.5 h-3.5 text-gray-500" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"></path>
            </svg>
            Buscar
          </label>
          <div class="relative">
            <input
              v-model="filters.text"
              type="text"
              placeholder="Nombre o descripción..."
              class="w-full px-3 py-2 text-sm border-2 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 bg-white dark:bg-gray-900 border-gray-300 dark:border-gray-600 text-gray-900 dark:text-gray-100 placeholder-gray-400 dark:placeholder-gray-500 transition-all duration-200"
              @keyup.enter="applyFilters"
            />
            <button
              v-if="filters.text"
              @click="filters.text = ''"
              type="button"
              class="absolute right-2 top-1/2 -translate-y-1/2 p-1 hover:bg-gray-100 dark:hover:bg-gray-700 rounded-full transition-colors"
              title="Limpiar búsqueda"
            >
              <svg class="w-3.5 h-3.5 text-gray-400 hover:text-gray-600 dark:hover:text-gray-300" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" d="M6 18L18 6M6 6l12 12"></path>
              </svg>
            </button>
          </div>
        </div>

        <!-- Ciudad -->
        <div class="mb-4">
          <label class="block text-xs font-semibold text-gray-700 dark:text-gray-300 mb-1.5 flex items-center gap-1.5">
            <svg class="w-3.5 h-3.5 text-gray-500" fill="currentColor" viewBox="0 0 20 20">
              <path fill-rule="evenodd" d="M5.05 4.05a7 7 0 119.9 9.9L10 18.9l-4.95-4.95a7 7 0 010-9.9zM10 11a2 2 0 100-4 2 2 0 000 4z" clip-rule="evenodd"></path>
            </svg>
            Ciudad
          </label>
          <input
            v-model="filters.city"
            type="text"
            placeholder="Ej: Buenos Aires"
            class="w-full px-3 py-2 text-sm border-2 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 bg-white dark:bg-gray-900 border-gray-300 dark:border-gray-600 text-gray-900 dark:text-gray-100 placeholder-gray-400 dark:placeholder-gray-500 transition-all duration-200"
            @keyup.enter="applyFilters"
          />
        </div>

        <!-- Provincia -->
        <div class="mb-4">
          <label class="block text-xs font-semibold text-gray-700 dark:text-gray-300 mb-1.5 flex items-center gap-1.5">
            <svg class="w-3.5 h-3.5 text-gray-500" fill="currentColor" viewBox="0 0 20 20">
              <path fill-rule="evenodd" d="M4 4a2 2 0 012-2h8a2 2 0 012 2v12a1 1 0 110 2h-3a1 1 0 01-1-1v-2a1 1 0 00-1-1H9a1 1 0 00-1 1v2a1 1 0 01-1 1H4a1 1 0 110-2V4zm3 1h2v2H7V5zm2 4H7v2h2V9zm2-4h2v2h-2V5zm2 4h-2v2h2V9z" clip-rule="evenodd"></path>
            </svg>
            Provincia
          </label>
          <select
            v-model="filters.province_id"
            class="w-full px-3 py-2 text-sm border-2 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 bg-white dark:bg-gray-900 border-gray-300 dark:border-gray-600 text-gray-900 dark:text-gray-100 transition-all duration-200"
          >
            <option :value="null">Todas</option>
            <option v-for="province in provinces" :key="province.id" :value="province.id">
              {{ province.name }}
            </option>
          </select>
        </div>

        <!-- Ordenar por -->
        <div class="mb-4">
          <label class="block text-xs font-semibold text-gray-700 dark:text-gray-300 mb-1.5 flex items-center gap-1.5">
            <svg class="w-3.5 h-3.5 text-gray-500" fill="currentColor" viewBox="0 0 20 20">
              <path d="M3 3a1 1 0 000 2h11a1 1 0 100-2H3zM3 7a1 1 0 000 2h7a1 1 0 100-2H3zM3 11a1 1 0 100 2h4a1 1 0 100-2H3zM15 8a1 1 0 10-2 0v5.586l-1.293-1.293a1 1 0 00-1.414 1.414l3 3a1 1 0 001.414 0l3-3a1 1 0 00-1.414-1.414L15 13.586V8z"></path>
            </svg>
            Ordenar por
          </label>
          <div class="flex gap-1.5">
            <select
              v-model="filters.order_by"
              class="flex-1 px-3 py-2 text-sm border-2 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 bg-white dark:bg-gray-900 border-gray-300 dark:border-gray-600 text-gray-900 dark:text-gray-100 transition-all duration-200"
            >
              <option v-for="option in sortOptions" :key="option.value" :value="option.value">
                {{ option.label }}
              </option>
            </select>
            <button
              @click="toggleSortDirection"
              type="button"
              class="px-2.5 py-2 text-sm border-2 rounded-lg transition-all duration-200 bg-white dark:bg-gray-900 border-gray-300 dark:border-gray-600 text-gray-700 dark:text-gray-300 hover:bg-gray-50 dark:hover:bg-gray-800 hover:border-blue-400 dark:hover:border-blue-500"
              :title="filters.order_direction === 'asc' ? 'Ascendente' : 'Descendente'"
            >
              <svg v-if="filters.order_direction === 'asc'" class="w-4 h-4" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" d="M5 15l7-7 7 7"></path>
              </svg>
              <svg v-else class="w-4 h-4" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" d="M19 9l-7 7-7-7"></path>
              </svg>
            </button>
          </div>
        </div>

        <!-- Tags (versión colapsable) -->
        <div class="mb-4">
          <button
            @click="tagsExpanded = !tagsExpanded"
            type="button"
            class="w-full flex items-center justify-between text-xs font-semibold text-gray-700 dark:text-gray-300 mb-2 hover:text-blue-600 dark:hover:text-blue-400 transition-colors"
          >
            <span class="flex items-center gap-1.5">
              <svg class="w-3.5 h-3.5 text-gray-500" fill="currentColor" viewBox="0 0 20 20">
                <path fill-rule="evenodd" d="M17.707 9.293a1 1 0 010 1.414l-7 7a1 1 0 01-1.414 0l-7-7A.997.997 0 012 10V5a3 3 0 013-3h5c.256 0 .512.098.707.293l7 7zM5 6a1 1 0 100-2 1 1 0 000 2z" clip-rule="evenodd"></path>
              </svg>
              Etiquetas
              <span v-if="filters.tags.length > 0" class="inline-flex items-center justify-center w-5 h-5 text-[10px] font-bold bg-blue-600 text-white rounded-full">
                {{ filters.tags.length }}
              </span>
            </span>
            <svg
              class="w-4 h-4 transition-transform duration-200"
              :class="{ 'rotate-180': tagsExpanded }"
              fill="none"
              stroke="currentColor"
              stroke-width="2"
              viewBox="0 0 24 24"
            >
              <path stroke-linecap="round" stroke-linejoin="round" d="M19 9l-7 7-7-7"></path>
            </svg>
          </button>

          <transition
            enter-active-class="transition-all duration-200 ease-out"
            leave-active-class="transition-all duration-150 ease-in"
            enter-from-class="opacity-0 max-h-0"
            enter-to-class="opacity-100 max-h-96"
            leave-from-class="opacity-100 max-h-96"
            leave-to-class="opacity-0 max-h-0"
          >
            <div v-show="tagsExpanded" class="overflow-hidden">
              <div class="flex flex-wrap gap-1.5">
                <label
                  v-for="tag in availableTags"
                  :key="tag.id"
                  class="inline-flex items-center px-2.5 py-1 text-xs font-medium rounded-md cursor-pointer transition-all duration-200 transform hover:scale-105"
                  :class="filters.tags.includes(tag.id)
                    ? 'bg-gradient-to-r from-blue-600 to-blue-700 text-white shadow-lg shadow-blue-500/50 dark:from-blue-500 dark:to-blue-600'
                    : 'bg-white text-gray-700 border-2 border-gray-300 hover:border-blue-400 hover:bg-blue-50 dark:bg-gray-800 dark:text-gray-300 dark:border-gray-600 dark:hover:border-blue-500 dark:hover:bg-gray-700'"
                >
                  <input
                    type="checkbox"
                    :value="tag.id"
                    v-model="filters.tags"
                    class="sr-only"
                  />
                  <svg class="w-3 h-3 mr-1" fill="currentColor" viewBox="0 0 20 20">
                    <path fill-rule="evenodd" d="M17.707 9.293a1 1 0 010 1.414l-7 7a1 1 0 01-1.414 0l-7-7A.997.997 0 012 10V5a3 3 0 013-3h5c.256 0 .512.098.707.293l7 7zM5 6a1 1 0 100-2 1 1 0 000 2z" clip-rule="evenodd"></path>
                  </svg>
                  {{ tag.name }}
                </label>
              </div>
            </div>
          </transition>
        </div>

        <!-- Favoritos (versión toggle para desktop) -->
        <div class="mb-4">
          <button
            @click="!isLoggedIn ? null : (filters.favorites = !filters.favorites)"
            type="button"
            :disabled="!isLoggedIn"
            :class="[
              'w-full flex items-center justify-between p-2.5 rounded-lg border-2 transition-all duration-200',
              !isLoggedIn
                ? 'border-gray-200 dark:border-gray-700 bg-gray-50 dark:bg-gray-800/50 cursor-not-allowed opacity-60'
                : 'border-gray-200 dark:border-gray-700 hover:border-blue-400 dark:hover:border-blue-500 cursor-pointer bg-white dark:bg-gray-800 hover:bg-blue-50 dark:hover:bg-gray-700'
            ]"
          >
            <div class="flex items-center gap-2">
              <svg class="w-3.5 h-3.5" :class="filters.favorites ? 'text-red-500' : 'text-gray-500'" fill="currentColor" viewBox="0 0 20 20">
                <path fill-rule="evenodd" d="M3.172 5.172a4 4 0 015.656 0L10 6.343l1.172-1.171a4 4 0 115.656 5.656L10 17.657l-6.828-6.829a4 4 0 010-5.656z" clip-rule="evenodd"></path>
              </svg>
              <div class="text-left">
                <span class="text-xs font-semibold text-gray-900 dark:text-white block">
                  Mis Favoritos
                </span>
                <span v-if="!isLoggedIn" class="text-[10px] text-gray-500 dark:text-gray-400 block">
                  Inicia sesión
                </span>
              </div>
            </div>

            <!-- Toggle Switch -->
            <div
              :class="[
                'relative inline-flex h-5 w-9 items-center rounded-full transition-colors duration-200',
                filters.favorites
                  ? 'bg-blue-600'
                  : 'bg-gray-300 dark:bg-gray-600',
                !isLoggedIn && 'opacity-50'
              ]"
            >
              <span
                :class="[
                  'inline-block h-4 w-4 transform rounded-full bg-white transition-transform duration-200',
                  filters.favorites ? 'translate-x-5' : 'translate-x-0.5'
                ]"
              ></span>
            </div>
          </button>
        </div>

        <!-- Botones de acción -->
        <div class="flex flex-col gap-2 pt-3 border-t-2 border-gray-200 dark:border-gray-700">
          <button
            @click="applyFilters"
            type="button"
            class="w-full relative px-4 py-2 bg-blue-600 text-white text-sm font-bold rounded-lg hover:bg-blue-800 focus:ring-4 focus:ring-blue-300 dark:focus:ring-blue-800 transition-all duration-200 shadow-lg hover:shadow-xl transform hover:-translate-y-0.5 overflow-hidden group"
          >
            <span class="relative z-10 flex items-center justify-center gap-2">
              <svg class="w-4 h-4" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" d="M5 13l4 4L19 7"></path>
              </svg>
              Aplicar filtros
            </span>
            <div class="absolute inset-0 bg-gradient-to-r from-blue-700 to-blue-800 opacity-0 group-hover:opacity-100 transition-opacity duration-200"></div>
          </button>
          <button
            v-if="hasActiveFilters"
            @click="clearFilters"
            type="button"
            class="w-full px-4 py-2 bg-white dark:bg-gray-700 text-gray-700 dark:text-gray-300 text-sm font-bold rounded-lg border-2 border-gray-300 dark:border-gray-600 hover:bg-gray-100 dark:hover:bg-gray-600 hover:border-gray-400 dark:hover:border-gray-500 transition-all duration-200 shadow-md hover:shadow-lg flex items-center justify-center gap-2"
          >
            <svg class="w-4 h-4" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" d="M6 18L18 6M6 6l12 12"></path>
            </svg>
            Limpiar filtros
          </button>
        </div>
      </div>
    </aside>

        <!-- Contenido principal -->
        <div class="flex-1 min-w-0">

          <!-- Loading state -->
          <div v-if="loading" class="flex justify-center items-center py-32">
            <div class="text-center">
              <div class="relative">
                <div class="w-20 h-20 border-4 border-blue-200 dark:border-blue-900 rounded-full animate-pulse mx-auto"></div>
                <div class="absolute top-0 left-1/2 -translate-x-1/2">
                  <svg class="animate-spin h-20 w-20 text-blue-600 dark:text-blue-400" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                    <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
                    <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                  </svg>
                </div>
              </div>
              <p class="mt-6 text-lg font-semibold text-gray-700 dark:text-gray-300">Cargando sitios históricos...</p>
              <p class="mt-2 text-sm text-gray-500 dark:text-gray-500">Por favor espera un momento</p>
            </div>
          </div>

          <!-- Error state -->
          <div v-else-if="error" class="max-w-lg mx-auto py-20">
            <div class="bg-gradient-to-br from-red-50 to-red-100 dark:from-red-900/20 dark:to-red-800/10 border-2 border-red-300 dark:border-red-800 rounded-2xl p-8 text-center shadow-xl">
              <div class="inline-flex items-center justify-center w-16 h-16 bg-red-100 dark:bg-red-900/40 rounded-full mb-4">
                <svg class="w-8 h-8 text-red-600 dark:text-red-400" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z"></path>
                </svg>
              </div>
              <h3 class="text-xl font-bold text-red-900 dark:text-red-300 mb-3">
                Error al cargar los sitios
              </h3>
              <p class="text-red-700 dark:text-red-400 mb-6">{{ error }}</p>
              <button
                @click="fetchSites()"
                type="button"
                class="inline-flex items-center gap-2 px-6 py-3 bg-red-600 text-white font-semibold rounded-xl hover:bg-red-700 dark:bg-red-700 dark:hover:bg-red-800 transition-all duration-200 shadow-lg hover:shadow-xl transform hover:-translate-y-0.5"
              >
                <svg class="w-5 h-5" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15"></path>
                </svg>
                Intentar nuevamente
              </button>
            </div>
          </div>

          <!-- Empty state -->
          <div v-else-if="sites.length === 0" class="max-w-lg mx-auto py-20">
            <div class="bg-gradient-to-br from-white to-gray-50 dark:from-gray-800 dark:to-gray-900 border-2 border-gray-200 dark:border-gray-700 rounded-2xl p-12 text-center shadow-xl">
              <div class="inline-flex items-center justify-center w-24 h-24 bg-gray-100 dark:bg-gray-700 rounded-full mb-6">
                <svg class="w-12 h-12 text-gray-400 dark:text-gray-500" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"></path>
                </svg>
              </div>
              <h3 class="text-2xl font-bold text-gray-900 dark:text-white mb-3">
                No se encontraron resultados
              </h3>
              <p class="text-gray-600 dark:text-gray-400 mb-8 text-lg">
                Intenta ajustar los filtros de búsqueda para encontrar lo que buscas
              </p>
                <button
                  v-if="hasActiveFilters"
                  @click="clearFilters"
                  type="button"
                  class="inline-flex items-center gap-2 px-8 py-3 bg-gradient-to-r from-blue-600 to-blue-700 hover:bg-gradient-to-r hover:from-blue-700 hover:to-blue-800 text-white font-semibold rounded-xl transition-all duration-200 shadow-lg hover:shadow-xl transform hover:-translate-y-0.5 focus:outline-none"
                >
                  <svg class="w-5 h-5" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15"></path>
                  </svg>
                  Limpiar filtros
                </button>
            </div>
          </div>

          <!-- Grid de sitios con animación -->
          <div v-else>
            <!-- Información de resultados -->
            <div class="mb-8 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
              <div class="flex items-center gap-3">
                <div class="p-2 bg-blue-100 dark:bg-blue-900 rounded-lg">
                  <svg class="w-5 h-5 text-blue-600 dark:text-blue-400" fill="currentColor" viewBox="0 0 20 20">
                    <path d="M7 3a1 1 0 000 2h6a1 1 0 100-2H7zM4 7a1 1 0 011-1h10a1 1 0 110 2H5a1 1 0 01-1-1zM2 11a2 2 0 012-2h12a2 2 0 012 2v4a2 2 0 01-2 2H4a2 2 0 01-2-2v-4z"></path>
                  </svg>
                </div>
                <div>
                  <p class="text-sm font-semibold text-gray-900 dark:text-white">
                    {{ totalSites }} {{ totalSites === 1 ? 'sitio encontrado' : 'sitios encontrados' }}
                  </p>
                  <p class="text-xs text-gray-500 dark:text-gray-400">
                    Mostrando {{ ((currentPage - 1) * perPage) + 1 }}-{{ Math.min(currentPage * perPage, totalSites) }}
                  </p>
                </div>
              </div>
            </div>

            <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-8">
              <SiteCard
                v-for="site in sites"
                :key="site.id"
                :id="site.id"
                :name="site.name"
                :image="site.cover.url"
                :city="site.city"
                :province="site.province"
                :status="site.conservation_status"
                :tags="site.tags || []"
                @click="goToSiteDetail(site.id)"
              />
            </div>

            <!-- Paginación -->
            <div class="mt-12 bg-white dark:bg-gray-800 rounded-2xl border-2 border-gray-200 dark:border-gray-700 p-6 shadow-lg">
              <div class="flex flex-col lg:flex-row items-center justify-between gap-6">
                <!-- Información de resultados -->
                <div class="text-sm text-gray-600 dark:text-gray-400 flex items-center gap-2">
                  <svg class="w-5 h-5 text-blue-500" fill="currentColor" viewBox="0 0 20 20">
                    <path fill-rule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7-4a1 1 0 11-2 0 1 1 0 012 0zM9 9a1 1 0 000 2v3a1 1 0 001 1h1a1 1 0 100-2v-3a1 1 0 00-1-1H9z" clip-rule="evenodd"></path>
                  </svg>
                  <span>
                    Página
                    <span class="font-bold text-gray-900 dark:text-white">{{ currentPage }}</span>
                    de
                    <span class="font-bold text-gray-900 dark:text-white">{{ totalPages }}</span>
                    •
                    <span class="font-bold text-gray-900 dark:text-white">{{ totalSites }}</span>
                    {{ totalSites === 1 ? 'sitio' : 'sitios' }} en total
                  </span>
                </div>

                <!-- Controles de paginación -->
                <nav class="flex items-center gap-2">
                  <!-- Botón anterior -->
                  <button
                    @click="prevPage"
                    type="button"
                    :disabled="currentPage === 1"
                    class="inline-flex items-center gap-2 px-5 py-2.5 text-sm font-semibold rounded-xl border-2 transition-all duration-200 shadow-md hover:shadow-lg disabled:opacity-50 disabled:cursor-not-allowed"
                    :class="currentPage === 1
                      ? 'bg-gray-100 text-gray-400 border-gray-200 dark:bg-gray-800 dark:text-gray-600 dark:border-gray-700'
                      : 'bg-white text-gray-700 border-gray-300 hover:bg-blue-50 hover:border-blue-400 dark:bg-gray-800 dark:text-gray-300 dark:border-gray-600 dark:hover:bg-gray-700 dark:hover:border-blue-500 transform hover:-translate-x-1'"
                  >
                    <svg class="w-5 h-5" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
                      <path stroke-linecap="round" stroke-linejoin="round" d="M15 19l-7-7 7-7"></path>
                    </svg>
                    <span class="hidden sm:inline">Anterior</span>
                  </button>

                  <!-- Números de página -->
                  <div class="hidden md:flex items-center gap-1">
                    <button
                      v-for="page in pageNumbers"
                      :key="page"
                      @click="typeof page === 'number' ? goToPage(page) : null"
                      type="button"
                      :disabled="page === '...'"
                      class="min-w-[44px] px-4 py-2.5 text-sm font-bold rounded-xl transition-all duration-200"
                      :class="page === currentPage
                        ? 'bg-gradient-to-r from-blue-600 to-blue-700 text-white shadow-lg shadow-blue-500/50 transform scale-110'
                        : page === '...'
                        ? 'bg-transparent text-gray-400 cursor-default dark:text-gray-600'
                        : 'bg-white text-gray-700 border-2 border-gray-300 hover:border-blue-400 hover:bg-blue-50 dark:bg-gray-800 dark:text-gray-300 dark:border-gray-600 dark:hover:border-blue-500 dark:hover:bg-gray-700 hover:scale-105 shadow-md hover:shadow-lg'"
                    >
                      {{ page }}
                    </button>
                  </div>

                  <!-- Selector de página en móvil -->
                  <div class="md:hidden px-4 py-2 bg-gray-100 dark:bg-gray-700 rounded-xl">
                    <span class="text-sm font-bold text-gray-700 dark:text-gray-300">
                      {{ currentPage }} / {{ totalPages }}
                    </span>
                  </div>

                  <!-- Botón siguiente -->
                  <button
                    @click="nextPage"
                    type="button"
                    :disabled="currentPage === totalPages"
                    class="inline-flex items-center gap-2 px-5 py-2.5 text-sm font-semibold rounded-xl border-2 transition-all duration-200 shadow-md hover:shadow-lg disabled:opacity-50 disabled:cursor-not-allowed"
                    :class="currentPage === totalPages
                      ? 'bg-gray-100 text-gray-400 border-gray-200 dark:bg-gray-800 dark:text-gray-600 dark:border-gray-700'
                      : 'bg-white text-gray-700 border-gray-300 hover:bg-blue-50 hover:border-blue-400 dark:bg-gray-800 dark:text-gray-300 dark:border-gray-600 dark:hover:bg-gray-700 dark:hover:border-blue-500 transform hover:translate-x-1'"
                  >
                    <span class="hidden sm:inline">Siguiente</span>
                    <svg class="w-5 h-5" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
                      <path stroke-linecap="round" stroke-linejoin="round" d="M9 5l7 7-7 7"></path>
                    </svg>
                  </button>
                </nav>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
/* Animación suave para la aparición de las cards */
.grid > * {
  animation: fadeInUp 0.6s ease-out backwards;
}

.grid > *:nth-child(1) { animation-delay: 0.05s; }
.grid > *:nth-child(2) { animation-delay: 0.1s; }
.grid > *:nth-child(3) { animation-delay: 0.15s; }
.grid > *:nth-child(4) { animation-delay: 0.2s; }
.grid > *:nth-child(5) { animation-delay: 0.25s; }
.grid > *:nth-child(6) { animation-delay: 0.3s; }
.grid > *:nth-child(7) { animation-delay: 0.35s; }
.grid > *:nth-child(8) { animation-delay: 0.4s; }

@keyframes fadeInUp {
  from {
    opacity: 0;
    transform: translateY(30px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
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

/* Scroll suave para el sidebar */
aside::-webkit-scrollbar {
  width: 6px;
}

aside::-webkit-scrollbar-track {
  background: transparent;
}

aside::-webkit-scrollbar-thumb {
  background: #cbd5e1;
  border-radius: 3px;
}

aside::-webkit-scrollbar-thumb:hover {
  background: #94a3b8;
}

.dark aside::-webkit-scrollbar-thumb {
  background: #475569;
}

.dark aside::-webkit-scrollbar-thumb:hover {
  background: #64748b;
}
</style>
