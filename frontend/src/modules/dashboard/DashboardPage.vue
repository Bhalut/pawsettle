<template>
  <div class="dashboard-wrapper animate-slide-up">
    <AppPageHeader eyebrow="Overview" title="Dashboard" :description="pageDescription">
      <template #actions>
        <div class="header-actions">
          <RouterLink
            class="app-button app-button--secondary app-button--md"
            :to="secondaryAction.to"
          >
            {{ secondaryAction.label }}
          </RouterLink>
          <RouterLink class="app-button app-button--primary app-button--md" :to="primaryAction.to">
            {{ primaryAction.label }}
          </RouterLink>
        </div>
      </template>
    </AppPageHeader>

    <AppInlineAlert v-if="error" tone="danger" class="animate-shake">
      {{ error }}
    </AppInlineAlert>

    <div v-if="loading" class="loading-state">
      <div class="metric-grid">
        <AppCard v-for="i in 4" :key="i" class="skeleton-card">
          <AppSkeleton type="text" style="width: 60%" />
          <AppSkeleton type="text" style="width: 40%; height: 2rem; margin: 0.5rem 0" />
          <AppSkeleton type="text" style="width: 80%" />
        </AppCard>
      </div>
      <AppCard class="skeleton-table-card">
        <AppSkeleton type="card" />
      </AppCard>
    </div>

    <template v-else>
      <div class="metric-grid">
        <AppCard class="metric-card animate-pop-in" style="--ps-animation-delay: 100ms">
          <div class="metric-icon metric-icon--brand">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><path d="M8 14s1.5 2 4 2 4-2 4-2"/><line x1="9" y1="9" x2="9.01" y2="9"/><line x1="15" y1="9" x2="15.01" y2="9"/></svg>
          </div>
          <div class="metric-content">
            <span class="metric-label">{{ isStaff ? 'Registry' : 'Pets' }}</span>
            <strong class="metric-value">{{ pets.length }}</strong>
            <span class="metric-trend">{{
              isStaff ? 'Total insured pets' : 'Active profiles'
            }}</span>
          </div>
        </AppCard>

        <AppCard class="metric-card animate-pop-in" style="--ps-animation-delay: 200ms">
          <div class="metric-icon metric-icon--accent">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14 2H6a2 2 0 00-2 2v16a2 2 0 002 2h12a2 2 0 002-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="16" y1="13" x2="8" y2="13"/><line x1="16" y1="17" x2="8" y2="17"/></svg>
          </div>
          <div class="metric-content">
            <span class="metric-label">{{ isStaff ? 'Total volume' : 'Claims' }}</span>
            <strong class="metric-value">{{ claims.length }}</strong>
            <span class="metric-trend">{{
              isStaff ? 'All submissions' : 'Lifetime submissions'
            }}</span>
          </div>
        </AppCard>

        <AppCard class="metric-card animate-pop-in" style="--ps-animation-delay: 300ms">
          <div class="metric-icon metric-icon--warning">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/></svg>
          </div>
          <div class="metric-content">
            <span class="metric-label">Processing</span>
            <strong class="metric-value text-warning">{{ processingCount }}</strong>
            <span class="metric-trend">Automated validation</span>
          </div>
        </AppCard>

        <AppCard class="metric-card animate-pop-in" style="--ps-animation-delay: 400ms">
          <div class="metric-icon metric-icon--success">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/><circle cx="12" cy="12" r="3"/></svg>
          </div>
          <div class="metric-content">
            <span class="metric-label">In review</span>
            <strong class="metric-value text-success">{{ reviewCount }}</strong>
            <span class="metric-trend">Awaiting decision</span>
          </div>
        </AppCard>
      </div>

      <div class="dashboard-main-grid">
        <div class="main-content">
          <AppCard class="table-card">
            <div class="card-header">
              <div class="card-title-group">
                <h2 class="card-title">Recent activity</h2>
                <p class="card-subtitle">{{ claimsNarrative }}</p>
              </div>
              <AppBadge :tone="isStaff ? 'review' : 'brand'">
                {{ isStaff ? 'Global Feed' : 'My Claims' }}
              </AppBadge>
            </div>

            <div v-if="claims.length === 0" class="empty-state">
              <div class="empty-icon">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" width="48" height="48"><path d="M14 2H6a2 2 0 00-2 2v16a2 2 0 002 2h12a2 2 0 002-2V8z"/><polyline points="14 2 14 8 20 8"/></svg>
              </div>
              <p>No claims yet. Register a pet and submit an invoice to get started.</p>
              <RouterLink :to="primaryAction.to" class="app-button app-button--secondary app-button--sm">
                Get started
              </RouterLink>
            </div>

            <div v-else class="table-shell">
              <table class="data-table">
                <thead>
                  <tr>
                    <th>Claim ID</th>
                    <th>Pet Name</th>
                    <th>Coverage Period</th>
                    <th>Amount</th>
                    <th>Status</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="claim in recentClaims" :key="claim.id" class="table-row">
                    <td>
                      <span class="claim-id">#{{ claim.id }}</span>
                    </td>
                    <td>
                      <div class="pet-info">
                        <div class="pet-avatar">{{ claim.pet_name.charAt(0) }}</div>
                        <span class="pet-name text-strong">{{ claim.pet_name }}</span>
                      </div>
                    </td>
                    <td>
                      <span class="coverage-text">{{ coverageLabel(claim.pet_id) }}</span>
                    </td>
                    <td>
                      <span class="amount-text">{{ formatCurrency(claim.amount) }}</span>
                    </td>
                    <td>
                      <div class="status-cell">
                        <AppBadge :tone="claimStatusTone(claim.status)" size="sm">
                          {{ claimStatusLabel(claim.status) }}
                        </AppBadge>
                        <ClaimStatusTimeline
                          :status="claim.status"
                          :reviewed-at="claim.reviewed_at"
                          compact
                        />
                      </div>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </AppCard>
        </div>

        <aside class="sidebar-content">
          <AppCard class="sidebar-card sidebar-card--accent">
            <div class="card-content-compact">
              <h3 class="sidebar-title">Workflow info</h3>
              <p class="sidebar-text">
                Submissions move from automated validation to manual review before final settlement.
              </p>
              <div class="status-preview">
                <ClaimStatusTimeline status="PROCESSING" compact />
              </div>
            </div>
          </AppCard>

          <AppCard class="sidebar-card">
            <div class="card-content-compact">
              <div class="sidebar-header-row">
                <h3 class="sidebar-title">Active coverage</h3>
                <RouterLink to="/app/pets" class="link-sm">View all</RouterLink>
              </div>
              
              <div v-if="pets.length === 0" class="sidebar-empty">
                <p>Register a pet to see coverage details.</p>
              </div>
              <div v-else class="pet-min-list">
                <div v-for="pet in pets.slice(0, 3)" :key="pet.id" class="pet-min-item">
                  <div class="pet-min-info">
                    <span class="text-strong">{{ pet.name }}</span>
                    <span class="text-xs text-muted">
                      Ends {{ formatDate(pet.coverage_end) }}
                    </span>
                  </div>
                  <RouterLink
                    class="app-button app-button--secondary app-button--xs"
                    :to="`/app/claims/new?pet=${pet.id}`"
                  >
                    Claim
                  </RouterLink>
                </div>
              </div>
            </div>
          </AppCard>

          <AppCard class="sidebar-card sidebar-card--brand">
            <div class="card-content-compact">
              <h3 class="sidebar-title">{{ isStaff ? 'Support tools' : 'Quick links' }}</h3>
              <div class="action-stack">
                <RouterLink
                  class="app-button app-button--secondary app-button--sm w-full"
                  :to="secondaryAction.to"
                >
                  {{ secondaryAction.label }}
                </RouterLink>
                <RouterLink
                  class="app-button app-button--primary app-button--sm w-full"
                  :to="primaryAction.to"
                >
                  {{ primaryAction.label }}
                </RouterLink>
              </div>
            </div>
          </AppCard>
        </aside>
      </div>
    </template>
  </div>
