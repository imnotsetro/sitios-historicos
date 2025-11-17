<template>
  <footer class="relative border-t border-slate-200 dark:border-slate-800 bg-slate-50 dark:bg-slate-950 overflow-hidden">

    <!-- Glow diagonal -->
    <div class="pointer-events-none absolute inset-0 bg-linear-to-br from-blue-300/10 via-transparent to-purple-400/10 dark:from-blue-700/10 dark:to-purple-900/10"></div>

    <!-- Líneas tech sutiles -->
    <div class="pointer-events-none absolute inset-0 opacity-10 dark:opacity-20">
      <div class="absolute top-0 left-1/3 w-px h-full bg-linear-to-b from-blue-400/40 to-transparent dark:from-blue-600/40"></div>
      <div class="absolute top-0 left-2/3 w-px h-full bg-linear-to-b from-purple-400/40 to-transparent dark:from-purple-700/40"></div>
    </div>

    <div class="relative container px-4 py-10 md:py-12">
      <div class="max-w-4xl mx-auto text-center space-y-8">

        <!-- Encabezado -->
        <div class="space-y-1.5">
          <h3
            class="text-xl md:text-2xl font-bold tracking-tight bg-linear-to-r from-blue-600 via-indigo-600 to-purple-600 dark:from-blue-400 dark:via-indigo-400 dark:to-purple-400 bg-clip-text text-transparent"
          >
            Proyecto de gestión de Sitios históricos
          </h3>

          <p class="text-slate-600 dark:text-slate-400 text-sm font-medium">
            Proyecto de Software | UNLP 2025
          </p>
        </div>

        <!-- Separador compacto -->
        <div class="w-full max-w-sm mx-auto h-px bg-linear-to-r from-transparent via-slate-400/40 to-transparent dark:via-slate-600/40"></div>

        <!-- Equipo -->
        <div class="space-y-4">
          <p class="uppercase text-[0.65rem] tracking-[0.20em] font-semibold text-slate-500 dark:text-slate-500">
            Equipo de desarrollo
          </p>

          <!-- Desktop -->
          <div class="hidden md:flex justify-center flex-wrap gap-x-3 gap-y-1.5 text-sm text-slate-700 dark:text-slate-300">
            <span class="hover:text-blue-600 dark:hover:text-blue-400 transition-colors cursor-default">Abrego, Matías Lautaro</span>
            <span class="text-slate-400 dark:text-slate-600">•</span>

            <span class="hover:text-blue-600 dark:hover:text-blue-400 transition-colors cursor-default">Ajala, Mariela</span>
            <span class="text-slate-400 dark:text-slate-600">•</span>

            <span class="hover:text-blue-600 dark:hover:text-blue-400 transition-colors cursor-default">Buzzada, Facundo Agustín</span>
            <span class="text-slate-400 dark:text-slate-600">•</span>

            <span class="hover:text-blue-600 dark:hover:text-blue-400 transition-colors cursor-default">Girardi de Sosa, Fabrizio Lionel</span>
            <span class="text-slate-400 dark:text-slate-600">•</span>

            <span class="hover:text-blue-600 dark:hover:text-blue-400 transition-colors cursor-default">Plaquin, Leandro Ruben</span>
          </div>

          <!-- Mobile -->
          <div class="md:hidden space-y-1.5 text-sm text-slate-700 dark:text-slate-300">
            <p class="hover:text-blue-600 dark:hover:text-blue-400 transition-colors cursor-default">Abrego, Matías Lautaro</p>
            <p class="hover:text-blue-600 dark:hover:text-blue-400 transition-colors cursor-default">Ajala, Mariela</p>
            <p class="hover:text-blue-600 dark:hover:text-blue-400 transition-colors cursor-default">Buzzada, Facundo Agustín</p>
            <p class="hover:text-blue-600 dark:hover:text-blue-400 transition-colors cursor-default">Girardi de Sosa, Fabrizio Lionel</p>
            <p class="hover:text-blue-600 dark:hover:text-blue-400 transition-colors cursor-default">Plaquin, Leandro Ruben</p>
          </div>

        </div>

      </div>
    </div>
  </footer>
</template>
