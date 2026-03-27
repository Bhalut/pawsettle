<template>
  <div
    :class="['claim-status-timeline', { 'claim-status-timeline--compact': compact }]"
    role="list"
    aria-label="Claim status timeline"
    :aria-live="compact ? 'off' : 'polite'"
  >
    <div
      v-for="step in steps"
      :key="step.key"
      :class="['claim-status-timeline__step', `claim-status-timeline__step--${step.state}`]"
      role="listitem"
    >
      <span class="claim-status-timeline__dot" aria-hidden="true" />
      <div class="claim-status-timeline__copy">
        <strong>{{ step.label }}</strong>
        <span>{{ step.description }}</span>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue';
import type { ClaimStatus } from '@/api/contracts';

type StepState = 'pending' | 'active' | 'completed' | 'skipped';

const props = withDefaults(
  defineProps<{
    status: ClaimStatus;
    reviewedAt?: string | null;
    compact?: boolean;
  }>(),
  {
    reviewedAt: null,
    compact: false,
  },
);

const steps = computed(() => {
  const reviewReached =
    props.status === 'IN_REVIEW' || props.status === 'APPROVED' || Boolean(props.reviewedAt);
  const processingState: StepState =
    props.status === 'PROCESSING'
      ? 'active'
      : ['IN_REVIEW', 'APPROVED', 'REJECTED'].includes(props.status)
        ? 'completed'
        : 'pending';
  const reviewState: StepState =
    props.status === 'IN_REVIEW'
      ? 'active'
      : props.status === 'APPROVED' || (props.status === 'REJECTED' && reviewReached)
        ? 'completed'
        : props.status === 'REJECTED'
          ? 'skipped'
          : 'pending';
  const approvedState: StepState =
    props.status === 'APPROVED' ? 'active' : props.status === 'REJECTED' ? 'skipped' : 'pending';
  const rejectedState: StepState =
    props.status === 'REJECTED' ? 'active' : props.status === 'APPROVED' ? 'skipped' : 'pending';

  return [
    {
      key: 'processing',
      label: 'Processing',
      description: 'Validating invoice and checking coverage.',
      state: processingState,
    },
    {
      key: 'review',
      label: 'In Review',
      description: 'A support agent is reviewing your claim.',
      state: reviewState,
    },
    {
      key: 'approved',
      label: 'Approved',
      description: 'Your reimbursement has been approved.',
      state: approvedState,
    },
    {
      key: 'rejected',
      label: 'Rejected',
      description: reviewReached
        ? 'This claim was not approved. Check the review notes for details.'
        : 'This claim was closed during validation.',
      state: rejectedState,
    },
  ];
});
</script>