</template>

<style scoped>
.dashboard-wrapper {
  display: flex;
  flex-direction: column;
  gap: var(--ps-space-8);
}

.header-actions {
  display: flex;
  gap: var(--ps-space-3);
}

.loading-state {
  display: flex;
  flex-direction: column;
  gap: var(--ps-space-6);
}

.skeleton-card {
  padding: var(--ps-space-6);
  display: flex;
  flex-direction: column;
  gap: var(--ps-space-2);
}

.metric-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
  gap: var(--ps-space-6);
}

.metric-card {
  display: flex;
  align-items: flex-start;
  gap: var(--ps-space-5);
  padding: var(--ps-space-6);
  transition: transform var(--ps-transition-smooth), border-color var(--ps-transition-smooth);
}

.metric-card:hover {
  transform: translateY(-4px);
  border-color: var(--ps-color-brand-fading);
}

.metric-icon {
  width: 3rem;
  height: 3rem;
  border-radius: var(--ps-radius-md);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.metric-icon svg {
  width: 1.375rem;
  height: 1.375rem;
}

.metric-icon--brand { background: var(--ps-color-brand-fading); color: var(--ps-color-brand-strong); }
.metric-icon--accent { background: rgba(99, 102, 241, 0.1); color: var(--ps-color-brand); }
.metric-icon--warning { background: rgba(245, 158, 11, 0.1); color: #d97706; }
.metric-icon--success { background: rgba(16, 185, 129, 0.1); color: var(--ps-color-success-strong); }

.metric-content {
  display: flex;
  flex-direction: column;
}

.metric-label {
  font-size: 0.875rem;
  font-weight: 600;
  color: var(--ps-color-text-muted);
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.metric-value {
  font-size: 2.25rem;
  font-weight: 800;
  color: var(--ps-color-text);
  line-height: 1.2;
}

.metric-trend {
  font-size: 0.75rem;
  font-weight: 500;
  color: var(--ps-color-text-muted);
  margin-top: 2px;
}

.dashboard-main-grid {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 22rem;
  gap: var(--ps-space-8);
  align-items: start;
}

@media (max-width: 1024px) {
  .dashboard-main-grid {
    grid-template-columns: 1fr;
  }
}

.main-content {
  display: flex;
  flex-direction: column;
  gap: var(--ps-space-6);
}

.table-card {
  padding: 0;
  overflow: hidden;
}

.card-header {
  padding: var(--ps-space-6);
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  border-bottom: 1px solid var(--ps-color-border-subtle);
}

.card-title {
  font-size: 1.25rem;
  font-weight: 700;
  color: var(--ps-color-text);
}

.card-subtitle {
  font-size: 0.875rem;
  color: var(--ps-color-text-muted);
  margin-top: 2px;
}

.empty-state {
  padding: var(--ps-space-12) var(--ps-space-6);
  text-align: center;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: var(--ps-space-4);
}

.empty-icon {
  color: var(--ps-color-text-dim);
  margin-bottom: var(--ps-space-2);
}

.table-shell {
  padding: 0 var(--ps-space-6) var(--ps-space-6);
  overflow-x: auto;
}

.data-table {
  width: 100%;
  border-collapse: separate;
  border-spacing: 0 0.5rem;
}

.data-table th {
  text-align: left;
  padding: var(--ps-space-4) var(--ps-space-4);
  font-size: 0.75rem;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: var(--ps-color-text-muted);
  font-weight: 700;
}

.table-row td {
  padding: var(--ps-space-4);
  background: rgba(255, 255, 255, 0.4);
  border-top: 1px solid var(--ps-color-border-subtle);
  border-bottom: 1px solid var(--ps-color-border-subtle);
}

.table-row td:first-child {
  border-left: 1px solid var(--ps-color-border-subtle);
  border-top-left-radius: var(--ps-radius-md);
  border-bottom-left-radius: var(--ps-radius-md);
}

.table-row td:last-child {
  border-right: 1px solid var(--ps-color-border-subtle);
  border-top-right-radius: var(--ps-radius-md);
  border-bottom-right-radius: var(--ps-radius-md);
}

.claim-id {
  font-family: monospace;
  font-weight: 600;
  color: var(--ps-color-brand);
}

.pet-info {
  display: flex;
  align-items: center;
  gap: var(--ps-space-3);
}

.pet-avatar {
  width: 2rem;
  height: 2rem;
  background: var(--ps-color-brand-fading);
  color: var(--ps-color-brand-strong);
  border-radius: var(--ps-radius-full);
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 800;
  font-size: 0.75rem;
}

.sidebar-content {
  display: flex;
  flex-direction: column;
  gap: var(--ps-space-6);
}

.sidebar-card {
  padding: var(--ps-space-5);
}

.card-content-compact {
  display: flex;
  flex-direction: column;
  gap: var(--ps-space-4);
}

.sidebar-title {
  font-size: 1rem;
  font-weight: 700;
  color: var(--ps-color-text);
}

.sidebar-text {
  font-size: 0.875rem;
  color: var(--ps-color-text-muted);
  line-height: 1.5;
}

.sidebar-header-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.link-sm {
  font-size: 0.75rem;
  font-weight: 700;
  color: var(--ps-color-brand);
  text-decoration: none;
}

.pet-min-list {
  display: flex;
  flex-direction: column;
  gap: var(--ps-space-3);
}

.pet-min-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: var(--ps-space-3);
  background: var(--ps-color-bg-subtle);
  border-radius: var(--ps-radius-md);
}

.pet-min-info {
  display: flex;
  flex-direction: column;
}

.text-xs { font-size: 0.75rem; }
.text-strong { font-weight: 600; }
.w-full { width: 100%; }

.action-stack {
  display: flex;
  flex-direction: column;
  gap: var(--ps-space-3);
}

.status-cell {
  display: flex;
  flex-direction: column;
  gap: var(--ps-space-2);
}
</style>

<script setup lang="ts">
import { computed, onMounted, ref, shallowRef } from 'vue';
import { useAuthStore } from '@/store/auth';
import { listClaimsRequest } from '@/api/claims';
import { listPetsRequest } from '@/api/pets';
import type { Claim, Pet } from '@/api/contracts';
import AppBadge from '@/shared/ui/AppBadge.vue';
import AppCard from '@/shared/ui/AppCard.vue';
import AppSkeleton from '@/shared/ui/AppSkeleton.vue';
import ClaimStatusTimeline from '@/shared/ui/ClaimStatusTimeline.vue';
import AppInlineAlert from '@/shared/ui/AppInlineAlert.vue';
import AppPageHeader from '@/shared/ui/AppPageHeader.vue';
import {
  claimStatusLabel,
  claimStatusTone,
  formatCurrency,
  formatDate,
} from '@/shared/utils/display';

const pets = shallowRef<Pet[]>([]);
const claims = shallowRef<Claim[]>([]);
const error = ref('');
const loading = ref(true);
const auth = useAuthStore();

const isStaff = computed(() => auth.isStaff);
const processingCount = computed(
  () => claims.value.filter((claim) => claim.status === 'PROCESSING').length,
);
const reviewCount = computed(
  () => claims.value.filter((claim) => claim.status === 'IN_REVIEW').length,
);
const recentClaims = computed(() => claims.value.slice(0, 5));
const pageDescription = computed(() =>
  isStaff.value
    ? 'See pending reviews, processing status, and recent claim activity.'
    : 'Your pets, active claims, and what needs attention.',
);
const claimsNarrative = computed(() =>
  isStaff.value
    ? 'Recent claims across all statuses, showing current progress and coverage details.'
    : 'Your latest claims with current status and timeline.',
);
const primaryAction = computed(() =>
  isStaff.value
    ? { label: 'Open support queue', to: '/app/support/claims' }
    : { label: 'New claim', to: '/app/claims/new' },
);
const secondaryAction = computed(() =>
  isStaff.value
    ? { label: 'View pet registry', to: '/app/pets' }
    : { label: 'Register pet', to: '/app/pets/new' },
);



function coverageLabel(petId?: number) {
  const pet = pets.value.find((entry) => entry.id === petId);
  if (!pet) {
    return 'Coverage unavailable';
  }

  return `${formatDate(pet.coverage_start)} to ${formatDate(pet.coverage_end)}`;
}

async function loadDashboard() {
  loading.value = true;
  error.value = '';

  try {
    const [petsResponse, claimsResponse] = await Promise.all([
      listPetsRequest(),
      listClaimsRequest(),
    ]);
    pets.value = petsResponse.results;
    claims.value = claimsResponse.results;
  } catch {
    error.value = 'Unable to load the dashboard right now.';
  } finally {
    loading.value = false;
  }
}

onMounted(() => {
  void loadDashboard();
});
</script>
