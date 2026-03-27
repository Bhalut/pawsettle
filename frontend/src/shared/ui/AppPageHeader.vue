<template>
  <header class="page-header">
    <div class="page-header__copy">
      <p v-if="eyebrow" class="page-header__eyebrow">{{ eyebrow }}</p>
      <h1>{{ title }}</h1>
      <p v-if="description" class="page-header__description">{{ description }}</p>
    </div>
    <div class="page-header__actions">
      <slot name="actions" />
    </div>
  </header>
</template>

<script setup lang="ts">
defineProps<{
  eyebrow?: string;
  title: string;
  description?: string;
}>();
</script>

<style scoped>
.page-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  flex-wrap: wrap;
  gap: var(--ps-space-4);
  margin-bottom: var(--ps-space-2);
}

.page-header__copy {
  display: grid;
  gap: 0.375rem;
}

.page-header__copy h1 {
  font-size: clamp(1.75rem, 3vw, 2.25rem);
  font-weight: 800;
  letter-spacing: -0.03em;
  color: var(--ps-color-text);
  line-height: 1.15;
}

.page-header__eyebrow {
  font-size: 0.8125rem;
  font-weight: 600;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  color: var(--ps-color-brand);
  margin-bottom: 0.125rem;
}

.page-header__description {
  color: var(--ps-color-text-muted);
  font-size: 1rem;
  line-height: 1.5;
  max-width: 40rem;
}
</style>
