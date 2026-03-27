import {
  createRouter,
  createWebHistory,
  type RouterHistory,
  type RouteRecordRaw,
  type RouteLocationNormalizedLoaded,
} from 'vue-router';
import { useAuthStore } from '../store/auth';
import type { UserRole } from '../api/contracts';

declare module 'vue-router' {
  interface RouteMeta {
    layout?: 'app' | 'public';
    auth?: boolean;
    guest?: boolean;
    roles?: Array<'CUSTOMER' | 'SUPPORT' | 'ADMIN'>;
  }
}

type AuthGuardStore = {
  initialize: () => Promise<void> | void;
  isAuthenticated: boolean;
  hasAnyRole: (roles: UserRole[]) => boolean;
  homeRoute: string;
};

export const routes: RouteRecordRaw[] = [
  {
    path: '/',
    redirect: '/app',
  },
  {
    path: '/login',
    name: 'Login',
    component: () => import('../modules/auth/LoginPage.vue'),
    meta: { layout: 'public', guest: true },
  },
  {
    path: '/register',
    name: 'Register',
    component: () => import('../modules/auth/RegisterPage.vue'),
    meta: { layout: 'public', guest: true },
  },
  {
    path: '/app',
    name: 'Dashboard',
    component: () => import('../modules/dashboard/DashboardPage.vue'),
    meta: { layout: 'app', auth: true, roles: ['CUSTOMER'] },
  },
  {
    path: '/app/pets',
    name: 'PetList',
    component: () => import('../modules/pets/PetListPage.vue'),
    meta: { layout: 'app', auth: true },
  },
  {
    path: '/app/pets/new',
    name: 'PetCreate',
    component: () => import('../modules/pets/PetCreatePage.vue'),
    meta: { layout: 'app', auth: true },
  },
  {
    path: '/app/claims',
    name: 'ClaimList',
    component: () => import('../modules/claims/ClaimListPage.vue'),
    meta: { layout: 'app', auth: true, roles: ['CUSTOMER'] },
  },
  {
    path: '/app/claims/new',
    name: 'ClaimCreate',
    component: () => import('../modules/claims/ClaimCreatePage.vue'),
    meta: { layout: 'app', auth: true, roles: ['CUSTOMER'] },
  },
  {
    path: '/app/support/claims',
    name: 'SupportQueue',
    component: () => import('../modules/support/SupportQueuePage.vue'),
    meta: { layout: 'app', auth: true, roles: ['SUPPORT', 'ADMIN'] },
  },
  {
    path: '/pets',
    redirect: '/app/pets',
  },
  {
    path: '/pets/new',
    redirect: '/app/pets/new',
  },
  {
    path: '/claims',
    redirect: '/app/claims',
  },
  {
    path: '/claims/new',
    redirect: '/app/claims/new',
  },
  {
    path: '/support',
    redirect: '/app/support/claims',
  },
  {
    path: '/:pathMatch(.*)*',
    redirect: '/app',
  },
];

export function resolveAuthNavigation(
  to: Pick<RouteLocationNormalizedLoaded, 'meta' | 'fullPath'>,
  auth: AuthGuardStore,
) {
  if (to.meta.auth && !auth.isAuthenticated) {
    return {
      name: 'Login',
      query: { redirect: to.fullPath },
    };
  }

  if (to.meta.guest && auth.isAuthenticated) {
    return auth.homeRoute;
  }

  if (to.meta.roles && !auth.hasAnyRole(to.meta.roles)) {
    return auth.homeRoute;
  }

  return true;
}

export function createAppRouter(history: RouterHistory = createWebHistory()) {
  const router = createRouter({
    history,
    routes,
    scrollBehavior: () => ({ top: 0 }),
  });

  router.beforeEach(async (to) => {
    const auth = useAuthStore();
    await auth.initialize();
    return resolveAuthNavigation(to, auth);
  });

  return router;
}

const router = createAppRouter();

export default router;
