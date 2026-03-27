<template>
  <div :class="['app-skeleton', `app-skeleton--${type}`]"></div>
</template>

<script setup lang="ts">
withDefaults(
  defineProps<{
    type?: 'text' | 'form' | 'avatar' | 'card';
  }>(),
  {
    type: 'text',
  },
);
</script>

<style scoped>
.app-skeleton {
  background: rgba(226, 232, 240, 0.5);
  background-image: linear-gradient(
    90deg,
    rgba(255, 255, 255, 0) 0,
    rgba(255, 255, 255, 0.8) 50%,
    rgba(255, 255, 255, 0) 100%
  );
  backdrop-filter: blur(4px);
  -webkit-backdrop-filter: blur(4px);
  box-shadow: inset 0 1px 2px rgba(0,0,0,0.02);
  background-size: 200vw 100%;
  animation: ps-shimmer 1.5s infinite linear;
  border-radius: var(--ps-radius-sm);
}

.app-skeleton--text {
  height: 1.25rem;
  width: 100%;
  border-radius: 999px;
  margin-bottom: 0.5rem;
}

.app-skeleton--form {
  height: 3rem;
  width: 100%;
  border-radius: 0.95rem;
  margin-bottom: 1rem;
}

.app-skeleton--avatar {
  height: 3rem;
  width: 3rem;
  border-radius: 999px;
}

.app-skeleton--card {
  height: 10rem;
  width: 100%;
  border-radius: var(--ps-radius-xl);
}

@keyframes ps-shimmer {
  0% {
    background-position: -200vw 0;
  }
  100% {
    background-position: 200vw 0;
  }
}
</style>
