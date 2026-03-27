<template>
  <div class="app-dropzone" :class="{ 'app-dropzone--active': isDragging, 'app-dropzone--has-error': !!error }">
    <div
      class="app-dropzone__area"
      @dragover.prevent="onDragOver"
      @dragleave.prevent="onDragLeave"
      @drop.prevent="onDrop"
      @click="triggerInput"
    >
      <input
        ref="fileInput"
        type="file"
        class="sr-only"
        :accept="accept"
        :disabled="disabled"
        @change="onFileChange"
      />

      <div v-if="fileName" class="app-dropzone__preview">
        <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor" class="app-dropzone__icon app-dropzone__icon--success">
          <path fill-rule="evenodd" d="M19.916 4.626a.75.75 0 01.208 1.04l-9 13.5a.75.75 0 01-1.154.114l-6-6a.75.75 0 011.06-1.06l5.353 5.353 8.493-12.739a.75.75 0 011.04-.208z" clip-rule="evenodd" />
        </svg>
        <div class="app-dropzone__meta">
          <strong>{{ fileName }}</strong>
          <span>Click or drag to replace</span>
        </div>
      </div>

      <div v-else class="app-dropzone__empty">
        <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor" class="app-dropzone__icon">
          <path stroke-linecap="round" stroke-linejoin="round" d="M19.5 14.25v-2.625a3.375 3.375 0 00-3.375-3.375h-1.5A1.125 1.125 0 0113.5 7.125v-1.5a3.375 3.375 0 00-3.375-3.375H8.25m3.75 9v6m3-3H9m1.5-12H5.625c-.621 0-1.125.504-1.125 1.125v17.25c0 .621.504 1.125 1.125 1.125h12.75c.621 0 1.125-.504 1.125-1.125V11.25a9 9 0 00-9-9z" />
        </svg>
        <div class="app-dropzone__meta">
          <strong>Click to upload or drag and drop</strong>
          <span>{{ helpText }}</span>
        </div>
      </div>
    </div>
    
    <small v-if="error" class="form-field__error">{{ error }}</small>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue';

const props = withDefaults(
  defineProps<{
    modelValue?: File | null;
    fileName?: string;
    accept?: string;
    helpText?: string;
    error?: string;
    disabled?: boolean;
  }>(),
  {
    modelValue: null,
    accept: '.pdf,image/*',
    helpText: 'SVG, PNG, JPG or PDF (max. 10MB)',
    disabled: false,
  }
);

const emit = defineEmits<{
  'update:modelValue': [file: File | null];
}>();

const fileInput = ref<HTMLInputElement | null>(null);
const isDragging = ref(false);

function triggerInput() {
  if (props.disabled) return;
  fileInput.value?.click();
}

function onFileChange(event: Event) {
  const target = event.target as HTMLInputElement;
  if (target.files && target.files.length > 0) {
    emit('update:modelValue', target.files[0]);
  }
}

function onDragOver() {
  if (props.disabled) return;
  isDragging.value = true;
}

function onDragLeave() {
  if (props.disabled) return;
  isDragging.value = false;
}

function onDrop(event: DragEvent) {
  if (props.disabled) return;
  isDragging.value = false;
  if (event.dataTransfer?.files && event.dataTransfer.files.length > 0) {
    // Basic validation could be added here based on props.accept
    emit('update:modelValue', event.dataTransfer.files[0]);
    if (fileInput.value) {
      fileInput.value.files = event.dataTransfer.files;
    }
  }
}
</script>

<style scoped>
.app-dropzone {
  display: grid;
  gap: 0.4rem;
}

.app-dropzone__area {
  position: relative;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  min-height: 12rem;
  padding: var(--ps-space-6);
  border: 2px dashed rgba(79, 70, 229, 0.25);
  border-radius: var(--ps-radius-xl);
  background: rgba(255, 255, 255, 0.4);
  backdrop-filter: blur(8px);
  -webkit-backdrop-filter: blur(8px);
  color: var(--ps-color-text);
  cursor: pointer;
  transition: all var(--ps-transition-base);
  box-shadow: inset 0 2px 4px rgba(0,0,0,0.02);
}

.app-dropzone__area:hover {
  border-color: rgba(79, 70, 229, 0.6);
  background: rgba(255, 255, 255, 0.8);
  box-shadow: inset 0 2px 4px rgba(0,0,0,0.02), 0 8px 24px rgba(79, 70, 229, 0.1);
  transform: translateY(-2px);
}

.app-dropzone--active .app-dropzone__area {
  border-color: var(--ps-color-brand);
  background: rgba(79, 70, 229, 0.05);
  transform: scale(1.01);
}

.app-dropzone--has-error .app-dropzone__area {
  border-color: var(--ps-color-danger);
  background: rgba(220, 38, 38, 0.03);
}

.app-dropzone__empty,
.app-dropzone__preview {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: var(--ps-space-3);
  text-align: center;
}

.app-dropzone__icon {
  width: 2.5rem;
  height: 2.5rem;
  color: var(--ps-color-text-muted);
}

.app-dropzone__icon--success {
  color: var(--ps-color-success);
}

.app-dropzone__meta {
  display: grid;
  gap: 0.2rem;
}

.app-dropzone__meta strong {
  font-size: 0.95rem;
}

.app-dropzone__meta span {
  font-size: 0.85rem;
  color: var(--ps-color-text-muted);
}
</style>
