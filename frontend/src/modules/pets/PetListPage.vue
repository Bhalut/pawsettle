<template>
  <div class="pet-list-wrapper animate-slide-up">
    <AppPageHeader
      eyebrow="Registry"
      title="Pets"
      description="Manage your registered pets and their active coverage periods."
    >
      <template #actions>
        <RouterLink class="app-button app-button--primary app-button--md" to="/app/pets/new">
          Register pet
        </RouterLink>
      </template>
    </AppPageHeader>

    <AppInlineAlert v-if="error" tone="danger" class="animate-shake">
      {{ error }}
    </AppInlineAlert>

    <div v-if="loading" class="pet-grid-premium">
      <AppCard v-for="i in 3" :key="i" class="pet-card-skeleton">
        <AppSkeleton type="card" />
      </AppCard>
    </div>

    <AppEmptyState
      v-else-if="pets.length === 0"
      title="No pets registered"
      description="Register your first pet to activate their coverage and start submitting claims."
      action-label="Register pet"
      action-to="/app/pets/new"
    />

    <div v-else class="pet-grid-premium">
      <div v-for="pet in pets" :key="pet.id" class="pet-card-glass animate-pop-in">
        <div class="pet-card-header">
          <div class="pet-avatar-large">
            {{ pet.name.charAt(0) }}
          </div>
          <div class="pet-header-info">
            <h3 class="pet-name-title">{{ pet.name }}</h3>
            <span class="pet-species-tag">{{ speciesLabel(pet.species) }}</span>
          </div>
          <AppBadge tone="brand" size="sm">ID #{{ pet.id }}</AppBadge>
        </div>

        <div class="pet-card-body">
          <div class="coverage-bar-container">
            <div class="coverage-bar-label">
              <span>Coverage Period</span>
              <span class="coverage-status-tag">Active</span>
            </div>
            <div class="coverage-progress-track">
              <div class="coverage-progress-fill"></div>
            </div>
            <div class="coverage-dates">
              <span class="date-item">
                <span class="label">Start</span>
                <span class="value">{{ formatDate(pet.coverage_start) }}</span>
              </span>
              <span class="date-item">
                <span class="label">Renewal</span>
                <span class="value">{{ formatDate(pet.coverage_end) }}</span>
              </span>
            </div>
          </div>

          <div class="pet-meta-grid">
            <div class="meta-item">
              <span class="meta-label">Birth Date</span>
              <span class="meta-value">{{ formatDate(pet.birth_date) }}</span>
            </div>
            <div v-if="auth.isStaff && pet.owner_email" class="meta-item">
              <span class="meta-label">Owner</span>
              <span class="meta-value text-ellipsis">{{ pet.owner_email }}</span>
            </div>
          </div>
        </div>

        <div class="pet-card-footer">
          <RouterLink
            class="app-button app-button--secondary app-button--md w-full"
            :to="`/app/claims/new?pet=${pet.id}`"
          >
            Submit claim
          </RouterLink>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { onMounted, ref, shallowRef } from 'vue';
import { useAuthStore } from '@/store/auth';
import { listPetsRequest } from '@/api/pets';
import type { Pet } from '@/api/contracts';
import AppBadge from '@/shared/ui/AppBadge.vue';
import AppCard from '@/shared/ui/AppCard.vue';
import AppSkeleton from '@/shared/ui/AppSkeleton.vue';
import AppEmptyState from '@/shared/ui/AppEmptyState.vue';
import AppInlineAlert from '@/shared/ui/AppInlineAlert.vue';
import AppPageHeader from '@/shared/ui/AppPageHeader.vue';
import { formatDate, speciesLabel } from '@/shared/utils/display';

const auth = useAuthStore();
const pets = shallowRef<Pet[]>([]);
const loading = ref(true);
const error = ref('');

async function loadPets() {
  loading.value = true;
  error.value = '';

  try {
    const response = await listPetsRequest();
    pets.value = response.results;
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

<style scoped src="./PetListPage.vue.css"></style>
