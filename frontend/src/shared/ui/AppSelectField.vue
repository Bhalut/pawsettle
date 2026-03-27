<template>
  <label class="form-field">
    <span class="form-field__label"
      >{{ label }}<span v-if="required" aria-hidden="true"> *</span></span
    >
    <select
      :id="inputId"
      :value="modelValue"
      :required="required"
      :disabled="disabled"
      :aria-invalid="Boolean(error)"
      :aria-describedby="ariaDescribedBy"
      class="form-field__control"
      @change="$emit('update:modelValue', ($event.target as HTMLSelectElement).value)"
    >
      <option v-if="placeholder" value="">{{ placeholder }}</option>
      <option v-for="option in options" :key="String(option.value)" :value="option.value">
        {{ option.label }}
      </option>
    </select>
    <small v-if="helpText && !error" :id="helpId" class="form-field__help">{{ helpText }}</small>
    <small v-if="error" :id="errorId" class="form-field__error">{{ error }}</small>
  </label>
</template>

<script setup lang="ts">
import { useId, computed } from 'vue';

const props = defineProps<{
  id?: string;
  label: string;
  modelValue: string | number;
  options: Array<{ label: string; value: string | number }>;
  placeholder?: string;
  helpText?: string;
  error?: string;
  required?: boolean;
  disabled?: boolean;
}>();

defineEmits<{
  'update:modelValue': [value: string];
}>();

const generatedId = useId();
const inputId = computed(() => props.id || generatedId);
const errorId = computed(() => `${inputId.value}-error`);
const helpId = computed(() => `${inputId.value}-help`);

const ariaDescribedBy = computed(() => {
  const ids = [];
  if (props.error) ids.push(errorId.value);
  if (props.helpText && !props.error) ids.push(helpId.value);
  return ids.length > 0 ? ids.join(' ') : undefined;
});
</script>
