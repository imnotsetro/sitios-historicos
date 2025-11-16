<template>
  <nav class="bg-white dark:bg-gray-900 border-b border-gray-200 dark:border-gray-700
              sticky top-0 z-1500 transition-colors duration-300">
    <div class="max-w-screen-2xl mx-auto px-4 sm:px-6 lg:px-8">
      <div class="flex items-center justify-between h-16">
        <div class="flex items-center space-x-3">
          <router-link to="/" class="text-xl font-semibold text-gray-900 dark:text-white">
            Sitios Históricos
          </router-link>
        </div>

        <UserMenu />

      </div>
    </div>
  </nav>
</template>

<script setup>
import UserMenu from './UserMenu.vue'
</script>
