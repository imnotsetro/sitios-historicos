<template>
  <div class="relative" ref="userMenu">
    <div v-if="isLoading" class="w-8 h-8 animate-pulse bg-gray-300 rounded-full"></div>
    <button
      v-else-if="!isLoggedIn"
      @click="loginWithGoogle"
      class="flex items-center space-x-2 px-4 py-2 bg-white dark:bg-gray-800 border border-gray-300 dark:border-gray-600 rounded-lg hover:bg-gray-50 dark:hover:bg-gray-700 transition-colors"
    >
      <font-awesome-icon :icon="['fab', 'google']" class="text-red-500" />
      <span class="text-gray-700 dark:text-gray-200">Iniciar sesión</span>
    </button>

    <!-- Logged in -->
    <div v-else>
      <button
        @click="toggleMenu"
        class="flex items-center gap-3 p-2 rounded-lg hover:bg-gray-100 dark:hover:bg-gray-800 transition-colors"
      >
        <span class="hidden md:inline text-gray-900 dark:text-white font-medium">
          {{ user.name }}
        </span>
        <img
          :src="user.avatar"
          :alt="user.name"
          class="w-8 h-8 rounded-full"
        />
        <font-awesome-icon
          icon="chevron-down"
          class="text-gray-600 dark:text-gray-400 text-sm"
          :class="{ 'rotate-180': isMenuOpen }"
        />
      </button>

      <!-- Dropdown Menu -->
      <transition
        enter-active-class="transition ease-out duration-100"
        enter-from-class="transform opacity-0 scale-95"
        enter-to-class="transform opacity-100 scale-100"
        leave-active-class="transition ease-in duration-75"
        leave-from-class="transform opacity-100 scale-100"
        leave-to-class="transform opacity-0 scale-95"
      >
        <div
          v-if="isMenuOpen"
          class="absolute right-0 mt-2 w-56 rounded-lg shadow-lg bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-700 py-1"
        >

          <router-link :to="{ name: 'profile' }"
            @click="closeMenu"
            class="flex items-center gap-3 px-4 py-2 text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-700"
          >
            <font-awesome-icon icon="user" class="w-4" />
            Ver mi perfil
          </router-link>

          <router-link
            :to="{ name: 'profile-reviews' }"
            @click="closeMenu"
            class="flex items-center gap-3 px-4 py-2 text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-700"
          >
            <font-awesome-icon icon="star" class="w-4" />
            Mis reseñas
          </router-link>

          <router-link
            :to="{ name: 'profile-favorites' }"
            @click="closeMenu"
                      class="flex items-center gap-3 px-4 py-2 text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-700"
          >
            <font-awesome-icon icon="heart" class="w-4" />
            Mis favoritos
          </router-link>
          <hr class="my-1 border-gray-200 dark:border-gray-700" />

          <a href="#"
            @click.prevent="handleLogout"
            class="flex items-center gap-3 px-4 py-2 text-red-600 dark:text-red-400 hover:bg-gray-100 dark:hover:bg-gray-700"
          >
            <font-awesome-icon icon="sign-out-alt" class="w-4" />
            Cerrar sesión
          </a>
        </div>
      </transition>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from "vue"
import { useAuthStore } from "@/stores"
import { storeToRefs } from "pinia"
import { baseURL } from "@/api.js";

const authStore = useAuthStore()
const { isLoggedIn, user, isLoading } = storeToRefs(authStore)

const isMenuOpen = ref(false)
const userMenu = ref(null)

const loginWithGoogle = () => {
  window.location.href = baseURL + "/api/auth/login?next=" + encodeURIComponent(window.location.href);
}

const toggleMenu = () => {
  isMenuOpen.value = !isMenuOpen.value
}

const closeMenu = () => {
  isMenuOpen.value = false
}

const handleLogout = () => {
  authStore.logout();
};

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
