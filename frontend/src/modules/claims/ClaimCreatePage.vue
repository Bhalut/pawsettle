<template>
  <div class="create-claim-wrapper animate-slide-up">
    <div class="create-grid">
      <div class="main-column">
        <AppCard class="form-card">
          <div class="stack-lg">
            <header class="form-header">
              <div class="eyebrow-wrapper">
                <span class="eyebrow">Claims</span>
              </div>
              <h1 class="page-title">Submit a <span class="text-brand">medical invoice</span></h1>
              <p class="lead"> Ensure all details match your invoice for immediate automated processing.</p>
            </header>

            <div v-if="loading" class="stack-md">
              <AppSkeleton type="form" />
              <div class="split">
                <AppSkeleton type="form" />
                <AppSkeleton type="form" />
              </div>
              <AppSkeleton type="form" />
              <AppSkeleton type="card" />
            </div>

            <AppEmptyState
              v-else-if="pets.length === 0"
              title="No pets found"
              description="You need to register a pet before submitting a claim."
              action-label="Register pet"
              action-to="/app/pets/new"
            />

            <form v-else class="stack-md" @submit.prevent="submit">
              <div class="form-section">
                <h3 class="section-title">Pet Selection</h3>
                <AppSelectField
                  v-model="form.pet"
                  label="Covered pet"
                  :options="petOptions"
                  placeholder="Select a pet"
                  required
                  :error="fieldError('pet')"
                />

                <div v-if="selectedPet" class="pet-preview animate-pop-in">
                  <div class="pet-badge-row">
                    <AppBadge tone="brand" size="sm">{{ selectedPet.name }} coverage active</AppBadge>
                  </div>
                  <p class="text-xs text-muted">
                    Coverage period: {{ formatDate(selectedPet.coverage_start) }} to
                    {{ formatDate(selectedPet.coverage_end) }}
                  </p>
                </div>
              </div>

              <div class="form-section">
                <h3 class="section-title">Invoice Details</h3>
                <div class="split">
                  <AppTextField
                    v-model="form.date_of_event"
                    label="Date of event"
                    type="date"
                    required
                    :error="fieldError('date_of_event')"
                  />
                  <AppTextField
                    v-model="form.invoice_date"
                    label="Invoice date"
                    type="date"
                    required
                    :error="fieldError('invoice_date')"
                  />
                </div>

                <AppTextField
                  v-model="form.amount"
                  label="Total amount"
                  type="number"
                  step="0.01"
                  min="0.01"
                  placeholder="0.00"
                  required
                  :error="fieldError('amount')"
                />
              </div>

              <div class="form-section">
                <h3 class="section-title">Document Upload</h3>
                <AppDropzone
                  :model-value="invoiceFile"
                  :file-name="invoiceFile?.name"
                  accept=".pdf,image/*"
                  help-text="Accepted: PDF, JPG, PNG. Max 10 MB."
                  :error="fieldError('invoice')"
                  :disabled="submitting"
                  @update:modelValue="setInvoiceFile"
                />
              </div>

              <AppInlineAlert v-if="error" tone="danger" class="animate-shake">
                {{ error }}
              </AppInlineAlert>

              <div class="form-actions">
                <AppButton type="submit" :loading="submitting" size="lg">Submit claim</AppButton>
                <RouterLink class="app-button app-button--secondary app-button--lg" to="/app/claims">
                  Cancel
                </RouterLink>
              </div>
            </form>
          </div>
        </AppCard>
      </div>

      <aside class="side-column">
        <AppCard class="timeline-card animate-pop-in">
          <div class="card-content-compact">
            <h3 class="side-title">Submission Flow</h3>
            <p class="side-text">
              Your invoice will undergo automated visual validation before moving to manual support review.
            </p>
            <div class="status-preview">
              <ClaimStatusTimeline status="PROCESSING" compact />
            </div>
            <div class="info-note">
              <svg class="info-note-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" width="16" height="16"><circle cx="12" cy="12" r="10"/><line x1="12" y1="16" x2="12" y2="12"/><line x1="12" y1="8" x2="12.01" y2="8"/></svg>
              <span class="text-xs">Processing usually takes less than 60 seconds.</span>
            </div>
          </div>
        </AppCard>

        <AppCard class="info-card">
          <div class="card-content-compact">
            <h4 class="info-title">Review Policy</h4>
            <p class="info-text">
              Claims for events outside the coverage window or missing valid tax info will be automatically rejected.
            </p>
          </div>
        </AppCard>
      </aside>
    </div>
  </div>
</template>

<style scoped>
.create-claim-wrapper {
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
  display: flex; flex-direction: column; gap: var(--ps-space-2);
}

