<template>
  <main class="dark:bg-slate-900 min-h-screen">
    <Hero />

    <hr class="border-t border-slate-100 dark:border-slate-800">

    <!-- Sitios Mejor Puntuados -->
    <section class="py-16 bg-slate-50 dark:bg-slate-800">
      <div class="container mx-auto px-4">
        <div class="flex justify-between items-center mb-10">
          <h2 class="text-3xl font-bold text-slate-800 dark:text-slate-100">Mejor puntuados</h2>
          <router-link
            v-if="!loading && bestRatedSites.length > 0"
            :to="{ name: 'index', query: { order_by: 'reviews_average' } }"
            class="text-indigo-600 hover:text-indigo-700 dark:text-indigo-400 dark:hover:text-indigo-300
             flex items-center gap-2 font-medium transition-colors group">
            Ver todos
            <font-awesome-icon :icon="['fas', 'chevron-right']"
                               class="w-4 h-4 group-hover:translate-x-1 transition-transform" />
          </router-link>
        </div>

        <!-- Mostrar loading o sitios -->
        <div v-if="loading" class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-8">
          <div v-for="i in 3" :key="`loading-${i}`" class="animate-pulse">
            <div class="h-48 bg-gray-300 rounded-lg mb-4"></div>
            <div class="h-4 bg-gray-300 rounded mb-2"></div>
            <div class="h-4 bg-gray-300 rounded w-3/4"></div>
          </div>
        </div>

        <div v-else-if="bestRatedSites.length > 0" class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-8">
          <SiteCard
            v-for="site in bestRatedSites"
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

        <div v-else class="flex justify-center py-16">
          <div class="max-w-lg mx-auto">
              <div class="bg-gradient-to-br from-green-50 to-green-100 dark:from-green-900/20 dark:to-green-800/10 border-2 border-green-300 dark:border-green-800 rounded-2xl p-12 text-center shadow-xl">
              <div class="inline-flex items-center justify-center w-24 h-24 bg-green-100 dark:bg-green-900/40 rounded-full mb-6">
                <svg class="w-12 h-12 text-green-600 dark:text-green-400" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" d="M11.049 2.927c.3-.921 1.603-.921 1.902 0l1.519 4.674a1 1 0 00.95.69h4.915c.969 0 1.371 1.24.588 1.81l-3.976 2.888a1 1 0 00-.363 1.118l1.518 4.674c.3.922-.755 1.688-1.538 1.118l-3.976-2.888a1 1 0 00-1.176 0l-3.976 2.888c-.783.57-1.838-.197-1.538-1.118l1.518-4.674a1 1 0 00-.363-1.118l-3.976-2.888c-.784-.57-.38-1.81.588-1.81h4.914a1 1 0 00.951-.69l1.519-4.674z"></path>
                </svg>
              </div>
              <h3 class="text-2xl font-bold text-green-900 dark:text-green-300 mb-3">No hay sitios puntuados</h3>
              <p class="text-green-700 dark:text-green-400 text-lg">Aún no hay sitios históricos con puntuaciones disponibles.</p>
            </div>
          </div>
        </div>
      </div>
    </section>

    <hr class="border-t border-slate-100 dark:border-slate-800" />

    <!-- Sitios Recién Agregados -->
    <section class="py-16 dark:bg-slate-900">
      <div class="container mx-auto px-4">
        <div class="flex justify-between items-center mb-10">
          <h2 class="text-3xl font-bold text-slate-800 dark:text-slate-100">Recientemente agregados</h2>
          <router-link
            v-if="!loading && recentSites.length > 0"
            :to="{ name: 'index', query: { order_by: 'created_at' } }"
            class="text-indigo-600 hover:text-indigo-700 dark:text-indigo-400 dark:hover:text-indigo-300
                flex items-center gap-2 font-medium transition-colors group">
            Ver todos
            <font-awesome-icon :icon="['fas', 'chevron-right']"
                               class="w-4 h-4 group-hover:translate-x-1 transition-transform" />
          </router-link>
        </div>

        <!-- Mostrar loading o sitios recientes -->
        <div v-if="loading" class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-8">
          <div v-for="i in 3" :key="`loading-recent-${i}`" class="animate-pulse">
            <div class="h-48 bg-gray-700 rounded-lg mb-4"></div>
            <div class="h-4 bg-gray-700 rounded mb-2"></div>
            <div class="h-4 bg-gray-700 rounded w-3/4"></div>
          </div>
        </div>

        <div v-else-if="recentSites.length > 0" class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-8">
          <SiteCard
            v-for="site in recentSites"
            :key="`recent-${site.id}`"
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

        <div v-else class="flex justify-center py-16">
          <div class="max-w-lg mx-auto">
            <div class="bg-gradient-to-br from-orange-50 to-orange-100 dark:from-orange-900/20 dark:to-orange-800/10 border-2 border-orange-300 dark:border-orange-800 rounded-2xl p-12 text-center shadow-xl">
              <div class="inline-flex items-center justify-center w-24 h-24 bg-orange-100 dark:bg-orange-900/40 rounded-full mb-6">
                <svg class="w-12 h-12 text-orange-600 dark:text-orange-400" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z"></path>
                </svg>
              </div>
              <h3 class="text-2xl font-bold text-orange-900 dark:text-orange-300 mb-3">No hay sitios recién agregados</h3>
              <p class="text-orange-700 dark:text-orange-400 text-lg">Aún no hay sitios históricos recién agregados.</p>
            </div>
          </div>
        </div>
        </div>

    </section>

    <!-- Sección de Favoritos (mantengo la original) -->

    <hr class="border-t border-slate-100 dark:border-slate-800" />
    <section class="py-16 bg-slate-50 dark:bg-slate-800">
      <div class="container mx-auto px-4">
        <div class="flex justify-between items-center mb-10">
          <h2 class="text-3xl font-bold text-slate-800 dark:text-slate-100">Favoritos</h2>
          <template v-if="isLoggedIn" >

          <router-link
            :to="{ name: 'index', query: { favorites:'true' } }"
            class="text-indigo-600 hover:text-indigo-700 dark:text-indigo-400 dark:hover:text-indigo-300
             flex items-center gap-2 font-medium transition-colors group">
            Ver todos
            <font-awesome-icon :icon="['fas', 'chevron-right']"
                               class="w-4 h-4 group-hover:translate-x-1 transition-transform" />
          </router-link>
          </template>
        </div>

        <!-- Mostrar loading o sitios recientes -->
        <div v-if="loading" class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-8">
          <div v-for="i in 3" :key="`loading-recent-${i}`" class="animate-pulse">
            <div class="h-48 bg-gray-700 rounded-lg mb-4"></div>
            <div class="h-4 bg-gray-700 rounded mb-2"></div>
            <div class="h-4 bg-gray-700 rounded w-3/4"></div>
          </div>
        </div>

        <div v-else-if="favoriteSites.length > 0" class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-8">
          <SiteCard
            v-for="site in favoriteSites"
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

        <div v-else-if="!isLoggedIn" class="flex justify-center py-16">
          <div class="max-w-lg mx-auto">
            <div class="bg-gradient-to-br from-blue-50 to-blue-100 dark:from-blue-900/20 dark:to-blue-800/10 border-2 border-blue-300 dark:border-blue-800 rounded-2xl p-12 text-center shadow-xl flex flex-col items-center justify-center">
              <div class="inline-flex items-center justify-center w-24 h-24 bg-blue-100 dark:bg-blue-900/40 rounded-full mb-6">
                <svg class="w-12 h-12 text-blue-600 dark:text-blue-400" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" d="M4.318 6.318a4.5 4.5 0 000 6.364L12 20.364l7.682-7.682a4.5 4.5 0 00-6.364-6.364L12 7.636l-1.318-1.318a4.5 4.5 0 00-6.364 0z"></path>
                </svg>
              </div>
              <h3 class="text-2xl font-bold text-blue-900 dark:text-blue-300 mb-3">Iniciá sesión para ver tus favoritos</h3>
              <p class="text-blue-700 dark:text-blue-400 text-lg">Accedé a tu cuenta para ver y gestionar tus sitios históricos favoritos.</p>
              <div class="mt-6 w-full flex justify-center">
                <button
                  @click="loginWithGoogle"
                  class="flex items-center space-x-2 px-4 py-2 bg-white dark:bg-gray-800 border border-gray-300 dark:border-gray-600 rounded-lg hover:bg-gray-50 dark:hover:bg-gray-700 transition-colors"
                >
                  <font-awesome-icon :icon="['fab', 'google']" class="text-red-500" />
                  <span class="text-gray-700 dark:text-gray-200">Iniciar sesión</span>
                </button>
              </div>
            </div>
          </div>
        </div>

        <div v-else class="flex justify-center py-16">
          <div class="max-w-lg mx-auto">
            <div class="bg-gradient-to-br from-blue-50 to-blue-100 dark:from-blue-900/20 dark:to-blue-800/10 border-2 border-blue-300 dark:border-blue-800 rounded-2xl p-12 text-center shadow-xl">
              <div class="inline-flex items-center justify-center w-24 h-24 bg-blue-100 dark:bg-blue-900/40 rounded-full mb-6">
                <svg class="w-12 h-12 text-blue-600 dark:text-blue-400" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" d="M4.318 6.318a4.5 4.5 0 000 6.364L12 20.364l7.682-7.682a4.5 4.5 0 00-6.364-6.364L12 7.636l-1.318-1.318a4.5 4.5 0 00-6.364 0z"></path>
                </svg>
              </div>
              <h3 class="text-2xl font-bold text-blue-900 dark:text-blue-300 mb-3">No tenés sitios favoritos</h3>
              <p class="text-blue-700 dark:text-blue-400 text-lg">Explorá sitios históricos y agregá los que más te gusten a tu lista de favoritos.</p>
            </div>
          </div>
        </div>



      </div>
    </section>

  </main>
