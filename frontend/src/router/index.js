import { createRouter, createWebHistory } from 'vue-router'
import DashboardView from '../views/DashboardView.vue'
import LoginView from '../views/LoginView.vue'
import BondDetailView from '../views/BondDetailView.vue'
import AdminView from '../views/AdminView.vue'
import PoolsView from '../views/PoolsView.vue'
import PoolDetailView from '../views/PoolDetailView.vue'
import { useAuthStore } from '@/stores/auth'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/dashboard',
      name: 'dashboard',
      component: DashboardView,
      meta: { requiresAuth: true }
    },
    {
      path: '/login',
      name: 'login',
      component: LoginView
    },
    {
      path: '/bond/:isin',
      name: 'bond-detail',
      component: BondDetailView,
      props: true,
      meta: { requiresAuth: true }
    },
    {
      path: '/admin',
      name: 'admin',
      component: AdminView,
      meta: { requiresAuth: true, requiresAdmin: true }
    },
    {
      path: '/pools',
      name: 'pools',
      component: PoolsView,
      meta: { requiresAuth: true }
    },
    {
      path: '/pools/:pairAddress',
      name: 'pool-detail',
      component: PoolDetailView,
      props: true,
      meta: { requiresAuth: true }
    },
    // Redirect root path to dashboard
    {
      path: '/',
      redirect: '/dashboard'
    }
  ]
})

router.beforeEach((to, from, next) => {
  const authStore = useAuthStore();
  // We need to wait for the user profile to be fetched
  if (to.meta.requiresAuth && !authStore.token) {
    return next({ name: 'login' });
  }
  
  // This check requires the user object to be loaded
  if (to.meta.requiresAdmin && (!authStore.user || !authStore.user.is_admin)) {
    // If user is not loaded yet, they will be redirected by the watcher in App.vue
    // If they are loaded and not admin, redirect
    if (authStore.user) {
        return next({ name: 'dashboard' });
    }
  }
  
  next();
});

export default router