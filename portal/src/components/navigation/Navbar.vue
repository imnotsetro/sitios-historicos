<template>
  <nav class="bg-white dark:bg-gray-900 border-b border-gray-200 dark:border-gray-700
              sticky top-0 z-50 transition-colors duration-300">
    <div class="max-w-screen-2xl mx-auto px-4 sm:px-6 lg:px-8">
      <div class="flex items-center justify-between h-16">
        <div class="flex items-center space-x-3">
<span class="text-xl font-semibold text-gray-900 dark:text-white">
            Sitios Históricos
          </span>
        </div>

        <div class="flex items-center">
          <button
            v-if="!isLoggedIn"
            @click="loginWithGoogle"
            class="flex items-center space-x-2 px-4 py-2 bg-white dark:bg-gray-800 border border-gray-300 dark:border-gray-600 rounded-lg hover:bg-gray-50 dark:hover:bg-gray-700 transition-colors"
          >
            <font-awesome-icon :icon="['fab', 'google']" class="text-red-500" />
            <span class="text-gray-700 dark:text-gray-200">Iniciar sesión</span>
          </button>

          <div v-else class="relative" ref="userMenu">
            <button
              @click="toggleMenu"
              class="flex items-center space-x-3 px-3 py-2 rounded-lg hover:bg-gray-100 dark:hover:bg-gray-800 transition-colors"
            >
              <img
                :src="user.avatar"
                :alt="user.name"
                class="h-9 w-9 rounded-full object-cover"
              />
              <span class="text-gray-900 dark:text-white font-medium">
                {{ user.name }}
              </span>
              <font-awesome-icon
                :icon="['fas', 'chevron-down']"
                class="text-gray-500 dark:text-gray-400 text-sm"
                :class="{ 'rotate-180': isMenuOpen }"
              />
            </button>

            <transition
              enter-active-class="transition ease-out duration-100"
              enter-from-class="opacity-0 scale-95"
              enter-to-class="opacity-100 scale-100"
              leave-active-class="transition ease-in duration-75"
              leave-from-class="opacity-100 scale-100"
              leave-to-class="opacity-0 scale-95"
            >
              <div
                v-if="isMenuOpen"
                class="absolute right-0 mt-2 w-56 bg-white dark:bg-gray-800 rounded-lg shadow-lg border border-gray-200 dark:border-gray-700 py-1 z-50"
              >
                <router-link
                  to="/perfil"
                  class="flex items-center space-x-3 px-4 py-2 text-gray-700 dark:text-gray-200 hover:bg-gray-100 dark:hover:bg-gray-700"
                  @click="closeMenu"
                >
                  <font-awesome-icon :icon="['fas', 'user']" class="w-4" />
                  <span>Ver mi perfil</span>
                </router-link>
                <router-link
                  to="/mis-resenas"
                  class="flex items-center space-x-3 px-4 py-2 text-gray-700 dark:text-gray-200 hover:bg-gray-100 dark:hover:bg-gray-700"
                  @click="closeMenu"
                >
                  <font-awesome-icon :icon="['fas', 'star']" class="w-4" />
                  <span>Mis reseñas</span>
                </router-link>
                <router-link
                  to="/mis-favoritos"
                  class="flex items-center space-x-3 px-4 py-2 text-gray-700 dark:text-gray-200 hover:bg-gray-100 dark:hover:bg-gray-700"
                  @click="closeMenu"
                >
                  <font-awesome-icon :icon="['fas', 'heart']" class="w-4" />
                  <span>Mis favoritos</span>
                </router-link>
                <hr class="my-1 border-gray-200 dark:border-gray-700" />
                <button
                  @click="logout"
                  class="flex items-center space-x-3 w-full px-4 py-2 text-red-600 dark:text-red-400 hover:bg-gray-100 dark:hover:bg-gray-700"
                >
                  <font-awesome-icon :icon="['fas', 'sign-out-alt']" class="w-4" />
                  <span>Cerrar sesión</span>
                </button>
              </div>
            </transition>
          </div>
        </div>
      </div>
    </div>
  </nav>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
// ... (resto del script)
const router = useRouter()
const searchQuery = ref('')
const isLoggedIn = ref(false)
const isMenuOpen = ref(false)
const userMenu = ref(null)

const user = ref({
  name: 'Usuario',
  avatar: 'https://via.placeholder.com/150'
})

const handleSearch = () => {
  if (searchQuery.value.trim()) {
    router.push({ path: '/buscar', query: { q: searchQuery.value } })
  }
}

const loginWithGoogle = () => {
  // Implementar lógica de login con Google
  console.log('Login con Google')
}

const toggleMenu = () => {
  isMenuOpen.value = !isMenuOpen.value
}

const closeMenu = () => {
  isMenuOpen.value = false
}

const logout = () => {
  // Implementar lógica de logout
  console.log('Logout')
  isLoggedIn.value = false
  closeMenu()
}

const handleClickOutside = (event) => {
  if (userMenu.value && !userMenu.value.contains(event.target)) {
    closeMenu()
  }
}

onMounted(() => {
  document.addEventListener('click', handleClickOutside)
})

onUnmounted(() => {
  document.removeEventListener('click', handleClickOutside)
})
</script>