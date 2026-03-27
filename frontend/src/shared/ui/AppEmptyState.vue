<template>
  <AppCard class="empty-state">
    <div class="empty-state__icon" aria-hidden="true">
      <slot name="icon">•</slot>
    </div>
    <h3>{{ title }}</h3>
    <p>{{ description }}</p>
    <div class="empty-state__actions">
      <slot name="actions">
        <RouterLink
          v-if="actionTo"
          :to="actionTo"
          class="app-button app-button--primary app-button--md"
        >
          {{ actionLabel }}
        </RouterLink>
      </slot>
    </div>
  </AppCard>
</template>

<script setup lang="ts">
import AppCard from './AppCard.vue';

withDefaults(
  defineProps<{
    title: string;
    description: string;
    actionLabel?: string;
    actionTo?: string;
  }>(),
  {
    actionLabel: 'Continue',
  },
);
</script>
