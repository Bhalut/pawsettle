<template>
  <div class="support-queue-wrapper animate-slide-up">
    <AppPageHeader
      eyebrow="Internal Support"
      title="Review Queue"
      description="Process medical claims with precision. Use keyboard shortcuts (A/R) for high-efficiency reviews."
    >
      <template #actions>
        <div class="header-actions">
          <RouterLink class="app-button app-button--secondary app-button--md" to="/app/pets">
            Pet Registry
          </RouterLink>
        </div>
      </template>
    </AppPageHeader>

    <AppInlineAlert v-if="error" tone="danger" class="animate-shake">
      {{ error }}
    </AppInlineAlert>

    <div v-if="loading && claims.length === 0" class="skeleton-grid">
      <AppSkeleton type="card" v-for="i in 3" :key="i" />
    </div>

    <template v-else>
      <div class="stats-overview">
        <div class="metric-card-glass">
          <span class="metric-label">Review Queue</span>
          <strong class="metric-value">{{ reviewQueue.length }}</strong>
          <div class="metric-badge">Needs Action</div>
        </div>
        <div class="metric-card-glass">
          <span class="metric-label">Processing</span>
          <strong class="metric-value">{{ processingQueue.length }}</strong>
          <div class="metric-badge metric-badge--neutral">Automated</div>
        </div>
        <div class="metric-card-glass">
          <span class="metric-label">Closed</span>
          <strong class="metric-value">{{ closedQueue.length }}</strong>
          <div class="metric-badge metric-badge--success">Completed</div>
        </div>
        <div class="metric-card-glass metric-card-glass--active" v-if="selectedClaim">
          <span class="metric-label">Selected Claim</span>
          <strong class="metric-value">#{{ selectedClaim.id }}</strong>
          <div class="metric-badge metric-badge--brand">{{ claimStatusLabel(selectedClaim.status) }}</div>
        </div>
      </div>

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

      <div class="support-grid">
        <div class="queue-column">
          <AppEmptyState
            v-if="visibleClaims.length === 0"
            title="Queue Empty"
            description="No claims currently match your filter criteria."
            action-label="Refresh Queue"
            @action="loadClaims"
          />

          <div
            v-for="claim in visibleClaims"
            :key="claim.id"
            :class="['claim-card-tile', { 'claim-card-tile--selected': selectedClaimId === claim.id }]"
            @click="selectedClaimId = claim.id"
          >
            <div class="tile-header">
              <span class="claim-id-tag">#{{ claim.id }}</span>
              <AppBadge :tone="claimStatusTone(claim.status)" size="sm">
                {{ claimStatusLabel(claim.status) }}
              </AppBadge>
            </div>
            
            <div class="tile-content">
              <div class="pet-info-row">
                <div class="mini-avatar">{{ claim.pet_name.charAt(0) }}</div>
                <strong class="pet-name">{{ claim.pet_name }}</strong>
              </div>
              <div class="claim-meta">
                <span class="amount">{{ formatCurrency(claim.amount) }}</span>
                <span class="dot">·</span>
                <span class="date">{{ formatDateTime(claim.created_at) }}</span>
              </div>
            </div>

            <div class="tile-footer">
              <span class="text-xs text-muted">Invoice: {{ formatDate(claim.invoice_date) }}</span>
            </div>
          </div>
        </div>

        <!-- Detail Column -->
        <div class="detail-column">
          <AppCard v-if="selectedClaim" class="review-panel animate-pop-in">
            <div class="panel-stack">
              <header class="panel-header">
                <div class="stack-xs">
                  <h2 class="panel-title">Review Details</h2>
                  <p class="text-xs text-muted">Claim ID: #{{ selectedClaim.id }}</p>
                </div>
                <AppBadge :tone="claimStatusTone(selectedClaim.status)">
                  {{ claimStatusLabel(selectedClaim.status) }}
                </AppBadge>
              </header>

              <div class="timeline-container">
                <ClaimStatusTimeline
                  :status="selectedClaim.status"
                  :reviewed-at="selectedClaim.reviewed_at"
                  compact
                />
              </div>

              <div class="data-grid-premium">
                <div class="data-item">
                  <span class="data-label">Pet Name</span>
                  <span class="data-value">{{ selectedClaim.pet_name }}</span>
                </div>
                <div class="data-item">
                  <span class="data-label">Owner</span>
                  <span class="data-value text-ellipsis">{{ selectedClaim.owner_email || 'N/A' }}</span>
                </div>
                <div class="data-item">
                  <span class="data-label">Event Date</span>
                  <span class="data-value">{{ formatDate(selectedClaim.date_of_event) }}</span>
                </div>
                <div class="data-item">
                  <span class="data-label">Invoice Date</span>
                  <span class="data-value">{{ formatDate(selectedClaim.invoice_date) }}</span>
                </div>
                <div class="data-item col-span-2">
                  <span class="data-label">Claim Amount</span>
                  <span class="data-value text-lg text-brand">{{ formatCurrency(selectedClaim.amount) }}</span>
                </div>
              </div>

              <div v-if="selectedClaim.review_notes" class="notes-section">
                <h3 class="section-subtitle">Previous Notes</h3>
                <div class="notes-bubble">
                  {{ selectedClaim.review_notes }}
                </div>
              </div>

              <AppInlineAlert v-if="decisionError" tone="danger" class="animate-shake">
                {{ decisionError }}
              </AppInlineAlert>

              <div v-if="selectedClaim.status === 'IN_REVIEW'" class="action-panel">
                <AppTextareaField
                  v-model="decisionNotes"
                  label="Review Decision Notes"
                  placeholder="Justify your approval or rejection..."
                  :error="notesError"
                />

                <div class="decision-buttons">
                  <AppButton
                    class="w-full"
                    variant="secondary"
                    size="lg"
                    :loading="saving"
                    @click="prepareDecision('approve')"
                  >
                    Approve (A)
                  </AppButton>
                  <AppButton
                    class="w-full"
                    variant="danger"
                    size="lg"
                    :loading="saving"
                    @click="prepareDecision('reject')"
                  >
                    Reject (R)
                  </AppButton>
                </div>

                <div v-if="decisionMode" class="confirmation-overlay animate-pop-in">
                  <div class="confirmation-card">
                    <p class="text-sm font-bold">Confirm {{ decisionMode }}?</p>
                    <div class="cluster">
                      <AppButton size="sm" :loading="saving" @click="submitDecision">
                        Yes, Confirm
                      </AppButton>
                      <AppButton variant="ghost" size="sm" :disabled="saving" @click="cancelDecision">
                        Cancel
                      </AppButton>
                    </div>
                  </div>
                </div>
              </div>

              <div v-else class="info-footer">
                <div class="info-note-glass">
                  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" width="14" height="14" style="flex-shrink:0"><rect x="3" y="11" width="18" height="11" rx="2" ry="2"/><path d="M7 11V7a5 5 0 0110 0v4"/></svg>
                  <span class="text-xs">This claim is in a read-only state.</span>
                </div>
              </div>
            </div>
          </AppCard>

          <div v-else class="empty-detail-state">
            <svg class="empty-detail-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" width="48" height="48"><path d="M22 19a2 2 0 01-2 2H4a2 2 0 01-2-2V5a2 2 0 012-2h5l2 3h9a2 2 0 012 2z"/></svg>
            <p class="text-muted">Select a claim to begin review</p>
          </div>
        </div>

        <!-- Document Column -->
        <div class="document-column">
          <div class="document-viewer-container">
            <AppPdfViewer :url="selectedClaim?.invoice_url" />
            <div v-if="!selectedClaim?.invoice_url" class="document-placeholder">
              <span class="text-xs text-muted">No document available for preview</span>
            </div>
          </div>
        </div>
      </div>
    </template>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, onBeforeUnmount, ref, shallowRef, watch } from 'vue';
