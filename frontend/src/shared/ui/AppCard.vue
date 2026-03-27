<template>
  <section :class="cardClasses">
    <slot />
  </section>
</template>

<script setup lang="ts">
import { computed } from 'vue';

const props = withDefaults(
  defineProps<{
    flush?: boolean;
  }>(),
  {
    flush: false,
  },
);

const cardClasses = computed(() => [
  'app-card',
  {
    'app-card--flush': props.flush,
  },
]);
</script>
