import api from './client';
import type {
  Claim,
  ClaimStatus,
  ClaimPayload,
  PaginatedResponse,
  RejectClaimPayload,
  ApproveClaimPayload,
} from './contracts';

export interface ClaimQuery {
  status?: ClaimStatus;
  pet_id?: number;
}

export async function listClaimsRequest(query: ClaimQuery = {}, signal?: AbortSignal) {
  const { data } = await api.get<PaginatedResponse<Claim>>('/claims/', { params: query, signal });
  return data;
}

export async function listSupportClaimsRequest(query: ClaimQuery = {}, signal?: AbortSignal) {
  const { data } = await api.get<PaginatedResponse<Claim>>('/support/claims/', {
    params: query,
    signal,
  });
  return data;
}

export async function createClaimRequest(payload: ClaimPayload) {
  const formData = new FormData();
  formData.append('pet', String(payload.pet));
  formData.append('invoice_date', payload.invoice_date);
  formData.append('date_of_event', payload.date_of_event);
  formData.append('amount', payload.amount);
  formData.append('invoice', payload.invoice);

  const { data } = await api.post<Claim>('/claims/', formData, {
    headers: {
      'Idempotency-Key': crypto.randomUUID(),
      'Content-Type': undefined,
    },
  });

  return data;
}

export async function approveClaimRequest(id: number, payload: ApproveClaimPayload = {}) {
  const { data } = await api.post(`/support/claims/${id}/approve/`, payload);
  return data;
}

export async function rejectClaimRequest(id: number, payload: RejectClaimPayload) {
  const { data } = await api.post(`/support/claims/${id}/reject/`, payload);
  return data;
}
