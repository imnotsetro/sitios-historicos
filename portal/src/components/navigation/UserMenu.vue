<template>
  <div class="relative">
    <!-- Not logged in -->
    <button
      v-if="!isLoggedIn"
      @click="$emit('login')"
      class="flex items-center gap-2 px-4 py-2 bg-white dark:bg-gray-800 border border-gray-300 dark:border-gray-700 rounded-lg text-gray-700 dark:text-gray-300 hover:bg-gray-50 dark:hover:bg-gray-700 transition-colors"
    >
      <font-awesome-icon :icon="['fab', 'google']" />
      <span class="hidden sm:inline">Login with Google</span>
    </button>

    <!-- Logged in -->
    <div v-else>
      <button
        @click="toggleMenu"
        class="flex items-center gap-3 p-2 rounded-lg hover:bg-gray-100 dark:hover:bg-gray-800 transition-colors"
      >
        <img
          :src="user.avatar"
          :alt="user.name"
          class="w-8 h-8 rounded-full"
        />
        <span class="hidden sm:inline text-gray-900 dark:text-white font-medium">
          {{ user.name }}
        </span>
        <font-awesome-icon
          icon="chevron-down"
          class="text-gray-600 dark:text-gray-400 text-sm"
          :class="{ 'rotate-180': showMenu }"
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
          v-if="showMenu"
          class="absolute right-0 mt-2 w-56 rounded-lg shadow-lg bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-700 py-1"
        >

          <a href="#"
            @click.prevent="handleAction('profile')"
            class="flex items-center gap-3 px-4 py-2 text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-700"
          >
            <font-awesome-icon icon="user" class="w-4" />
            Ver mi perfil
          </a>

          <a href="#"
            @click.prevent="handleAction('reviews')"
            class="flex items-center gap-3 px-4 py-2 text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-700"
          >
            <font-awesome-icon icon="star" class="w-4" />
            Mis reseñas
          </a>

          <a href="#"
            @click.prevent="handleAction('favorites')"
            class="flex items-center gap-3 px-4 py-2 text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-700"
          >
            <font-awesome-icon icon="heart" class="w-4" />
            Mis favoritos
          </a>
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

<script>
export default {
  name: 'UserMenu',
  props: {
    isLoggedIn: {
      type: Boolean,
      default: false
    },
    user: {
      type: Object,
      default: () => ({
        name: '',
        avatar: ''
      })
    }
  },
  data() {
    return {
      showMenu: false
    }
  },
  methods: {
    toggleMenu() {
      this.showMenu = !this.showMenu
    },
    handleAction(action) {
      this.showMenu = false
      this.$emit('menu-action', action)
    },
    handleLogout() {
      this.showMenu = false
      this.$emit('logout')
    }
  },
  mounted() {
    document.addEventListener('click', (e) => {
      if (!this.$el.contains(e.target)) {
        this.showMenu = false
      }
    })
  }
}
</script>