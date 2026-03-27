<template>
  <div class="create-pet-wrapper animate-slide-up">
    <div class="create-grid">
      <div class="main-column">
        <AppCard class="form-card">
          <div class="stack-lg">
            <header class="form-header">
              <div class="eyebrow-wrapper">
                <span class="eyebrow">Registry</span>
              </div>
              <h1 class="page-title">Register a <span class="text-brand">new pet</span></h1>
              <p class="lead">Coverage begins on the selected start date and remains active for 365 days.</p>
            </header>

            <form class="stack-md" @submit.prevent="submit">
              <div class="form-section">
                <h3 class="section-title">Basic Information</h3>
                <div class="field-group">
                  <AppTextField
                    v-model="form.name"
                    label="Pet name"
                    placeholder="e.g. Milo or Luna"
                    required
                    :error="fieldError('name')"
                  />

                  <AppSelectField
                    v-model="form.species"
                    label="Species"
                    :options="speciesOptions"
                    required
                    :error="fieldError('species')"
                  />
                </div>
              </div>

              <div class="form-section">
                <h3 class="section-title">Dates</h3>
                <div class="split">
                  <AppTextField
                    v-model="form.birth_date"
                    label="Birth date"
                    type="date"
                    required
                    :error="fieldError('birth_date')"
                  />
                  <AppTextField
                    v-model="form.coverage_start"
                    label="Policy start"
                    type="date"
                    required
                    :error="fieldError('coverage_start')"
                  />
                </div>
              </div>

              <AppInlineAlert v-if="error" tone="danger" class="animate-shake">
                {{ error }}
              </AppInlineAlert>

              <div class="form-actions">
                <AppButton type="submit" :loading="loading" size="lg">Complete registration</AppButton>
                <RouterLink class="app-button app-button--secondary app-button--lg" to="/app/pets">
                  Cancel
                </RouterLink>
              </div>
            </form>
          </div>
        </AppCard>
      </div>

      <aside class="side-column">
        <AppCard class="preview-card animate-pop-in">
          <div class="preview-content">
            <div class="preview-header">
              <div class="preview-icon">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" width="20" height="20"><rect x="3" y="4" width="18" height="18" rx="2" ry="2"/><line x1="16" y1="2" x2="16" y2="6"/><line x1="8" y1="2" x2="8" y2="6"/><line x1="3" y1="10" x2="21" y2="10"/></svg>
              </div>
              <h2 class="preview-title">Coverage preview</h2>
            </div>
            <p class="preview-text">
              The policy period will be calculated automatically based on your start date.
            </p>
            <div class="preview-badge-wrapper">
              <AppBadge tone="brand" size="lg" class="preview-badge">{{ coveragePreview }}</AppBadge>
            </div>
            <div class="preview-footer">
              <p class="text-xs text-muted">
                * Coverage is subject to automated validation against local pet registries.
              </p>
            </div>
          </div>
        </AppCard>

        <AppCard class="info-card">
          <div class="info-content">
            <h4 class="info-title">Why we need this</h4>
            <p class="info-text">
              Accurate birth date and name info ensures your pet's records align with clinical data during claim processing.
            </p>
          </div>
        </AppCard>
      </aside>
    </div>
  </div>
</template>

<style scoped>
.create-pet-wrapper {
  max-width: 1200px;
  margin: 0 auto;
}

.create-grid {
  display: grid;
  grid-template-columns: 1fr 20rem;
  gap: var(--ps-space-8);
  align-items: start;
}

@media (max-width: 960px) {
  .create-grid {
    grid-template-columns: 1fr;
  }
}

.main-column {
  display: flex;
  flex-direction: column;
}

.form-card {
  padding: var(--ps-space-8);
}

.stack-lg { display: flex; flex-direction: column; gap: var(--ps-space-8); }
.stack-md { display: flex; flex-direction: column; gap: var(--ps-space-6); }

.form-header {
  display: flex;
  flex-direction: column;
  gap: var(--ps-space-2);
}

.eyebrow-wrapper {
  padding: 0.25rem 0.75rem;
  background: var(--ps-color-brand-fading);
  border-radius: var(--ps-radius-full);
  display: inline-flex;
  width: fit-content;
  margin-bottom: var(--ps-space-2);
}

.eyebrow {
  color: var(--ps-color-brand-strong);
  text-transform: uppercase;
  letter-spacing: 0.1em;
  font-size: 0.75rem;
  font-weight: 800;
}

