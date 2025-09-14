<template>
  <NavBar v-if="auth.user" />
  <main>
    <RouterView />
  </main>
</template>

<script setup>
import { onMounted } from 'vue';
import { RouterView } from 'vue-router'
import NavBar from '@/components/NavBar.vue'
import { useAuthStore } from '@/stores/auth';

const auth = useAuthStore();

onMounted(() => {
  auth.fetchUser();
});
</script>

<style>
/* Global styles are now in src/assets/main.css */
</style>