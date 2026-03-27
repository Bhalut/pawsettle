<template>
  <div class="claims-list-wrapper animate-slide-up">
    <AppPageHeader
      eyebrow="Claims"
      title="Claim history"
      description="Track submission status, review progress, and final decisions in real-time."
    >
      <template #actions>
        <div class="header-actions">
          <RouterLink class="app-button app-button--secondary app-button--md" to="/app/pets">
            Browse pets
          </RouterLink>
          <RouterLink class="app-button app-button--primary app-button--md" to="/app/claims/new">
            New claim
          </RouterLink>
        </div>
      </template>
    </AppPageHeader>

    <AppInlineAlert v-if="error" tone="danger" class="animate-shake">
      {{ error }}
    </AppInlineAlert>

    <div class="claims-grid">
      <div class="main-column">
        <div class="filter-bar">
          <div class="chip-group">
            <button
              v-for="option in filterOptions"
              :key="option.value"
              type="button"
              :class="['chip', { 'chip--active': filter === option.value }]"
              @click="filter = option.value"
            >
              {{ option.label }}
            </button>
          </div>
        </div>

        <AppCard v-if="loading" class="skeleton-card">
          <AppSkeleton type="form" />
          <AppSkeleton type="card" />
        </AppCard>

        <AppEmptyState
          v-else-if="visibleClaims.length === 0"
          title="No claims found"
          description="We couldn't find any claims matching your current filter."
          action-label="Reset filters"
          @action="filter = 'all'"
        />

        <AppCard v-else flush class="table-card">
          <div class="table-shell">
            <table class="data-table">
              <thead>
                <tr>
                  <th>Claim ID</th>
                  <th>Pet / Owner</th>
                  <th>Event Date</th>
                  <th>Amount</th>
                  <th>Status</th>
                  <th>Invoice</th>
                </tr>
              </thead>
              <tbody>
                <tr
                  v-for="claim in visibleClaims"
                  :key="claim.id"
                  :class="['table-row', { 'table-row--highlight': highlightedClaimId === claim.id }]"
                >
                  <td>
                    <span class="claim-id">#{{ claim.id }}</span>
                  </td>
                  <td>
                    <div class="pet-cell">
                      <div class="pet-avatar">{{ claim.pet_name.charAt(0) }}</div>
                      <div class="pet-info">
                        <strong class="text-strong">{{ claim.pet_name }}</strong>
                        <span v-if="auth.isStaff && claim.owner_email" class="text-xs text-muted">
                          {{ claim.owner_email }}
                        </span>
                      </div>
                    </div>
                  </td>
                  <td>
                    <span class="date-text">{{ formatDate(claim.date_of_event) }}</span>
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
                  <td>
                    <a
                      v-if="claim.invoice_url"
                      :href="claim.invoice_url"
                      target="_blank"
                      rel="noreferrer"
                      class="link-button"
                    >
                      View
                    </a>
                    <span v-else class="text-muted text-xs">N/A</span>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </AppCard>
      </div>

      <aside class="side-column">
        <AppCard class="info-card">
          <div class="stack-md">
            <h3 class="side-title">Status Guide</h3>
            <p class="side-text">
              Claims move through automated validation before manual review. Approved claims are settled within 3-5 business days.
            </p>
            <div class="status-preview">
              <ClaimStatusTimeline status="PROCESSING" compact />
            </div>
            <AppBadge tone="review" class="w-full">Learning Center</AppBadge>
          </div>
        </AppCard>

        <AppCard class="cta-card">
          <div class="stack-md">
            <h3 class="side-title">New Event?</h3>
            <p class="side-text">Don't wait. Submit your medical invoice as soon as possible.</p>
            <RouterLink to="/app/claims/new" class="app-button app-button--primary app-button--sm w-full">
              Start new claim
            </RouterLink>
          </div>
        </AppCard>
      </aside>
    </div>
  </div>
</template>

<style scoped>
.claims-list-wrapper {
  display: flex;
  flex-direction: column;
  gap: var(--ps-space-8);
}

.header-actions {
  display: flex;
  gap: var(--ps-space-3);
}

.claims-grid {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 20rem;
  gap: var(--ps-space-8);
  align-items: start;
}

@media (max-width: 1024px) {
  .claims-grid {
    grid-template-columns: 1fr;
  }
}

.main-column {
  display: flex;
  flex-direction: column;
  gap: var(--ps-space-6);
}