import { useAuthStore } from '@/store/auth';
import {
  approveClaimRequest,
  listSupportClaimsRequest,
  rejectClaimRequest,
} from '@/api/claims';
import type { Claim } from '@/api/contracts';
import AppBadge from '@/shared/ui/AppBadge.vue';
import AppButton from '@/shared/ui/AppButton.vue';
import AppCard from '@/shared/ui/AppCard.vue';
import ClaimStatusTimeline from '@/shared/ui/ClaimStatusTimeline.vue';
import AppEmptyState from '@/shared/ui/AppEmptyState.vue';
import AppInlineAlert from '@/shared/ui/AppInlineAlert.vue';
import AppPageHeader from '@/shared/ui/AppPageHeader.vue';
import AppTextareaField from '@/shared/ui/AppTextareaField.vue';
import AppSkeleton from '@/shared/ui/AppSkeleton.vue';
import AppPdfViewer from '@/shared/ui/AppPdfViewer.vue';
import {
  claimStatusLabel,
  claimStatusTone,
  formatCurrency,
  formatDate,
  formatDateTime,
  normalizeApiError,
} from '@/shared/utils/display';
import { usePolling } from '@/composables/usePolling';

const auth = useAuthStore();
const claims = shallowRef<Claim[]>([]);
const loading = ref(true);
const error = ref('');
const filter = ref<'review' | 'processing' | 'closed' | 'all'>('review');
const selectedClaimId = ref<number | null>(null);
const decisionMode = ref<'approve' | 'reject' | null>(null);
const decisionNotes = ref('');
const decisionError = ref('');
const saving = ref(false);

