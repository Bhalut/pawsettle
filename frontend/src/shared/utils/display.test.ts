import { describe, expect, it } from 'vitest';
import { claimStatusLabel, claimStatusTone, formatDate, normalizeApiError } from './display';

describe('claim status display helpers', () => {
  it('maps approved claims to success semantics', () => {
    expect(claimStatusLabel('APPROVED')).toBe('Approved');
    expect(claimStatusTone('APPROVED')).toBe('success');
  });

  it('maps in-review claims to review semantics', () => {
    expect(claimStatusLabel('IN_REVIEW')).toBe('In Review');
    expect(claimStatusTone('IN_REVIEW')).toBe('review');
  });

  it('formats date-only values without shifting them by timezone', () => {
    expect(formatDate('2026-03-26')).toBe('Mar 26, 2026');
  });
});

describe('normalizeApiError', () => {
  it('extracts message and field errors from standard API envelope', () => {
    const error = {
      response: {
        status: 400,
        data: {
          code: 'validation_error',
          message: 'Validation failed.',
          details: { amount: ['Amount must be greater than zero.'] },
        },
      },
    };
    const result = normalizeApiError(error);
    expect(result.status).toBe(400);
    expect(result.message).toBe('Validation failed.');
    expect(result.fieldErrors.amount).toEqual(['Amount must be greater than zero.']);
  });

  it('extracts field errors from top-level arrays', () => {
    const error = {
      response: {
        status: 400,
        data: { email: ['A user with this email already exists.'] },
      },
    };
    const result = normalizeApiError(error);
    expect(result.fieldErrors.email).toEqual(['A user with this email already exists.']);
    expect(result.message).toBe('A user with this email already exists.');
  });

  it('handles network errors (no response, request sent)', () => {
    const error = {
      request: new XMLHttpRequest(),
      code: 'ERR_NETWORK',
      message: 'Network Error',
    };
    const result = normalizeApiError(error);
    expect(result.message).toBe('Unable to reach the server. Check your connection and try again.');
    expect(result.fieldErrors).toEqual({});
    expect(result.status).toBeUndefined();
  });

  it('handles timeout errors', () => {
    const error = {
      request: new XMLHttpRequest(),
      code: 'ECONNABORTED',
      message: 'timeout of 30000ms exceeded',
    };
    const result = normalizeApiError(error);
    expect(result.message).toBe('Unable to reach the server. Check your connection and try again.');
  });

  it('handles no-response errors without network code', () => {
    const error = { request: new XMLHttpRequest() };
    const result = normalizeApiError(error);
    expect(result.message).toBe('No response from the server. Please try again later.');
  });

  it('handles null or non-object errors gracefully', () => {
    expect(normalizeApiError(null).message).toBe('Something went wrong. Please try again.');
    expect(normalizeApiError(undefined).message).toBe('Something went wrong. Please try again.');
    expect(normalizeApiError('string error').message).toBe('Something went wrong. Please try again.');
  });

  it('provides user-friendly fallback for HTTP status codes', () => {
    expect(normalizeApiError({ response: { status: 401, data: {} } }).message).toBe(
      'Your session has expired. Please sign in again.',
    );
    expect(normalizeApiError({ response: { status: 403, data: {} } }).message).toBe(
      'You do not have permission to perform this action.',
    );
    expect(normalizeApiError({ response: { status: 404, data: {} } }).message).toBe(
      'The requested resource was not found.',
    );
    expect(normalizeApiError({ response: { status: 429, data: {} } }).message).toBe(
      'Too many requests. Please wait a moment and try again.',
    );
    expect(normalizeApiError({ response: { status: 500, data: {} } }).message).toBe(
      'A server error occurred. Please try again later.',
    );
    expect(normalizeApiError({ response: { status: 503, data: {} } }).message).toBe(
      'A server error occurred. Please try again later.',
    );
  });

  it('extracts message from string payload', () => {
    const error = {
      response: { status: 500, data: 'Internal Server Error' },
    };
    const result = normalizeApiError(error);
    expect(result.message).toBe('Internal Server Error');
  });

  it('handles conflict error (409) with detail field', () => {
    const error = {
      response: {
        status: 409,
        data: {
          code: 'duplicate_invoice',
          detail: 'This invoice has already been submitted.',
          details: { invoice: ['An existing claim already uses this invoice.'] },
        },
      },
    };
    const result = normalizeApiError(error);
    expect(result.status).toBe(409);
    expect(result.message).toBe('This invoice has already been submitted.');
    expect(result.fieldErrors.invoice).toEqual([
      'An existing claim already uses this invoice.',
    ]);
  });
});
