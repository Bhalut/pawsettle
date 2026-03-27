<template>
  <PublicShell v-if="isPublicRoute">
    <router-view />
  </PublicShell>
  <AppShell v-else :user="auth.user" :notice="auth.notice" @logout="handleLogout">
    <router-view />
  </AppShell>
</template>

<script setup lang="ts">
import { computed } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { useAuthStore } from './store/auth';
import AppShell from './app/AppShell.vue';
import PublicShell from './app/PublicShell.vue';

const auth = useAuthStore();
const route = useRoute();
const router = useRouter();

const isPublicRoute = computed(() => route.meta.layout === 'public');

async function handleLogout() {
  await auth.logout();
  await router.push('/login');
}
</script>