</template>
<script setup>
import { ref, onMounted, computed, watch } from 'vue'
import SiteCard from '@/components/card/SiteCard.vue'
import { useRouter, useRoute } from 'vue-router'
import {apiService, baseURL} from "@/api.js"
import { storeToRefs } from 'pinia'
import { useAuthStore } from '@/stores'

const authStore = useAuthStore()
const { user, isLoggedIn } = storeToRefs(authStore)

const router = useRouter()
const route = useRoute()

const loginWithGoogle = () => {
  window.location.href = baseURL + "/api/auth/login?next=" + encodeURIComponent(window.location.href);
}

// Separamos los sitios en dos categorías
const bestRatedSites = ref([])
const recentSites = ref([])
const favoriteSites = ref([])

const loading = ref(true)
const error = ref(null)

// Función para navegar al detalle del sitio
const goToSiteDetail = (siteId) => {
  router.push({ name: 'detail', params: { siteId } })
}

// Función para cargar sitios mejor puntuados
const fetchBestRatedSites = async () => {
  try {
    const params = new URLSearchParams({
      page: '1',
      per_page: '3', // Mostrar 3 sitios
      order_by: 'reviews_average',
      order_direction: 'desc'
    })

    const response = await apiService.get('api/sites', { params })

    const data = response.data
    bestRatedSites.value = data.sites
  } catch (err) {
    console.error('Error fetching best rated sites:', err)
    error.value = err.message
  }
}