const filterOptions: Array<{ label: string; value: 'review' | 'processing' | 'closed' | 'all' }> = [
  { label: 'Review queue', value: 'review' },
  { label: 'Processing', value: 'processing' },
  { label: 'Closed', value: 'closed' },
  { label: 'All', value: 'all' },
];

const reviewQueue = computed(() => claims.value.filter((claim) => claim.status === 'IN_REVIEW'));
const processingQueue = computed(() =>
  claims.value.filter((claim) => claim.status === 'PROCESSING'),
);
const closedQueue = computed(() =>
  claims.value.filter((claim) => claim.status === 'APPROVED' || claim.status === 'REJECTED'),
);

const visibleClaims = computed(() => {
  switch (filter.value) {
    case 'processing':
      return processingQueue.value;
    case 'closed':
      return closedQueue.value;
    case 'all':
      return claims.value;
    case 'review':
    default:
      return reviewQueue.value;
  }
});

const selectedClaim = computed(
  () => claims.value.find((claim) => claim.id === selectedClaimId.value) ?? null,
);

usePolling(
  async (signal) => {
    // Avoid refreshing claims if the user is in the middle of typing a decision or saving
    if (!loading.value && !saving.value && !decisionNotes.value.trim() && !decisionMode.value) {
      await loadClaims(false, signal);
    }
  },
  10000,
  true,
);



function selectFallbackClaim() {
  if (!visibleClaims.value.length) {
    selectedClaimId.value = null;
    return;
  }

  if (
    !selectedClaimId.value ||
    !visibleClaims.value.some((claim) => claim.id === selectedClaimId.value)
  ) {
    const reviewable = visibleClaims.value.find((claim) => claim.status === 'IN_REVIEW');
    selectedClaimId.value = reviewable?.id ?? visibleClaims.value[0].id;
  }
}

async function loadClaims(setLoading = true, signal?: AbortSignal) {
  if (setLoading && claims.value.length === 0) {
    loading.value = true;
  }
  error.value = '';

  try {
    const response = await listSupportClaimsRequest({}, signal);
    claims.value = response.results;
    selectFallbackClaim();
  } catch (err: unknown) {
    if (!(err instanceof DOMException && err.name === 'AbortError')) {
      error.value = 'Unable to load the review queue right now.';
    }
  } finally {
    loading.value = false;
  }
}

function prepareDecision(mode: 'approve' | 'reject') {
  decisionMode.value = mode;
  decisionError.value = '';
  if (mode === 'reject' && !decisionNotes.value.trim()) {
    decisionNotes.value = '';
  }
  // Optional UX: if mode === 'approve', we could auto-submit, but keeping the confirm is safer
}

function cancelDecision() {
  decisionMode.value = null;
  decisionNotes.value = '';
  decisionError.value = '';
}

const notesError = computed(() => {
  if (decisionMode.value === 'reject' && !decisionNotes.value.trim()) {
    return 'Rejection notes are required.';
  }

  return '';
});

async function submitDecision() {
  if (!selectedClaim.value || !decisionMode.value) {
    return;
  }

  if (decisionMode.value === 'reject' && !decisionNotes.value.trim()) {
    decisionError.value = 'Rejection notes are required.';
    return;
  }

  saving.value = true;
  decisionError.value = '';

  try {
    if (decisionMode.value === 'approve') {
      await approveClaimRequest(selectedClaim.value.id, {
        review_notes: decisionNotes.value.trim() || undefined,
      });
      auth.setNotice({
        tone: 'success',
        message: `Claim #${selectedClaim.value.id} approved.`,
      });
    } else {
      await rejectClaimRequest(selectedClaim.value.id, {
        review_notes: decisionNotes.value.trim(),
      });
      auth.setNotice({
        tone: 'warning',
        message: `Claim #${selectedClaim.value.id} rejected.`,
      });
    }

    cancelDecision();
    await loadClaims(false);
  } catch (exception) {
    decisionError.value = normalizeApiError(exception).message;
  } finally {
    saving.value = false;
  }
}

