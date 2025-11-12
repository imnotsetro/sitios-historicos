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

    <section class="py-16 bg-slate-50 dark:bg-slate-800">
      <div class="container mx-auto px-4">
        <div class="flex justify-between items-center mb-10">
          <h2 class="text-3xl font-bold text-slate-800 dark:text-slate-100">Mejor puntuados</h2>
          <a href="#" class="text-indigo-600 hover:text-indigo-700 dark:text-indigo-400 dark:hover:text-indigo-300
                             flex items-center gap-2 font-medium transition-colors group">
            Ver todos
            <font-awesome-icon :icon="['fas', 'chevron-right']"
                               class="w-4 h-4 group-hover:translate-x-1 transition-transform" />
          </a>
        </div>

        <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-8">
          <div v-for="i in 4" :key="`rated-${i}`"
               class="group cursor-pointer transform hover:-translate-y-2 transition-all duration-300">
            <div class="aspect-square bg-purple-50 dark:bg-purple-900/20
                        border border-purple-100 dark:border-purple-900 rounded-2xl overflow-hidden mb-4
                        shadow-lg shadow-purple-100/50 dark:shadow-purple-900/30 group-hover:shadow-xl group-hover:shadow-purple-200/50
                        dark:group-hover:shadow-purple-800/50 transition-all duration-300 relative">
              <div class="absolute inset-0 bg-linear-to-br from-purple-300/10 to-pink-300/10"></div>
              <div class="w-full h-full flex items-center justify-center relative z-10">
                <font-awesome-icon :icon="['far', 'image']"
                                   class="text-6xl text-purple-300 dark:text-purple-500" />
              </div>
            </div>
            <div class="space-y-3 px-1">
              <div class="h-3 bg-slate-300 dark:bg-slate-700 rounded-full w-3/4 animate-pulse"></div>
              <div class="h-2 bg-slate-200 dark:bg-slate-800 rounded-full w-full animate-pulse [animation-delay:200ms]"></div>
              <div v-if="i === 3" class="flex items-center gap-2">
                <div class="h-2 bg-slate-200 dark:bg-slate-800 rounded-full w-1/3 animate-pulse [animation-delay:400ms]"></div>
                <span class="text-slate-400 dark:text-slate-500">
                  <font-awesome-icon :icon="['fas', 'ellipsis']" />
                </span>
              </div>
              <div v-else class="h-2 bg-slate-200 dark:bg-slate-800 rounded-full w-5/6 animate-pulse [animation-delay:400ms]"></div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <hr class="border-t border-slate-100 dark:border-slate-800" />

    <section class="py-16 dark:bg-slate-900">
      <div class="container mx-auto px-4">
        <h2 class="text-3xl font-bold text-slate-800 dark:text-slate-100 mb-10">Recientemente agregados</h2>

        <div class="flex justify-center py-16">
          <div class="relative group">
            <div class="absolute inset-0 bg-indigo-400 dark:bg-indigo-600 rounded-full blur-xl opacity-10
                        group-hover:opacity-20 transition-opacity"></div>
            <div class="relative bg-white dark:bg-slate-700 border-2 border-indigo-100 dark:border-indigo-800
                        rounded-full px-10 py-6 shadow-xl shadow-indigo-100/50 dark:shadow-indigo-900/20">
              <div class="flex items-center gap-3">
                <font-awesome-icon :icon="['far', 'folder-open']" class="text-2xl text-indigo-400 dark:text-indigo-300" />
                <p class="text-slate-600 dark:text-slate-300 font-medium">No hay contenido</p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
  </main>
</template>
<script setup>
import Hero from "@/components/section/Hero.vue";
</script>