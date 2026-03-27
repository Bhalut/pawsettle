import { flushPromises, mount, RouterLinkStub } from '@vue/test-utils';
import { createPinia, setActivePinia } from 'pinia';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import DashboardPage from './DashboardPage.vue';
import { useAuthStore } from '@/store/auth';

const listClaimsRequestMock = vi.fn();
const listPetsRequestMock = vi.fn();

vi.mock('@/api/claims', () => ({
  listClaimsRequest: (...args: unknown[]) => listClaimsRequestMock(...args),
}));

vi.mock('@/api/pets', () => ({
  listPetsRequest: (...args: unknown[]) => listPetsRequestMock(...args),
}));

describe('DashboardPage', () => {
  beforeEach(() => {
    listPetsRequestMock.mockResolvedValue({ count: 1, next: null, previous: null, results: [
      {
        id: 12,
        name: 'Milo',
        species: 'CAT',
        birth_date: '2022-04-10',
        coverage_start: '2026-03-26',
        coverage_end: '2027-03-25',
        created_at: '2026-03-26T12:00:00Z',
      },
    ] });
    listClaimsRequestMock.mockResolvedValue({ count: 1, next: null, previous: null, results: [
      {
        id: 44,
        pet_id: 12,
        pet_name: 'Milo',
        invoice_date: '2026-03-27',
        date_of_event: '2026-03-26',
        amount: '149.99',
        status: 'PROCESSING',
        review_notes: '',
        created_at: '2026-03-27T10:00:00Z',
      },
    ] });
  });

  it('shows workflow info, active coverage, and claim data for customers', async () => {
    const pinia = createPinia();
    setActivePinia(pinia);
    const auth = useAuthStore();
    auth.user = {
      id: 1,
      email: 'customer@example.com',
      role: 'CUSTOMER',
    };

    const wrapper = mount(DashboardPage, {
      global: {
        plugins: [pinia],
        stubs: {
          RouterLink: RouterLinkStub,
        },
      },
    });

    await flushPromises();

    expect(wrapper.text()).toContain('Workflow info');
    expect(wrapper.text()).toContain('Active coverage');
    expect(wrapper.text()).toContain('Mar 26, 2026');
    expect(wrapper.text()).toContain('New claim');
  });

  it('shows support-focused actions for staff users', async () => {
    const pinia = createPinia();
    setActivePinia(pinia);
    const auth = useAuthStore();
    auth.user = {
      id: 7,
      email: 'support@example.com',
      role: 'SUPPORT',
    };

    const wrapper = mount(DashboardPage, {
      global: {
        plugins: [pinia],
        stubs: {
          RouterLink: RouterLinkStub,
        },
      },
    });

    await flushPromises();

    expect(wrapper.text()).toContain('Global Feed');
    expect(wrapper.text()).toContain('Open support queue');
    expect(wrapper.text()).toContain('See pending reviews, processing status, and recent claim activity.');
  });
});