// Función para cargar sitios recién agregados
const fetchRecentSites = async () => {
  try {
    const params = new URLSearchParams({
      page: '1',
      per_page: '3', // Mostrar 3 sitios
      order_by: 'created_at',
      order_direction: 'desc'
    })

    const response = await apiService.get('api/sites', { params })

    const data = response.data
    recentSites.value = data.sites
  } catch (err) {
    console.error('Error fetching recent sites:', err)
    error.value = err.message
  }
}


const fetchFavoriteSites = async () => {
  // Solo cargar favoritos si el usuario está logueado
  if (!isLoggedIn.value || !user.value?.id) {
    favoriteSites.value = []
    return
  }

  try {
    const params = new URLSearchParams({
      page: '1',
      per_page: '3',
      order_by: 'created_at',
      order_direction: 'desc'
    })

    // Solo agregar favoritos si está logueado
    if (isLoggedIn.value && user.value?.id) {
      params.append('favorites', 'true')
    }

    const response = await apiService.get('api/sites', { params });

    const data = response.data
    favoriteSites.value = data.sites
  } catch (err) {
    console.error('Error fetching favorite sites:', err)
    error.value = err.message
    favoriteSites.value = []
  }
}

// Función para cargar todos los datos
const loadAllData = async () => {
  loading.value = true
  error.value = null

  try {
    // Cargar ambos tipos de sitios en paralelo
    await Promise.all([
      fetchBestRatedSites(),
      fetchRecentSites(),
      fetchFavoriteSites()
    ])
  } catch (err) {
    error.value = 'Error al cargar los datos'
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  loadAllData()
})

// Watch para cambios en el estado de autenticación
watch(isLoggedIn, () => {
  fetchFavoriteSites()
})

import Hero from "@/components/section/Hero.vue";
</script>
