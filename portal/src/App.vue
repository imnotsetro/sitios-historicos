<template>
  <div class="min-h-screen bg-slate-50">
    <section class="bg-white/80 backdrop-blur-sm border-b border-indigo-100 shadow-sm">
      <div class="container mx-auto px-4 py-10">
        <div class="flex justify-between items-start mb-10">
          <p class="text-sm text-indigo-500 font-medium">Hero (opcional)</p>
          <p class="text-sm text-slate-600 font-medium">Buscador rápido</p>
        </div>

        <h1 class="text-5xl md:text-6xl font-bold text-indigo-600 mb-10">
          TÍTULO DEL PROYECTO
        </h1>

        <div class="max-w-md ml-auto">
          <div class="relative group">
            <input
              type="search"
              placeholder="Buscar..."
              class="w-full px-6 py-4 pr-14 bg-white border-2 border-slate-200 rounded-full
                     shadow-lg shadow-indigo-100/50 placeholder-slate-400
                     focus:outline-none focus:border-indigo-400 focus:shadow-xl focus:shadow-indigo-200/50
                     transition-all duration-300"
            >
            <button class="absolute right-2 top-1/2 -translate-y-1/2 p-3
                           bg-indigo-500 text-white rounded-full
                           hover:bg-indigo-600 hover:scale-105
                           transition-all duration-300 shadow-lg">
              <font-awesome-icon :icon="['fas', 'magnifying-glass']" class="w-5 h-5" />
            </button>
          </div>
        </div>
      </div>
    </section>

    <RouterView />

    <footer class="bg-slate-50 border-t border-slate-200">
      <div class="container mx-auto px-4 py-12">
        <div class="grid grid-cols-1 md:grid-cols-3 gap-10">
          <div class="space-y-4">
            <div class="h-4 bg-slate-300 rounded-full w-32 animate-pulse"></div>
            <div class="h-3 bg-slate-200 rounded-full w-24 animate-pulse [animation-delay:200ms]"></div>
            <div class="h-3 bg-slate-200 rounded-full w-28 animate-pulse [animation-delay:400ms]"></div>
          </div>
          <div class="space-y-4">
            <div class="h-4 bg-slate-300 rounded-full w-24 animate-pulse"></div>
            <div class="h-3 bg-slate-200 rounded-full w-20 animate-pulse [animation-delay:200ms]"></div>
          </div>
          <div class="space-y-4">
            <div class="h-4 bg-slate-300 rounded-full w-full animate-pulse"></div>
            <div class="h-3 bg-slate-200 rounded-full w-full animate-pulse [animation-delay:200ms]"></div>
          </div>
        </div>
      </div>
    </footer>
  </div>
</template>