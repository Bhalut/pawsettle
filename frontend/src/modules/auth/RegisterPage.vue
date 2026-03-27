<template>
  <div class="register-wrapper animate-slide-up">
    <header class="register-header">
      <div class="register-logo">
        <div class="register-logo__mark">P</div>
      </div>
      <h1 class="register-title">Create your account</h1>
      <p class="register-lead">
        Get started with Pawsettle to manage pet coverage and track reimbursement claims.
      </p>
    </header>

    <form class="register-fields" @submit.prevent="submit">
      <div class="split">
        <AppTextField
          v-model="form.first_name"
          label="First name"
          autocomplete="given-name"
          placeholder="Alex"
        />
        <AppTextField
          v-model="form.last_name"
          label="Last name"
          autocomplete="family-name"
          placeholder="Rivera"
        />
      </div>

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
        autocomplete="new-password"
        required
        :error="fieldError('password')"
      />

      <AppInlineAlert v-if="error" tone="danger" class="animate-shake">
        {{ error }}
      </AppInlineAlert>

      <AppButton type="submit" :loading="loading" class="register-submit" size="lg">Create account</AppButton>

      <p class="register-footer">
        Already have an account?
        <RouterLink class="register-link" to="/login">Sign in</RouterLink>
      </p>
    </form>
  </div>
</template>

<script setup lang="ts">
import { reactive, ref } from 'vue';
import { useRouter } from 'vue-router';
import { useAuthStore } from '@/store/auth';
import AppButton from '@/shared/ui/AppButton.vue';
import AppInlineAlert from '@/shared/ui/AppInlineAlert.vue';
import AppTextField from '@/shared/ui/AppTextField.vue';
import { normalizeApiError } from '@/shared/utils/display';

const auth = useAuthStore();
const router = useRouter();

const loading = ref(false);
const error = ref('');
const fieldErrors = ref<Record<string, string[]>>({});

const form = reactive({
  email: '',
  password: '',
  first_name: '',
  last_name: '',
});

function fieldError(name: string) {
  return fieldErrors.value[name]?.[0] ?? '';
}

async function submit() {
  loading.value = true;
  error.value = '';
  fieldErrors.value = {};

  try {
    await auth.register(form);
    await router.push('/login');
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
.register-wrapper {
  display: grid;
  gap: var(--ps-space-8);
}

.register-header {
  text-align: center;
  display: grid;
  gap: 0.5rem;
  justify-items: center;
}

.register-logo {
  margin-bottom: var(--ps-space-2);
}

.register-logo__mark {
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

.register-title {
  font-family: var(--ps-font-display);
  font-size: 1.75rem;
  font-weight: 800;
  letter-spacing: -0.04em;
  color: var(--ps-color-text);
}

.register-lead {
  color: var(--ps-color-text-muted);
  font-size: 0.9375rem;
  max-width: 26rem;
  line-height: 1.5;
}

.register-fields {
  display: grid;
  gap: var(--ps-space-5);
}

.split {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: var(--ps-space-4);
}

.register-submit {
  width: 100%;
  margin-top: var(--ps-space-1);
}

.register-footer {
  text-align: center;
  font-size: 0.875rem;
  color: var(--ps-color-text-muted);
}

.register-link {
  color: var(--ps-color-brand);
  font-weight: 600;
  text-decoration: none;
  transition: color var(--ps-transition-fast);
}

.register-link:hover {
  color: var(--ps-color-brand-strong);
  text-decoration: underline;
}

.animate-shake {
  animation: ps-shake 400ms ease;
}
</style>