function handleKeydown(event: KeyboardEvent) {
  // Ignore shortcuts if the user is typing in an input or textarea
  if (
    document.activeElement?.tagName === 'TEXTAREA' ||
    document.activeElement?.tagName === 'INPUT'
  ) {
    return;
  }

  if (event.key === 'ArrowDown') {
    event.preventDefault();
    const index = visibleClaims.value.findIndex((c) => c.id === selectedClaimId.value);
    if (index >= 0 && index < visibleClaims.value.length - 1) {
      selectedClaimId.value = visibleClaims.value[index + 1].id;
    }
  } else if (event.key === 'ArrowUp') {
    event.preventDefault();
    const index = visibleClaims.value.findIndex((c) => c.id === selectedClaimId.value);
    if (index > 0) {
      selectedClaimId.value = visibleClaims.value[index - 1].id;
    }
  } else if (event.key === 'a' && selectedClaim.value?.status === 'IN_REVIEW') {
    event.preventDefault();
    prepareDecision('approve');
  } else if (event.key === 'r' && selectedClaim.value?.status === 'IN_REVIEW') {
    event.preventDefault();
    prepareDecision('reject');
  }
}

watch(visibleClaims, () => {
  selectFallbackClaim();
});

onMounted(() => {
  void loadClaims();
  window.addEventListener('keydown', handleKeydown);
});

onBeforeUnmount(() => {
  window.removeEventListener('keydown', handleKeydown);
});
</script>

<style scoped>
.support-queue-wrapper {
  display: flex;
  flex-direction: column;
  gap: var(--ps-space-8);
}

.header-actions {
  display: flex; gap: var(--ps-space-3);
}

.stats-overview {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: var(--ps-space-4);
}

.metric-card-glass {
  padding: var(--ps-space-5);
  background: var(--ps-color-surface-strong);
  border: 1px solid var(--ps-color-border-glass);
  border-radius: var(--ps-radius-xl);
  backdrop-filter: blur(12px);
  display: flex; flex-direction: column; gap: var(--ps-space-1);
  transition: transform 0.2s ease, border-color 0.2s ease;
}

.metric-card-glass:hover {
  transform: translateY(-2px);
  border-color: rgba(255, 255, 255, 0.4);
}

.metric-card-glass--active {
  border-color: var(--ps-color-brand);
  background: var(--ps-color-brand-fading);
}

.metric-label {
  font-size: 0.75rem; font-weight: 700; text-transform: uppercase;
  letter-spacing: 0.05em; color: var(--ps-color-text-muted);
}

.metric-value {
  font-size: 1.75rem; font-weight: 800; color: var(--ps-color-text);
  letter-spacing: -0.02em;
}

.metric-badge {
  font-size: 0.7rem; font-weight: 800; padding: 0.125rem 0.5rem;
  background: var(--ps-color-brand-fading); color: var(--ps-color-brand-strong);
  border-radius: var(--ps-radius-full); width: fit-content;
  margin-top: 0.25rem;
}

