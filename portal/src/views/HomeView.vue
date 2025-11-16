<template>
  <main class="dark:bg-slate-900 min-h-screen">
    <Hero />

    <section class="py-16 dark:bg-slate-900">
      <div class="container mx-auto px-4">
        <div class="flex justify-between items-center mb-10">
          <h2 class="text-3xl font-bold text-slate-800 dark:text-slate-100">Más visitados</h2>
          <a href="#" class="text-indigo-600 hover:text-indigo-700 dark:text-indigo-400 dark:hover:text-indigo-300
                             flex items-center gap-2 font-medium transition-colors group">
            Ver todos
            <font-awesome-icon :icon="['fas', 'chevron-right']"
                               class="w-4 h-4 group-hover:translate-x-1 transition-transform" />
          </a>
        </div>

        <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-8">
          <div v-for="i in 4" :key="`visited-${i}`"
               class="group cursor-pointer transform hover:-translate-y-2 transition-all duration-300">
            <div class="aspect-square bg-indigo-50 dark:bg-indigo-900/20
                        border border-indigo-100 dark:border-indigo-900 rounded-2xl overflow-hidden mb-4
                        shadow-lg shadow-indigo-100/50 dark:shadow-indigo-900/30 group-hover:shadow-xl group-hover:shadow-indigo-200/50
                        dark:group-hover:shadow-indigo-800/50 transition-all duration-300 relative">
              <div class="absolute inset-0 bg-linear-to-br from-indigo-300/10 to-purple-300/10"></div>
              <div class="w-full h-full flex items-center justify-center relative z-10">
                <font-awesome-icon :icon="['far', 'image']"
                                   class="text-6xl text-indigo-300 dark:text-indigo-500" />
              </div>
            </div>
            <div class="space-y-3 px-1">
              <div class="h-3 bg-slate-300 dark:bg-slate-700 rounded-full w-3/4 animate-pulse"></div>
              <div class="h-2 bg-slate-200 dark:bg-slate-800 rounded-full w-full animate-pulse [animation-delay:200ms]"></div>
              <div class="h-2 bg-slate-200 dark:bg-slate-800 rounded-full w-5/6 animate-pulse [animation-delay:400ms]"></div>
            </div>
          </div>
        </div>
      </div>
    </section>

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
          <div class="text-center bg-white dark:bg-slate-700 rounded-lg p-8 shadow-sm border border-gray-200 dark:border-gray-600">
            <font-awesome-icon :icon="['fas', 'star']" class="text-5xl text-gray-300 dark:text-gray-500 mb-4" />
            <h3 class="text-xl font-semibold text-gray-700 dark:text-gray-300 mb-2">No hay sitios puntuados</h3>
            <p class="text-gray-500 dark:text-gray-400">Aún no hay sitios históricos con puntuaciones disponibles.</p>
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
          <div class="text-center bg-white dark:bg-slate-700 rounded-lg p-8 shadow-sm border border-gray-200 dark:border-gray-600">
            <font-awesome-icon :icon="['fas', 'star']" class="text-5xl text-gray-300 dark:text-gray-500 mb-4" />
            <h3 class="text-xl font-semibold text-gray-700 dark:text-gray-300 mb-2">No hay sitios recien agregados</h3>
            <p class="text-gray-500 dark:text-gray-400">Aún no hay sitios históricos recien agregados.</p>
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
          <div class="text-center bg-white dark:bg-slate-700 rounded-lg p-8 shadow-sm border border-gray-200 dark:border-gray-600">
            <font-awesome-icon :icon="['fas', 'heart']" class="text-5xl text-gray-300 dark:text-gray-500 mb-4" />
            <h3 class="text-xl font-semibold text-gray-700 dark:text-gray-300 mb-2">Iniciá sesión para ver tus sitios históricos favoritos</h3>
            <p class="text-gray-500 dark:text-gray-400">Iniciá sesión para acceder a tu listado de favoritos.</p>
          </div>
        </div>

        <div v-else class="flex justify-center py-16">
          <div class="text-center bg-white dark:bg-slate-700 rounded-lg p-8 shadow-sm border border-gray-200 dark:border-gray-600">
            <font-awesome-icon :icon="['fas', 'star']" class="text-5xl text-gray-300 dark:text-gray-500 mb-4" />
            <h3 class="text-xl font-semibold text-gray-700 dark:text-gray-300 mb-2">No hay sitios favoritos</h3>
            <p class="text-gray-500 dark:text-gray-400">Aún no hay sitios históricos favoritos.</p>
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
import { apiService } from "@/api.js"
import { storeToRefs } from 'pinia'
import { useAuthStore } from '@/stores'

const authStore = useAuthStore()
const { user, isLoggedIn } = storeToRefs(authStore)

const router = useRouter()
const route = useRoute()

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

    const response = await fetch(`http://localhost:5000/api/sites?${params}`)

    if (!response.ok) {
      throw new Error('Error al cargar los sitios mejor puntuados')
    }

    const data = await response.json()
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

    const response = await fetch(`http://localhost:5000/api/sites?${params}`)

    if (!response.ok) {
      throw new Error('Error al cargar los sitios recientes')
    }

    const data = await response.json()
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
