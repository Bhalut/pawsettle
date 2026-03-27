import { mount } from '@vue/test-utils';
import { describe, expect, it } from 'vitest';
import ClaimStatusTimeline from './ClaimStatusTimeline.vue';

describe('ClaimStatusTimeline', () => {
  it('renders processing as the active step', () => {
    const wrapper = mount(ClaimStatusTimeline, {
      props: { status: 'PROCESSING' },
    });

    expect(wrapper.findAll('.claim-status-timeline__step--active')).toHaveLength(1);
    expect(wrapper.text()).toContain('Validating invoice and checking coverage.');
  });

  it('renders in-review as the active step', () => {
    const wrapper = mount(ClaimStatusTimeline, {
      props: { status: 'IN_REVIEW' },
    });

    expect(wrapper.findAll('.claim-status-timeline__step--active')).toHaveLength(1);
    expect(wrapper.findAll('.claim-status-timeline__step--completed')).toHaveLength(1);
  });

  it('renders approved as a final state', () => {
    const wrapper = mount(ClaimStatusTimeline, {
      props: { status: 'APPROVED', reviewedAt: '2026-03-20T12:00:00Z' },
    });

    expect(wrapper.findAll('.claim-status-timeline__step--active')).toHaveLength(1);
    expect(wrapper.text()).toContain('Your reimbursement has been approved.');
  });

  it('renders rejected as a final state', () => {
    const wrapper = mount(ClaimStatusTimeline, {
      props: { status: 'REJECTED' },
    });

    expect(wrapper.findAll('.claim-status-timeline__step--active')).toHaveLength(1);
    expect(wrapper.text()).toContain('This claim was closed during validation.');
  });
});
