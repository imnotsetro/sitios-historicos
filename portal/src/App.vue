<template>
  <div class="min-h-screen dark:bg-gray-950">
    <Navbar />

    <RouterView />

    <footer class="border-t border-slate-200 dark:border-slate-700">
      <div class="container mx-auto px-4 py-12">
        <div class="grid grid-cols-1 md:grid-cols-3 gap-10">
          <div class="space-y-4">
            <div class="h-4 bg-slate-300 dark:bg-slate-700 rounded-full w-32 animate-pulse"></div>
            <div class="h-3 bg-slate-200 dark:bg-slate-800 rounded-full w-24 animate-pulse [animation-delay:200ms]"></div>
            <div class="h-3 bg-slate-200 dark:bg-slate-800 rounded-full w-28 animate-pulse [animation-delay:400ms]"></div>
          </div>

          <div class="space-y-4">
            <div class="h-4 bg-slate-300 dark:bg-slate-700 rounded-full w-24 animate-pulse"></div>
            <div class="h-3 bg-slate-200 dark:bg-slate-800 rounded-full w-20 animate-pulse [animation-delay:200ms]"></div>
          </div>

          <div class="space-y-4">
            <div class="h-4 bg-slate-300 dark:bg-slate-700 rounded-full w-full animate-pulse"></div>
            <div class="h-3 bg-slate-200 dark:bg-slate-800 rounded-full w-full animate-pulse [animation-delay:200ms]"></div>
          </div>
        </div>
      </div>
    </footer>
  </div>
</template>
<script setup>
import Navbar from "@/components/navigation/Navbar.vue";
import { useUserStore } from "@/stores/user";
import { storeToRefs} from "pinia";
import { onMounted } from 'vue'

const userStore = useUserStore();

//Acceso reactivo a state y getters
const { isLoggedIn, user } = storeToRefs(userStore);

onMounted(() => {
  userStore.checkAuth()
})

const loginWithGoogle = () => {
  window.location.href = import.meta.env.VITE_API_URL + "/api/auth";
  userStore.loginSuccess();
};

const handleLogout = () => {
  userStore.logoutUser();
};
</script>
