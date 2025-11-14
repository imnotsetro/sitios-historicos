import { createRouter, createWebHistory } from 'vue-router'
import HomeView from '../views/HomeView.vue'
import { useAuthStore } from '@/stores/modules/auth'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'home',
      component: HomeView,
    },
    {
      path: '/about',
      name: 'about',
      // route level code-splitting
      // this generates a separate chunk (About.[hash].js) for this route
      // which is lazy-loaded when the route is visited.
      component: () => import('../views/AboutView.vue'),
    },
    {
      path: '/detail/:siteId',
      name: 'detail',
      // route level code-splitting
      // this generates a separate chunk (About.[hash].js) for this route
      // which is lazy-loaded when the route is visited.
      component: () => import('../views/SiteDetailView.vue')
    },
    {
      path: '/api',
      component: HomeView,
      children: [
        { path: 'login-error', component: () => import('../views/LoginErrorView.vue') },
        { path: 'logout', component: HomeView }
      ]
    },
    {
      path: '/sites',
      name: 'index',
      // route level code-splitting
      // this generates a separate chunk (About.[hash].js) for this route
      // which is lazy-loaded when the route is visited.
      component: () => import('../views/SiteIndexView.vue')
    },
    {
    path: '/perfil',
    name: 'profile',
    component: () => import('@/views/ProfileView.vue'), // Lazy loading
    meta: { requiresAuth: true } // Requiere autenticación
  },
  ],
})

// Guard global para proteger rutas que requieren autenticación
router.beforeEach(async (to, from, next) => {
  const authStore = useAuthStore()

  // Si la ruta requiere autenticación
  if (to.meta.requiresAuth) {
    // Si está cargando, esperar
    if (authStore.isLoading) {
      await authStore.check()
    }

    // Si no está logueado, redirigir al login
    if (!authStore.isLoggedIn) {
      next({
        name: 'login',
        query: { redirect: to.fullPath } // Guardar la ruta destino
      })
      return
    }
  }

  next()
})

export default router
