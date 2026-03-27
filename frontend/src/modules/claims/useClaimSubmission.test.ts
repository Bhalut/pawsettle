import { describe, expect, it, vi } from 'vitest';
import { useClaimSubmission } from './useClaimSubmission';

const pushMock = vi.fn();
const createClaimRequestMock = vi.fn();

vi.mock('vue-router', () => ({
  useRouter: () => ({
    push: pushMock,
  }),
}));

vi.mock('@/api/claims', () => ({
  createClaimRequest: (...args: unknown[]) => createClaimRequestMock(...args),
}));

describe('useClaimSubmission', () => {
  it('requires a pet before submitting', async () => {
    const submission = useClaimSubmission();

    await submission.submit();

    expect(submission.fieldError('pet')).toBe('Select a pet.');
    expect(createClaimRequestMock).not.toHaveBeenCalled();
  });

  it('requires an invoice file before submitting', async () => {
    const submission = useClaimSubmission();
    submission.form.pet = '12';

    await submission.submit();

    expect(submission.fieldError('invoice')).toBe('Invoice file is required.');
    expect(createClaimRequestMock).not.toHaveBeenCalled();
  });

  it('maps backend domain errors into field errors', async () => {
    createClaimRequestMock.mockRejectedValue({
      response: {
        status: 400,
        data: {
          code: 'coverage_out_of_range',
          message: 'Invoice date must fall within the pet coverage period.',
          details: {
            invoice_date: ['Invoice date must fall within the pet coverage period.'],
          },
        },
      },
    });

    const submission = useClaimSubmission();
    submission.form.pet = '12';
    submission.form.date_of_event = '2026-03-25';
    submission.form.invoice_date = '2026-03-26';
    submission.form.amount = '149.99';
    submission.setInvoiceFile(new File(['invoice'], 'invoice.pdf', { type: 'application/pdf' }));

    await submission.submit();

    expect(submission.error.value).toBe('Invoice date must fall within the pet coverage period.');
    expect(submission.fieldError('invoice_date')).toBe(
      'Invoice date must fall within the pet coverage period.',
    );
  });

  it('redirects to the claims list after a successful submit', async () => {
    createClaimRequestMock.mockResolvedValue({ id: 42 });

    const submission = useClaimSubmission();
    submission.form.pet = '12';
    submission.form.date_of_event = '2026-03-18';
    submission.form.invoice_date = '2026-03-20';
    submission.form.amount = '149.99';
    submission.setInvoiceFile(new File(['invoice'], 'invoice.pdf', { type: 'application/pdf' }));

    await submission.submit();

    expect(pushMock).toHaveBeenCalledWith({
      path: '/app/claims',
      query: { created: '42' },
    });
  });
});
