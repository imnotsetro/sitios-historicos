import { createRouter, createWebHistory } from 'vue-router'
import HomeView from '../views/HomeView.vue'
import { useAuthStore } from '@/stores/modules/auth'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  // Scroll al inicio en cada navegación
  scrollBehavior(to, from, savedPosition) {
    if (savedPosition) {
      return savedPosition
    } else {
      return { top: 0 }
    }
  },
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
    path: '/profile',
    name: 'profile',
    component: () => import('@/views/ProfileInfoView.vue'), // Lazy loading
    meta: { requiresAuth: true } // Requiere autenticación
  },
  {
    path: '/profile/reviews',
    name: 'profile-reviews',
    component: () => import('@/views/ProfileReviewsView.vue'),
    meta: { requiresAuth: true }
  },
    {
    path: '/profile/favorites',
    name: 'profile-favorites',
    component: () => import('@/views/ProfileFavoritesView.vue'),
    meta: { requiresAuth: true }
  }
  ],
})

// Guard global para proteger rutas que requieren autenticación
router.beforeEach(async (to, from, next) => {
  const authStore = useAuthStore()

  // Si la ruta requiere autenticación
  if (to.meta.requiresAuth) {
    // Si está cargando, esperar
    if (authStore.isLoading || authStore.user === undefined) {
      await authStore.check()
    }

    // Si no está logueado DESPUÉS de la verificación,, redirigir al home
    if (!authStore.isLoggedIn) {
      next({
        name: 'home',
        query: {redirect: to.fullPath} // Guardar la ruta destino
      })
      return
    }
  }
  // Permite la navegación si la ruta no requiere auth o si está logueado
  next()
})

export default router
