<template>
  <label class="form-field">
    <span class="form-field__label"
      >{{ label }}<span v-if="required" aria-hidden="true"> *</span></span
    >
    <textarea
      :id="inputId"
      :value="modelValue"
      :rows="rows"
      :placeholder="placeholder"
      :required="required"
      :disabled="disabled"
      :aria-invalid="Boolean(error)"
      :aria-describedby="ariaDescribedBy"
      class="form-field__control form-field__control--textarea"
      @input="$emit('update:modelValue', ($event.target as HTMLTextAreaElement).value)"
    />
    <small v-if="helpText && !error" :id="helpId" class="form-field__help">{{ helpText }}</small>
    <small v-if="error" :id="errorId" class="form-field__error">{{ error }}</small>
  </label>
</template>

<script setup lang="ts">
import { useId, computed } from 'vue';

const props = withDefaults(
  defineProps<{
    id?: string;
    label: string;
    modelValue: string;
    rows?: number;
    placeholder?: string;
    helpText?: string;
    error?: string;
    required?: boolean;
    disabled?: boolean;
  }>(),
  {
    rows: 4,
  },
);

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