.metric-badge--neutral { background: #f1f5f9; color: #475569; }
.metric-badge--success { background: #ecfdf5; color: #059669; }

.filter-bar {
  display: flex; justify-content: flex-start; margin-bottom: -var(--ps-space-4);
}

.support-grid {
  display: grid;
  grid-template-columns: 320px 420px 1fr;
  gap: var(--ps-space-6);
  min-height: 600px;
}

@media (max-width: 1400px) {
  .support-grid { grid-template-columns: 300px 380px 1fr; }
}

@media (max-width: 1200px) {
  .support-grid { grid-template-columns: 320px 1fr; }
  .document-column { display: none; }
}

@media (max-width: 768px) {
  .support-grid { grid-template-columns: 1fr; }
}

.queue-column {
  display: flex; flex-direction: column; gap: var(--ps-space-3);
  max-height: 800px; overflow-y: auto; padding-right: 0.5rem;
}

.claim-card-tile {
  padding: var(--ps-space-4);
  background: rgba(255, 255, 255, 0.5);
  border: 1px solid var(--ps-color-border-subtle);
  border-radius: var(--ps-radius-lg);
  cursor: pointer;
  transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1);
  display: flex; flex-direction: column; gap: var(--ps-space-3);
}

.claim-card-tile:hover {
  background: white;
  transform: translateX(4px);
  border-color: var(--ps-color-border);
  box-shadow: var(--ps-shadow-md);
}

.claim-card-tile--selected {
  background: white;
  border-color: var(--ps-color-brand);
  border-width: 1.5px;
  box-shadow: 0 4px 12px rgba(99, 102, 241, 0.1);
}

.tile-header {
  display: flex; justify-content: space-between; align-items: center;
}

.claim-id-tag {
  font-family: monospace; font-weight: 800; font-size: 0.875rem; color: var(--ps-color-brand);
}

.tile-content { display: flex; flex-direction: column; gap: 0.25rem; }

.pet-info-row { display: flex; align-items: center; gap: 0.5rem; }

.mini-avatar {
  width: 1.25rem; height: 1.25rem; background: var(--ps-color-brand-fading);
  color: var(--ps-color-brand-strong); border-radius: var(--ps-radius-full);
  display: flex; align-items: center; justify-content: center;
  font-weight: 900; font-size: 0.65rem;
}

.pet-name { font-size: 0.9375rem; font-weight: 700; color: var(--ps-color-text); }

.claim-meta {
  display: flex; align-items: center; gap: 0.375rem;
  font-size: 0.8125rem; color: var(--ps-color-text-muted);
}

.amount { font-weight: 700; color: var(--ps-color-text); }

.tile-footer {
  border-top: 1px solid var(--ps-color-border-glass);
  padding-top: var(--ps-space-2);
}

.review-panel {
  padding: var(--ps-space-6);
  position: sticky; top: var(--ps-space-6);
}

.panel-stack { display: flex; flex-direction: column; gap: var(--ps-space-6); }

.panel-header {
  display: flex; justify-content: space-between; align-items: flex-start;
}

.panel-title { font-size: 1.25rem; font-weight: 800; letter-spacing: -0.02em; }

.stack-xs { display: flex; flex-direction: column; gap: 0.125rem; }

.data-grid-premium {
  display: grid; grid-template-columns: 1fr 1fr; gap: var(--ps-space-4);
  padding: var(--ps-space-4); background: var(--ps-color-bg-subtle);
  border-radius: var(--ps-radius-lg);
}

.data-item { display: flex; flex-direction: column; gap: 0.125rem; }

.data-label {
  font-size: 0.65rem; font-weight: 700; text-transform: uppercase;
  letter-spacing: 0.05em; color: var(--ps-color-text-muted);
}

.data-value { font-size: 0.9375rem; font-weight: 600; color: var(--ps-color-text); }

.notes-bubble {
  padding: var(--ps-space-4); background: rgba(0, 0, 0, 0.03);
  border-radius: var(--ps-radius-md); font-size: 0.875rem;
  color: var(--ps-color-text-muted); line-height: 1.6;
}

.decision-buttons {
  display: grid; grid-template-columns: 1fr 1fr; gap: var(--ps-space-3);
  margin-top: var(--ps-space-2);
}

.confirmation-overlay {
  margin-top: var(--ps-space-4); padding-top: var(--ps-space-4);
  border-top: 1px solid var(--ps-color-border-glass);
}

.confirmation-card {
  padding: var(--ps-space-4); background: var(--ps-color-brand-fading);
  border-radius: var(--ps-radius-md); display: flex; flex-direction: column;
  gap: var(--ps-space-3); align-items: center;
}

.info-note-glass {
  display: flex; align-items: center; gap: 0.5rem;
  padding: 0.75rem; background: rgba(15, 23, 42, 0.04);
  border-radius: var(--ps-radius-md);
}

.document-column {
  position: sticky; top: var(--ps-space-6); height: 800px;
}

.document-viewer-container {
  height: 100%; width: 100%; border-radius: var(--ps-radius-xl);
  overflow: hidden; border: 1px solid var(--ps-color-border);
  background: #f8fafc; display: flex; align-items: center; justify-content: center;
}

.empty-detail-state {
  display: flex; flex-direction: column; align-items: center;
  justify-content: center; gap: var(--ps-space-4);
  padding: var(--ps-space-12); text-align: center;
  border: 1px dashed var(--ps-color-border); border-radius: var(--ps-radius-xl);
  background: var(--ps-color-bg-subtle);
}

.empty-detail-icon { color: var(--ps-color-text-dim); }

.text-brand { color: var(--ps-color-brand); }
.text-lg { font-size: 1.125rem; }
.text-xs { font-size: 0.75rem; }
.text-muted { color: var(--ps-color-text-muted); }
.w-full { width: 100%; }
.col-span-2 { grid-column: span 2; }
.text-ellipsis { white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
</style>