.eyebrow-wrapper {
  padding: 0.25rem 0.75rem;
  background: var(--ps-color-brand-fading);
  border-radius: var(--ps-radius-full);
  display: inline-flex; width: fit-content;
  margin-bottom: var(--ps-space-2);
}

.eyebrow {
  color: var(--ps-color-brand-strong);
  text-transform: uppercase;
  letter-spacing: 0.1em; font-size: 0.75rem; font-weight: 800;
}

.page-title {
  font-size: 2.25rem; font-weight: 800; letter-spacing: -0.04em; color: var(--ps-color-text);
}

.text-brand { color: var(--ps-color-brand); }

.lead {
  color: var(--ps-color-text-muted); font-size: 1.125rem; max-width: 32rem;
}

.form-section {
  display: flex; flex-direction: column; gap: var(--ps-space-4);
}

.section-title {
  font-size: 0.875rem; font-weight: 700; text-transform: uppercase;
  letter-spacing: 0.05em; color: var(--ps-color-text-muted);
  border-bottom: 1px solid var(--ps-color-border-subtle);
  padding-bottom: var(--ps-space-2);
}

.pet-preview {
  padding: var(--ps-space-3) var(--ps-space-4);
  background: var(--ps-color-bg-subtle);
  border-radius: var(--ps-radius-md);
  display: grid; gap: 0.25rem;
}

.split {
  display: grid; grid-template-columns: 1fr 1fr; gap: var(--ps-space-4);
}

.form-actions {
  display: flex; gap: var(--ps-space-4); margin-top: var(--ps-space-4);
}

.side-column {
  display: flex; flex-direction: column; gap: var(--ps-space-6);
}

.card-content-compact {
  display: flex; flex-direction: column; gap: var(--ps-space-4);
}

.side-title {
  font-size: 1rem; font-weight: 700; color: var(--ps-color-text);
}

.side-text {
  font-size: 0.875rem; color: var(--ps-color-text-muted); line-height: 1.5;
}

.info-note {
  display: flex; align-items: flex-start; gap: 0.5rem;
  padding: 0.75rem; background: rgba(99, 102, 241, 0.05);
  border-radius: var(--ps-radius-sm);
}

.info-note-icon {
  flex-shrink: 0;
  color: var(--ps-color-brand);
  margin-top: 1px;
}

.info-card {
  padding: var(--ps-space-5);
}

.info-title {
  font-size: 0.875rem; font-weight: 700; margin-bottom: 0.25rem;
}

.info-text {
  font-size: 0.8125rem; color: var(--ps-color-text-muted); line-height: 1.4;
}

.text-xs { font-size: 0.75rem; }
.text-muted { color: var(--ps-color-text-muted); }
.animate-shake { animation: ps-shake 400ms ease; }
</style>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue';
import { useRoute } from 'vue-router';
import { listPetsRequest } from '@/api/pets';
import type { Pet } from '@/api/contracts';
import { useClaimSubmission } from './useClaimSubmission';
import AppBadge from '@/shared/ui/AppBadge.vue';
import AppButton from '../../shared/ui/AppButton.vue';
import AppCard from '../../shared/ui/AppCard.vue';
import ClaimStatusTimeline from '../../shared/ui/ClaimStatusTimeline.vue';
import AppEmptyState from '../../shared/ui/AppEmptyState.vue';
import AppDropzone from '../../shared/ui/AppDropzone.vue';
import AppSkeleton from '../../shared/ui/AppSkeleton.vue';
import AppInlineAlert from '../../shared/ui/AppInlineAlert.vue';
import AppSelectField from '../../shared/ui/AppSelectField.vue';
import AppTextField from '../../shared/ui/AppTextField.vue';
import { formatDate } from '@/shared/utils/display';

const route = useRoute();
const pets = ref<Pet[]>([]);
const loading = ref(true);

const { form, invoiceFile, submitting, error, fieldError, setInvoiceFile, submit } =
  useClaimSubmission();

const petOptions = computed(() =>
  pets.value.map((pet) => ({ label: `${pet.name} (${pet.species})`, value: String(pet.id) })),
);
const selectedPet = computed(() => pets.value.find((pet) => String(pet.id) === form.pet) ?? null);

async function loadPets() {
  loading.value = true;
  try {
    const response = await listPetsRequest();
    pets.value = response.results;
    const routePet =
      typeof route.query.pet === 'string'
        ? route.query.pet
        : typeof route.query.pet_id === 'string'
          ? route.query.pet_id
          : '';
    form.pet = routePet || (pets.value[0] ? String(pets.value[0].id) : '');
  } catch {
    error.value = 'Unable to load pets right now.';
  } finally {
    loading.value = false;
  }
}

onMounted(() => {
  void loadPets();
});
</script>
