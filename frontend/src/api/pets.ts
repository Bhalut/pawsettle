import api from './client';
import type { PaginatedResponse, Pet, PetPayload } from './contracts';

export async function listPetsRequest(signal?: AbortSignal) {
  const { data } = await api.get<PaginatedResponse<Pet>>('/pets/', { signal });
  return data;
}

export async function getPetRequest(id: number) {
  const { data } = await api.get<Pet>(`/pets/${id}/`);
  return data;
}

export async function createPetRequest(payload: PetPayload) {
  const { data } = await api.post<Pet>('/pets/', payload);
  return data;
}

export async function updatePetRequest(id: number, payload: PetPayload) {
  const { data } = await api.put<Pet>(`/pets/${id}/`, payload);
  return data;
}

export async function deletePetRequest(id: number) {
  await api.delete(`/pets/${id}/`);
}
