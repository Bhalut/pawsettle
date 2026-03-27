import type { ClaimStatus, PetSpecies, UserRole } from '../../api/contracts';

export interface NormalizedApiError {
  status?: number;
  message: string;
  fieldErrors: Record<string, string[]>;
}

function parseDisplayDate(value: string) {
  if (/^\d{4}-\d{2}-\d{2}$/.test(value)) {
    return new Date(`${value}T00:00:00`);
  }

  return new Date(value);
}

export function formatDate(value?: string | null) {
  if (!value) {
    return '-';
  }

  const date = parseDisplayDate(value);
  if (Number.isNaN(date.getTime())) {
    return value;
  }

  return new Intl.DateTimeFormat('en', {
    month: 'short',
    day: '2-digit',
    year: 'numeric',
  }).format(date);
}

export function todayIsoDate() {
  const now = new Date();
  const offsetMinutes = now.getTimezoneOffset();
  const localTime = new Date(now.getTime() - offsetMinutes * 60_000);
  return localTime.toISOString().slice(0, 10);
}

export function addDaysToDateString(value: string, days: number) {
  const parsed = new Date(`${value}T00:00:00Z`);
  if (Number.isNaN(parsed.getTime())) {
    return value;
  }

  parsed.setUTCDate(parsed.getUTCDate() + days);
  return parsed.toISOString().slice(0, 10);
}

export function formatDateTime(value?: string | null) {
  if (!value) {
    return '-';
  }

  const date = new Date(value);
  if (Number.isNaN(date.getTime())) {
    return value;
  }

  return new Intl.DateTimeFormat('en', {
    month: 'short',
    day: '2-digit',
    year: 'numeric',
    hour: 'numeric',
    minute: '2-digit',
  }).format(date);
}

export function formatCurrency(value?: string | number | null) {
  if (value === null || value === undefined || value === '') {
    return '-';
  }

  const amount = typeof value === 'number' ? value : Number(value);
  if (Number.isNaN(amount)) {
    return String(value);
  }

  return new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency: 'USD',
  }).format(amount);
}

export function claimStatusLabel(status: ClaimStatus) {
  switch (status) {
    case 'SUBMITTED':
      return 'Submitted';
    case 'PROCESSING':
      return 'Processing';
    case 'IN_REVIEW':
      return 'In Review';
    case 'APPROVED':
      return 'Approved';
    case 'REJECTED':
      return 'Rejected';
    default:
      return status;
  }
}

export function claimStatusTone(status: ClaimStatus) {
  switch (status) {
    case 'PROCESSING':
      return 'warning';
    case 'IN_REVIEW':
      return 'review';
    case 'APPROVED':
      return 'success';
    case 'REJECTED':
      return 'danger';
    case 'SUBMITTED':
    default:
      return 'neutral';
  }
}

export function roleLabel(role?: UserRole | null) {
  switch (role) {
    case 'SUPPORT':
      return 'Support';
    case 'ADMIN':
      return 'Admin';
    case 'CUSTOMER':
      return 'Customer';
    default:
      return 'Guest';
  }
}

export function roleTone(role?: UserRole | null) {
  switch (role) {
    case 'SUPPORT':
      return 'review';
    case 'ADMIN':
      return 'success';
    case 'CUSTOMER':
    default:
      return 'brand';
  }
}

export function speciesLabel(species: PetSpecies) {
  switch (species) {
    case 'DOG':
      return 'Dog';
    case 'CAT':
      return 'Cat';
    case 'OTHER':
    default:
      return 'Other';
  }
}

export function normalizeApiError(error: unknown): NormalizedApiError {
  if (typeof error !== 'object' || error === null) {
    return {
      message: 'Something went wrong. Please try again.',
      fieldErrors: {},
    };
  }

  // Network errors (server unreachable, DNS failure, CORS, timeout)
  const axiosLike = error as {
    response?: { status?: number; data?: unknown };
    request?: unknown;
    code?: string;
    message?: string;
  };

  if (!axiosLike.response && axiosLike.request) {
    if (axiosLike.code === 'ECONNABORTED' || axiosLike.code === 'ERR_NETWORK') {
      return {
        message: 'Unable to reach the server. Check your connection and try again.',
        fieldErrors: {},
      };
    }
    return {
      message: 'No response from the server. Please try again later.',
      fieldErrors: {},
    };
  }

  const response = axiosLike.response;
  const payload = response?.data;

  const fieldErrors: Record<string, string[]> = {};
  let message = 'Something went wrong.';

  // HTTP status-specific fallback messages
  if (response?.status) {
    switch (response.status) {
      case 401:
        message = 'Your session has expired. Please sign in again.';
        break;
      case 403:
        message = 'You do not have permission to perform this action.';
        break;
      case 404:
        message = 'The requested resource was not found.';
        break;
      case 409:
        message = 'This request conflicts with existing data.';
        break;
      case 429:
        message = 'Too many requests. Please wait a moment and try again.';
        break;
      case 500:
      case 502:
      case 503:
        message = 'A server error occurred. Please try again later.';
        break;
    }
  }

  if (payload && typeof payload === 'object') {
    const record = payload as Record<string, unknown>;
    const details =
      record.details && typeof record.details === 'object' && !Array.isArray(record.details)
        ? (record.details as Record<string, unknown>)
        : null;

    // Extract primary message from the response body
    if (typeof record.detail === 'string') {
      message = record.detail;
    } else if (typeof record.message === 'string') {
      message = record.message;
    } else if (typeof record.error === 'string') {
      message = record.error;
    } else if (Array.isArray(record.non_field_errors) && record.non_field_errors[0]) {
      message = String(record.non_field_errors[0]);
    } else if (typeof record.non_field_errors === 'string') {
      message = record.non_field_errors;
    }

    // Extract field-level errors from root
    for (const [key, value] of Object.entries(record)) {
      if (Array.isArray(value) && value.every((item) => typeof item === 'string')) {
        fieldErrors[key] = value as string[];
        if (message === 'Something went wrong.' && value[0]) {
          message = value[0];
        }
      }
    }

    // Extract field-level errors from nested `details` envelope
    if (details) {
      for (const [key, value] of Object.entries(details)) {
        if (Array.isArray(value) && value.every((item) => typeof item === 'string')) {
          fieldErrors[key] = value as string[];
          if (message === 'Something went wrong.' && value[0]) {
            message = value[0];
          }
        }
      }
    }
  } else if (typeof payload === 'string' && payload.length > 0 && payload.length < 500) {
    message = payload;
  }

  return {
    status: response?.status,
    message,
    fieldErrors,
  };
}
