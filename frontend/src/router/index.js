import { createRouter, createWebHistory } from 'vue-router'
import store from '../store'

const routes = [
  {
    path: '/',
    name: 'Home',
    component: () => import('../views/HomeView.vue'),
    meta: { title: 'ForumX - Home' },
  },
  {
    path: '/forums/:slug',
    name: 'Forum',
    component: () => import('../views/ForumView.vue'),
    props: true,
    meta: { title: 'Forum' },
  },
  {
    path: '/threads/:slug',
    name: 'Thread',
    component: () => import('../views/ThreadView.vue'),
    props: true,
    meta: { title: 'Thread' },
  },
  {
    path: '/profile/:username',
    name: 'Profile',
    component: () => import('../views/ProfileView.vue'),
    props: true,
    meta: { title: 'User Profile' },
  },
  {
    path: '/moderation',
    name: 'Moderation',
    component: () => import('../views/ModerationView.vue'),
    meta: { title: 'Moderation Panel', requiresAuth: true, requiresMod: true },
  },
  {
    path: '/search',
    name: 'Search',
    component: () => import('../views/SearchView.vue'),
    meta: { title: 'Search' },
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior(to, from, savedPosition) {
    if (to.hash) {
      return { el: to.hash, behavior: 'smooth' }
    }
    if (savedPosition) {
      return savedPosition
    }
    return { top: 0 }
  },
})

router.beforeEach((to, from, next) => {
  document.title = to.meta.title || 'ForumX'

  if (to.meta.requiresAuth && !store.getters['auth/isAuthenticated']) {
    return next({ name: 'Home', query: { login: '1', redirect: to.fullPath } })
  }

  if (to.meta.requiresMod && !store.getters['auth/isModerator']) {
    return next({ name: 'Home' })
  }

  next()
})

export default router
