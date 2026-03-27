import { flushPromises, mount, RouterLinkStub } from '@vue/test-utils';
import { createPinia, setActivePinia } from 'pinia';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import ClaimListPage from './ClaimListPage.vue';
import { useAuthStore } from '@/store/auth';

const listClaimsRequestMock = vi.fn();

vi.mock('@/api/claims', () => ({
  listClaimsRequest: (...args: unknown[]) => listClaimsRequestMock(...args),
}));

vi.mock('@/composables/usePolling', () => ({
  usePolling: () => ({ start: vi.fn(), stop: vi.fn(), tick: vi.fn(), pollError: { value: false } }),
}));

vi.mock('vue-router', async () => {
  const actual = await vi.importActual<typeof import('vue-router')>('vue-router');
  return {
    ...actual,
    useRoute: () => ({
      query: {},
    }),
  };
});

describe('ClaimListPage', () => {
  beforeEach(() => {
    listClaimsRequestMock.mockResolvedValue({ count: 1, next: null, previous: null, results: [
      {
        id: 44,
        pet_id: 12,
        pet_name: 'Milo',
        invoice_url: '/media/invoice.pdf',
        invoice_date: '2026-03-27',
        date_of_event: '2026-03-26',
        amount: '149.99',
        status: 'REJECTED',
        review_notes: 'Latest review note.',
        reviewed_at: '2026-03-27T12:00:00Z',
        created_at: '2026-03-27T10:00:00Z',
      },
    ] });
  });

  it('renders rejected claims with status badge and sidebar guide', async () => {
    const pinia = createPinia();
    setActivePinia(pinia);
    const auth = useAuthStore();
    auth.user = {
      id: 1,
      email: 'customer@example.com',
      role: 'CUSTOMER',
    };

    const wrapper = mount(ClaimListPage, {
      global: {
        plugins: [pinia],
        stubs: {
          RouterLink: RouterLinkStub,
        },
      },
    });

    await flushPromises();

    expect(wrapper.text()).toContain('Rejected');
    expect(wrapper.text()).toContain('Milo');
    expect(wrapper.text()).toContain('$149.99');
    expect(wrapper.text()).toContain('Status Guide');
  });
});