.filter-bar {
  display: flex;
  justify-content: flex-start;
}

.table-card {
  padding: 0;
  overflow: hidden;
}

.table-shell {
  padding: var(--ps-space-6);
  overflow-x: auto;
}

.data-table {
  width: 100%;
  border-collapse: separate;
  border-spacing: 0 0.5rem;
}

.data-table th {
  text-align: left;
  padding: var(--ps-space-4);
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

.table-row--highlight td {
  background: var(--ps-color-brand-fading);
  border-color: var(--ps-color-brand-fading);
}

.claim-id {
  font-family: monospace;
  font-weight: 600;
  color: var(--ps-color-brand);
}

.pet-cell {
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
  flex-shrink: 0;
}

.pet-info {
  display: flex;
  flex-direction: column;
}

.status-cell {
  display: flex;
  flex-direction: column;
  gap: var(--ps-space-2);
}

.link-button {
  font-size: 0.875rem;
  font-weight: 700;
  color: var(--ps-color-brand);
  text-decoration: none;
  cursor: pointer;
}

.link-button:hover {
  text-decoration: underline;
}

.side-column {
  display: flex;
  flex-direction: column;
  gap: var(--ps-space-6);
}

.stack-md { display: flex; flex-direction: column; gap: var(--ps-space-4); }

.side-title {
  font-size: 1rem;
  font-weight: 700;
  color: var(--ps-color-text);
}

.side-text {
  font-size: 0.875rem;
  color: var(--ps-color-text-muted);
  line-height: 1.5;
}

.text-strong { font-weight: 600; }
.text-xs { font-size: 0.75rem; }
.text-muted { color: var(--ps-color-text-muted); }
.w-full { width: 100%; }
</style>

<script setup lang="ts">
import { computed, onMounted, ref, shallowRef } from 'vue';
import { useRoute } from 'vue-router';
import { useAuthStore } from '@/store/auth';
import { listClaimsRequest } from '@/api/claims';
import type { Claim, ClaimStatus } from '@/api/contracts';
import AppBadge from '@/shared/ui/AppBadge.vue';
import AppCard from '@/shared/ui/AppCard.vue';
import AppSkeleton from '@/shared/ui/AppSkeleton.vue';
import ClaimStatusTimeline from '@/shared/ui/ClaimStatusTimeline.vue';
import AppEmptyState from '@/shared/ui/AppEmptyState.vue';
import AppInlineAlert from '@/shared/ui/AppInlineAlert.vue';
import AppPageHeader from '@/shared/ui/AppPageHeader.vue';
import {
  formatDate,
  formatCurrency,
  claimStatusTone,
  claimStatusLabel,
} from '@/shared/utils/display';
import { usePolling } from '@/composables/usePolling';

const auth = useAuthStore();
const route = useRoute();
const claims = shallowRef<Claim[]>([]);
const loading = ref(true);
const error = ref('');
const filter = ref<'all' | ClaimStatus>('all');

const filterOptions: Array<{ label: string; value: 'all' | ClaimStatus }> = [
  { label: 'All', value: 'all' },
  { label: 'Processing', value: 'PROCESSING' },
  { label: 'In review', value: 'IN_REVIEW' },
  { label: 'Approved', value: 'APPROVED' },
  { label: 'Rejected', value: 'REJECTED' },
];

const highlightedClaimId = computed(() => {
  const queryValue = route.query.created ?? route.query.highlight;
  const value = Array.isArray(queryValue) ? queryValue[0] : queryValue;
  const id = Number(value);
  return Number.isFinite(id) && id > 0 ? id : null;
});

const visibleClaims = computed(() => {
  if (filter.value === 'all') {
    return claims.value;
  }

  return claims.value.filter((claim) => claim.status === filter.value);
});

usePolling(
  async (signal) => {
    if (!loading.value) {
      await loadClaims(false, signal);
    }
  },
  12000,
  true,
);



async function loadClaims(setLoading = true, signal?: AbortSignal) {
  if (setLoading) {
    loading.value = true;
  }
  error.value = '';

  try {
    const response = await listClaimsRequest({}, signal);
    claims.value = response.results;
  } catch (err: unknown) {
    if (!(err instanceof DOMException && err.name === 'AbortError')) {
      error.value = 'Unable to load claims right now.';
    }
  } finally {
    loading.value = false;
  }
}

onMounted(() => {
  void loadClaims();
});
</script>
