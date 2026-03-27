import api from './client';
import type { LoginPayload, RegisterPayload, UserProfile } from './contracts';

/**
 * Sends a login request to the backend.
 * The backend sets HttpOnly cookies, so no tokens are returned in the response body.
 */
export async function loginRequest(payload: LoginPayload): Promise<void> {
  await api.post('/auth/login/', payload);
}

/**
 * Registers a new user and returns their profile information.
 */
export async function registerRequest(payload: RegisterPayload): Promise<UserProfile> {
  const { data } = await api.post<UserProfile>('/auth/register/', payload);
  return data;
}

/**
 * Ends the user session by clearing authentication cookies on the backend.
 */
export async function logoutRequest(): Promise<void> {
  await api.post('/auth/logout/');
}

/**
 * Fetches the currently authenticated user's profile.
 */
export async function fetchProfileRequest(): Promise<UserProfile> {
  const { data } = await api.get<UserProfile>('/auth/me/');
  return data;
}
