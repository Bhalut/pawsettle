<template>
  <div class="app-shell">
    <a href="#main-content" class="sr-only" @focus="($event.target as HTMLElement).classList.remove('sr-only')" @blur="($event.target as HTMLElement).classList.add('sr-only')">Skip to content</a>
    
    <header class="app-shell__header">
      <div class="app-shell__brand">
        <RouterLink class="brand-link" to="/app">
          <div class="brand-mark" aria-hidden="true">
            <span class="brand-mark__glyph">P</span>
            <span class="brand-mark__pulse" />
          </div>
          <div class="brand-text">
            <span class="brand-title">Pawsettle</span>
            <span class="brand-subtitle">{{ workspaceSubtitle }}</span>
          </div>
        </RouterLink>
      </div>

      <nav class="app-shell__nav" aria-label="Main navigation">
        <RouterLink class="nav-link" to="/app">Dashboard</RouterLink>
        <RouterLink class="nav-link" to="/app/pets">Pets</RouterLink>
        <RouterLink v-if="!isStaff" class="nav-link" to="/app/claims">Claims</RouterLink>
        <RouterLink v-if="isStaff" class="nav-link" to="/app/support/claims">Support Queue</RouterLink>
      </nav>

      <div class="app-shell__profile">
        <div class="profile-info">
          <span class="profile-name">{{ displayName }}</span>
          <AppBadge :tone="roleToneValue" size="sm">{{ roleLabelText }}</AppBadge>
        </div>
        <AppButton variant="secondary" size="sm" @click="$emit('logout')">Sign out</AppButton>
      </div>
    </header>

    <main id="main-content" class="app-shell__main animate-fade-in">
      <InlineAlert v-if="notice" :tone="notice.tone" class="shell-notice">
        {{ notice.message }}
      </InlineAlert>
      <slot />
    </main>
  </div>
</template>

<style scoped>
.brand-link {
  display: flex;
  align-items: center;
  gap: var(--ps-space-3);
  text-decoration: none;
  color: inherit;
}

.brand-text {
  display: flex;
  flex-direction: column;
}

.shell-notice {
  margin-bottom: var(--ps-space-4);
  animation: ps-slide-up 400ms var(--ps-motion-easing-emphasized);
}

.profile-info {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: 2px;
}

.profile-name {
  font-weight: 600;
  font-size: 0.875rem;
  color: var(--ps-color-text);
}
</style>

<script setup lang="ts">
import { computed } from 'vue';
import type { UserProfile } from '../api/contracts';
import AppBadge from '../shared/ui/AppBadge.vue';
import AppButton from '../shared/ui/AppButton.vue';
import InlineAlert from '../shared/ui/AppInlineAlert.vue';
import { roleLabel, roleTone } from '../shared/utils/display';

const props = defineProps<{
  user: UserProfile | null;
  notice: { tone: 'info' | 'success' | 'warning' | 'danger'; message: string } | null;
}>();

defineEmits<{
  logout: [];
}>();

const isStaff = computed(() => props.user?.role === 'SUPPORT' || props.user?.role === 'ADMIN');
const displayName = computed(() => {
  const firstName = props.user?.first_name?.trim();
  const lastName = props.user?.last_name?.trim();
  const name = [firstName, lastName].filter(Boolean).join(' ').trim();
  return name || props.user?.email || 'Guest';
});
const roleLabelText = computed(() => roleLabel(props.user?.role ?? null));
const roleToneValue = computed(() => roleTone(props.user?.role ?? null));
const workspaceSubtitle = computed(() => {
  if (props.user?.role === 'ADMIN') {
    return 'Admin panel';
  }

  if (isStaff.value) {
    return 'Support panel';
  }

  return 'Claims portal';
});
</script>
