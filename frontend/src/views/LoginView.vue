<template>
  <div class="login-view">
    <div class="login-container">
      <form @submit.prevent="handleLogin" class="login-form card">
        <h2>Login to BondLink</h2>
        
        <div v-if="errorMessage" class="error-message">
          {{ errorMessage }}
        </div>
        
        <div class="form-group">
          <label for="email">Email</label>
          <input type="email" id="email" v-model="email" required autocomplete="email" placeholder="you@example.com" />
        </div>
        
        <div class="form-group">
          <label for="password">Password</label>
          <input type="password" id="password" v-model="password" required autocomplete="current-password" placeholder="••••••••" />
        </div>

        <button type="submit" :disabled="isLoading" class="login-button">
          {{ isLoading ? 'Logging in...' : 'Login' }}
        </button>
      </form>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue';
import { useRouter } from 'vue-router';
import { useAuthStore } from '@/stores/auth';

const email = ref('');
const password = ref('');
const errorMessage = ref('');
const isLoading = ref(false);
const authStore = useAuthStore();
const router = useRouter();

const handleLogin = async () => {
  isLoading.value = true;
  errorMessage.value = '';
  try {
    await authStore.login({
      username: email.value,
      password: password.value,
    });
    router.push('/dashboard'); 
  } catch (error) {
    if (error.response && error.response.status === 401) {
      errorMessage.value = 'Incorrect email or password.';
    } else {
      errorMessage.value = 'An unexpected error occurred. Please try again.';
    }
  } finally {
    isLoading.value = false;
  }
};
</script>

<style scoped>
.login-view {
  display: flex;
  justify-content: center;
  align-items: center;
  width: 100%;
  flex-grow: 1;
}
.login-container {
  width: 100%;
  max-width: 450px;
}
.login-form {
  padding: calc(var(--spacing-unit) * 2);
  box-shadow: var(--shadow-md);
}
h2 {
  text-align: center;
  color: var(--color-primary);
}
.error-message {
  color: var(--color-danger);
  background-color: #FFEBEE;
  border: 1px solid var(--color-danger);
  padding: var(--spacing-unit);
  border-radius: var(--border-radius);
  margin-bottom: var(--spacing-unit);
  text-align: center;
}
.login-button {
  width: 100%;
  margin-top: var(--spacing-unit);
}
</style>