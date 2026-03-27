import { describe, expect, it, vi } from 'vitest';
import { resolveAuthNavigation } from './index';

function createAuthStore(
  overrides: Partial<{
    isAuthenticated: boolean;
    hasAnyRole: (roles: Array<'CUSTOMER' | 'SUPPORT' | 'ADMIN'>) => boolean;
    homeRoute: string;
  }> = {},
) {
  return {
    initialize: vi.fn(),
    isAuthenticated: false,
    hasAnyRole: vi.fn(() => false),
    homeRoute: '/app',
    ...overrides,
  };
}

describe('resolveAuthNavigation', () => {
  it('redirects guests to login for protected routes', () => {
    const auth = createAuthStore();

    expect(
      resolveAuthNavigation(
        {
          meta: { auth: true },
          fullPath: '/app/claims',
        } as never,
        auth,
      ),
    ).toEqual({
      name: 'Login',
      query: { redirect: '/app/claims' },
    });
  });

  it('redirects authenticated users away from guest routes', () => {
    const auth = createAuthStore({
      isAuthenticated: true,
      homeRoute: '/app/support/claims',
    });

    expect(
      resolveAuthNavigation(
        {
          meta: { guest: true },
          fullPath: '/login',
        } as never,
        auth,
      ),
    ).toBe('/app/support/claims');
  });

  it('redirects users without the required role', () => {
    const auth = createAuthStore({
      isAuthenticated: true,
      homeRoute: '/app',
      hasAnyRole: vi.fn(() => false),
    });

    expect(
      resolveAuthNavigation(
        {
          meta: { auth: true, roles: ['SUPPORT'] },
          fullPath: '/app/support/claims',
        } as never,
        auth,
      ),
    ).toBe('/app');
  });

  it('allows authenticated users with matching roles', () => {
    const auth = createAuthStore({
      isAuthenticated: true,
      hasAnyRole: vi.fn(() => true),
    });

    expect(
      resolveAuthNavigation(
        {
          meta: { auth: true, roles: ['CUSTOMER'] },
          fullPath: '/app/claims',
        } as never,
        auth,
      ),
    ).toBe(true);
  });
});
