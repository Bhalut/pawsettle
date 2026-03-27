<template>
  <div class="login-form animate-slide-up">
    <header class="login-header">
      <div class="login-logo">
        <div class="login-logo__mark">P</div>
      </div>
      <h1 class="login-title">Welcome back</h1>
      <p class="login-lead">Sign in to manage your pets, claims, and reviews.</p>
    </header>

    <form class="login-fields" @submit.prevent="submit">
      <AppTextField
        v-model="form.email"
        label="Email address"
        type="email"
        autocomplete="email"
        placeholder="name@example.com"
        required
        :error="fieldError('email')"
      />
      <AppTextField
        v-model="form.password"
        label="Password"
        type="password"
        autocomplete="current-password"
        required
        :error="fieldError('password')"
      />

      <AppInlineAlert v-if="error" tone="danger" class="animate-shake">
        {{ error }}
      </AppInlineAlert>

      <AppButton type="submit" :loading="loading" class="login-submit" size="lg">Sign in</AppButton>

      <p class="login-alt">
        Don't have an account?
        <RouterLink to="/register" class="login-link">Create one</RouterLink>
      </p>
    </form>

    <p class="login-legal">
      By signing in you agree to our Terms of Service and Privacy Policy.
    </p>
  </div>
</template>

<script setup lang="ts">
import { reactive, ref } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { useAuthStore } from '@/store/auth';
import AppButton from '@/shared/ui/AppButton.vue';
import AppInlineAlert from '@/shared/ui/AppInlineAlert.vue';
import AppTextField from '@/shared/ui/AppTextField.vue';
import { normalizeApiError } from '@/shared/utils/display';

const auth = useAuthStore();
const router = useRouter();
const route = useRoute();

const loading = ref(false);
const error = ref('');
const fieldErrors = ref<Record<string, string[]>>({});

const form = reactive({
  email: '',
  password: '',
});

function fieldError(name: string) {
  return fieldErrors.value[name]?.[0] ?? '';
}

async function submit() {
  loading.value = true;
  error.value = '';
  fieldErrors.value = {};

  try {
    await auth.login(form);
    const redirect =
      typeof route.query.redirect === 'string' ? route.query.redirect : auth.homeRoute;
    await router.push(redirect);
  } catch (exception) {
    const normalized = normalizeApiError(exception);
    error.value = normalized.message;
    fieldErrors.value = normalized.fieldErrors;
  } finally {
    loading.value = false;
  }
}
</script>

<style scoped>
.login-form {
  display: grid;
  gap: var(--ps-space-8);
}

.login-header {
  text-align: center;
  display: grid;
  gap: 0.5rem;
  justify-items: center;
}

.login-logo {
  margin-bottom: var(--ps-space-2);
}

.login-logo__mark {
  width: 3rem;
  height: 3rem;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: var(--ps-radius-lg);
  background: linear-gradient(145deg, var(--ps-color-brand), var(--ps-color-brand-strong));
  color: white;
  font-weight: 800;
  font-size: 1.25rem;
  letter-spacing: -0.04em;
  box-shadow: 0 4px 12px rgba(99, 102, 241, 0.25);
}

.login-title {
  font-size: 1.75rem;
  font-weight: 800;
  letter-spacing: -0.04em;
  color: var(--ps-color-text);
  font-family: var(--ps-font-display);
}

.login-lead {
  color: var(--ps-color-text-muted);
  font-size: 0.9375rem;
  line-height: 1.5;
  max-width: 24rem;
}

.login-fields {
  display: grid;
  gap: var(--ps-space-5);
}

.login-submit {
  width: 100%;
  margin-top: var(--ps-space-1);
}

.login-alt {
  text-align: center;
  font-size: 0.875rem;
  color: var(--ps-color-text-muted);
}

.login-link {
  color: var(--ps-color-brand);
  font-weight: 600;
  text-decoration: none;
  transition: color var(--ps-transition-fast);
}

.login-link:hover {
  color: var(--ps-color-brand-strong);
  text-decoration: underline;
}

.login-legal {
  text-align: center;
  font-size: 0.75rem;
  color: var(--ps-color-text-dim);
  line-height: 1.5;
}

.animate-shake {
  animation: ps-shake 400ms ease;
}
</style>
