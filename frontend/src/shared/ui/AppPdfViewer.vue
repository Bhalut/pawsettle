<template>
  <div class="app-pdf-viewer">
    <div v-if="!url" class="app-pdf-viewer__empty">
      <p class="muted">No document available to preview.</p>
    </div>
    <div v-else-if="isImage" class="app-pdf-viewer__image-wrapper">
      <img :src="url" alt="Document preview" />
    </div>
    <object
      v-else
      :data="url"
      type="application/pdf"
      class="app-pdf-viewer__object"
    >
      <div class="app-pdf-viewer__fallback">
        <p class="muted">Your browser isn't configured to display PDFs inline.</p>
        <a :href="url" target="_blank" rel="noreferrer" class="app-button app-button--secondary app-button--sm">
          Download to view
        </a>
      </div>
    </object>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue';

const props = defineProps<{
  url?: string | null;
}>();

const isImage = computed(() => {
  if (!props.url) return false;
  const lowerUrl = props.url.toLowerCase();
  return lowerUrl.endsWith('.jpg') || lowerUrl.endsWith('.jpeg') || lowerUrl.endsWith('.png');
});
</script>

<style scoped>
.app-pdf-viewer {
  width: 100%;
  height: 100%;
  min-height: 40rem;
  background: var(--ps-color-page-alt);
  border-radius: var(--ps-radius-xl);
  border: 1px solid var(--ps-color-border);
  overflow: hidden;
  display: flex;
}

.app-pdf-viewer__empty,
.app-pdf-viewer__fallback {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: var(--ps-space-4);
  text-align: center;
  padding: var(--ps-space-5);
}

.app-pdf-viewer__image-wrapper {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: var(--ps-space-4);
  overflow: auto;
}

.app-pdf-viewer__image-wrapper img {
  max-width: 100%;
  max-height: 100%;
  object-fit: contain;
  border-radius: var(--ps-radius-sm);
  box-shadow: var(--ps-shadow-sm);
}

.app-pdf-viewer__object {
  width: 100%;
  height: 100%;
  border: none;
}
</style>