.page-title {
  font-size: 2.25rem;
  font-weight: 800;
  letter-spacing: -0.04em;
  color: var(--ps-color-text);
}

.text-brand { color: var(--ps-color-brand); }

.lead {
  color: var(--ps-color-text-muted);
  font-size: 1.125rem;
  max-width: 32rem;
}

.form-section {
  display: flex;
  flex-direction: column;
  gap: var(--ps-space-4);
}

.section-title {
  font-size: 0.875rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: var(--ps-color-text-muted);
  border-bottom: 1px solid var(--ps-color-border-subtle);
  padding-bottom: var(--ps-space-2);
}

.field-group {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: var(--ps-space-4);
}

.split {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: var(--ps-space-4);
}

.form-actions {
  display: flex;
  gap: var(--ps-space-4);
  margin-top: var(--ps-space-4);
}

.preview-card {
  padding: var(--ps-space-6);
  border: 1px solid var(--ps-color-brand-fading);
  background: linear-gradient(135deg, rgba(99, 102, 241, 0.05) 0%, rgba(255, 255, 255, 0.75) 100%);
}

.preview-header {
  display: flex;
  align-items: center;
  gap: var(--ps-space-3);
  margin-bottom: var(--ps-space-4);
}

.preview-icon {
  color: var(--ps-color-brand-strong);
  display: flex;
  align-items: center;
}

.preview-title {
  font-size: 1.125rem;
  font-weight: 700;
  color: var(--ps-color-brand-strong);
}

.preview-text {
  font-size: 0.875rem;
  color: var(--ps-color-text-muted);
  line-height: 1.5;
  margin-bottom: var(--ps-space-4);
}

.preview-badge-wrapper {
  margin-bottom: var(--ps-space-6);
}

.preview-badge {
  width: 100%;
  display: block;
  text-align: center;
  padding: var(--ps-space-3);
}

.info-card {
  padding: var(--ps-space-5);
  margin-top: var(--ps-space-6);
}

.info-title {
  font-size: 0.875rem;
  font-weight: 700;
  color: var(--ps-color-text);
  margin-bottom: 0.25rem;
}

.info-text {
  font-size: 0.8125rem;
  color: var(--ps-color-text-muted);
  line-height: 1.4;
}

.text-xs { font-size: 0.75rem; }
.text-muted { color: var(--ps-color-text-muted); }

.animate-shake {
  animation: ps-shake 400ms ease;
}
</style>

<script setup lang="ts">
import { computed, reactive, ref } from 'vue';
import { useRouter } from 'vue-router';
import { createPetRequest } from '@/api/pets';
import type { PetSpecies } from '@/api/contracts';
import AppBadge from '@/shared/ui/AppBadge.vue';
import AppButton from '@/shared/ui/AppButton.vue';
import AppCard from '@/shared/ui/AppCard.vue';
import AppInlineAlert from '@/shared/ui/AppInlineAlert.vue';
import AppSelectField from '@/shared/ui/AppSelectField.vue';
import AppTextField from '@/shared/ui/AppTextField.vue';
import {
  addDaysToDateString,
  formatDate,
  normalizeApiError,
  todayIsoDate,
} from '@/shared/utils/display';

const router = useRouter();
const loading = ref(false);
const error = ref('');
const fieldErrors = ref<Record<string, string[]>>({});

const form = reactive<{
  name: string;
  species: PetSpecies;
  birth_date: string;
  coverage_start: string;
}>({
  name: '',
  species: 'DOG',
  birth_date: '',
  coverage_start: todayIsoDate(),
});

const speciesOptions = [
  { label: 'Dog', value: 'DOG' },
  { label: 'Cat', value: 'CAT' },
  { label: 'Other', value: 'OTHER' },
];

const coveragePreview = computed(() => {
  if (!form.coverage_start) {
    return 'Select a coverage start date';
  }

  const coverageEnd = addDaysToDateString(form.coverage_start, 364);
  return `${formatDate(form.coverage_start)} to ${formatDate(coverageEnd)}`;
});

function fieldError(name: string) {
  return fieldErrors.value[name]?.[0] ?? '';
}

async function submit() {
  loading.value = true;
  error.value = '';
  fieldErrors.value = {};

  try {
    await createPetRequest(form);
    await router.push('/app/pets');
  } catch (exception) {
    const normalized = normalizeApiError(exception);
    error.value = normalized.message;
    fieldErrors.value = normalized.fieldErrors;
  } finally {
    loading.value = false;
  }
}
</script>
