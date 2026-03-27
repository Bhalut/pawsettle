<template>
  <div :class="alertClasses" :role="alertRole" :aria-live="liveMode" aria-atomic="true">
    <slot />
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue';

const props = withDefaults(
  defineProps<{
    tone?: 'info' | 'success' | 'warning' | 'danger';
  }>(),
  {
    tone: 'info',
  },
);

const alertRole = computed(() =>
  props.tone === 'danger' || props.tone === 'warning' ? 'alert' : 'status',
);
const liveMode = computed(() => (alertRole.value === 'alert' ? 'assertive' : 'polite'));

const alertClasses = computed(() => ['inline-alert', `inline-alert--${props.tone}`]);
</script>
