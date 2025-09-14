<template>
  <nav class="navbar">
    <div class="nav-container">
      <router-link to="/dashboard" class="nav-logo">BondLink</router-link>
      <div class="nav-menu">
        <router-link to="/dashboard">Dashboard</router-link>
        <router-link to="/pools">Pools</router-link>
        <router-link v-if="auth.user && auth.user.is_admin" to="/admin">Admin</router-link>
        <a href="#" @click.prevent="auth.logout" v-if="auth.user" class="logout-link">Logout</a>
      </div>
    </div>
  </nav>
</template>

<script setup>
import { useAuthStore } from '@/stores/auth';
const auth = useAuthStore();
</script>

<style scoped>
.navbar {
  background-color: var(--color-surface);
  color: var(--color-text-primary);
  padding: 0 var(--spacing-unit);
  border-bottom: 1px solid var(--color-border);
  box-shadow: var(--shadow-sm);
  height: 60px;
}
.nav-container {
  display: flex;
  justify-content: space-between;
  align-items: center;
  max-width: 1400px;
  margin: 0 auto;
  height: 100%;
}
.nav-logo {
  font-weight: 700;
  font-size: 1.5rem;
  color: var(--color-primary);
  text-decoration: none;
}
.nav-menu {
  display: flex;
  align-items: center;
  gap: calc(var(--spacing-unit) * 1.5);
}
.nav-menu a {
  color: var(--color-text-secondary);
  text-decoration: none;
  font-weight: 500;
  padding: 0.5rem 0;
  border-bottom: 2px solid transparent;
  transition: color 0.2s, border-color 0.2s;
}
.nav-menu a:hover,
.nav-menu a.router-link-exact-active {
  color: var(--color-primary);
  border-bottom-color: var(--color-primary);
}
.logout-link {
  color: var(--color-danger) !important;
}
.logout-link:hover {
  border-bottom-color: var(--color-danger) !important;
}
</style>