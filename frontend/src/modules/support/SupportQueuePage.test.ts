import { flushPromises, mount, RouterLinkStub } from '@vue/test-utils';
import { createPinia, setActivePinia } from 'pinia';
import { describe, expect, it, vi, beforeEach } from 'vitest';
import SupportQueuePage from './SupportQueuePage.vue';
import { useAuthStore } from '@/store/auth';

const approveClaimRequestMock = vi.fn();
const listSupportClaimsRequestMock = vi.fn();
const rejectClaimRequestMock = vi.fn();

vi.mock('@/api/claims', () => ({
  approveClaimRequest: (...args: unknown[]) => approveClaimRequestMock(...args),
  listSupportClaimsRequest: (...args: unknown[]) => listSupportClaimsRequestMock(...args),
  rejectClaimRequest: (...args: unknown[]) => rejectClaimRequestMock(...args),
}));

vi.mock('@/composables/usePolling', () => ({
  usePolling: () => ({ start: vi.fn(), stop: vi.fn(), tick: vi.fn(), pollError: { value: false } }),
}));

const reviewableClaim = {
  id: 44,
  owner_email: 'owner@example.com',
  pet_id: 12,
  pet_name: 'Milo',
  invoice_url: '/media/invoice.pdf',
  invoice_date: '2026-03-20',
  date_of_event: '2026-03-18',
  amount: '149.99',
  status: 'IN_REVIEW' as const,
  review_notes: '',
  reviewed_at: null,
  reviewed_by: null,
  created_at: '2026-03-20T12:00:00Z',
  updated_at: '2026-03-20T12:00:00Z',
};

function mountPage() {
  const pinia = createPinia();
  setActivePinia(pinia);
  const auth = useAuthStore();
  auth.user = {
    id: 7,
    email: 'support@example.com',
    role: 'SUPPORT',
  };
  auth.bootstrapped = true;

  const wrapper = mount(SupportQueuePage, {
    global: {
      plugins: [pinia],
      stubs: {
        RouterLink: RouterLinkStub,
      },
    },
  });

  return { wrapper, auth };
}

function findButtonByText(wrapper: ReturnType<typeof mount>, text: string) {
  return wrapper.findAll('button').find((btn) => btn.text().includes(text));
}

describe('SupportQueuePage', () => {
  beforeEach(() => {
    approveClaimRequestMock.mockReset();
    listSupportClaimsRequestMock.mockReset();
    rejectClaimRequestMock.mockReset();

    listSupportClaimsRequestMock.mockResolvedValue({
      count: 1,
      next: null,
      previous: null,
      results: [reviewableClaim],
    });
  });

  it('requires notes before confirming a reject decision', async () => {
    const { wrapper } = mountPage();
    await flushPromises();

    const rejectButton = findButtonByText(wrapper, 'Reject');
    expect(rejectButton).toBeDefined();
    await rejectButton!.trigger('click');

    expect(wrapper.text()).toContain('Rejection notes are required.');

    // The confirm button text is "Yes, Confirm"
    const confirmButton = findButtonByText(wrapper, 'Yes, Confirm');
    expect(confirmButton).toBeDefined();
    await confirmButton!.trigger('click');

    expect(rejectClaimRequestMock).not.toHaveBeenCalled();
    expect(wrapper.text()).toContain('Rejection notes are required.');
  });

  it('shows a success notice after approving a claim', async () => {
    approveClaimRequestMock.mockResolvedValue({
      ...reviewableClaim,
      status: 'APPROVED',
    });
    listSupportClaimsRequestMock
      .mockResolvedValueOnce({ count: 1, next: null, previous: null, results: [reviewableClaim] })
      .mockResolvedValueOnce({
        count: 1,
        next: null,
        previous: null,
        results: [
          { ...reviewableClaim, status: 'APPROVED', review_notes: 'Approved for reimbursement.' },
        ],
      });

    const { wrapper, auth } = mountPage();
    await flushPromises();

    const approveButton = findButtonByText(wrapper, 'Approve');
    expect(approveButton).toBeDefined();
    await approveButton!.trigger('click');

    // Confirmation overlay shows "Yes, Confirm" button
    const confirmButton = findButtonByText(wrapper, 'Yes, Confirm');
    expect(confirmButton).toBeDefined();
    await confirmButton!.trigger('click');
    await flushPromises();

    expect(approveClaimRequestMock).toHaveBeenCalledWith(44, expect.objectContaining({}));
    expect(auth.notice?.message).toBe('Claim #44 approved.');
  });

  it('renders backend decision errors inside the decision panel', async () => {
    rejectClaimRequestMock.mockRejectedValue({
      response: {
        data: {
          code: 'invalid_transition',
          message: 'Only claims in review can be rejected.',
          details: {},
        },
      },
    });

    const { wrapper } = mountPage();
    await flushPromises();

    const rejectButton = findButtonByText(wrapper, 'Reject');
    expect(rejectButton).toBeDefined();
    await rejectButton!.trigger('click');

    const textarea = wrapper.find('textarea');
    await textarea.setValue('Needs more information.');

    const confirmButton = findButtonByText(wrapper, 'Yes, Confirm');
    expect(confirmButton).toBeDefined();
    await confirmButton!.trigger('click');
    await flushPromises();

    expect(wrapper.text()).toContain('Only claims in review can be rejected.');
  });
});
