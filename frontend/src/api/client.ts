import axios, { AxiosError, type InternalAxiosRequestConfig } from 'axios';

/**
 * Cookie-based API client.
 *
 * Tokens are stored in HttpOnly cookies by the backend - the frontend
 * never touches them directly. `withCredentials: true` tells the browser
 * to include cookies on cross-origin requests.
 */

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000/api',
  withCredentials: true,
  timeout: 30_000,
});

api.interceptors.response.use(
  (response) => response,
  async (error: unknown) => {
    const axiosError = error as AxiosError;
    const originalRequest = axiosError.config as
      | (InternalAxiosRequestConfig & { _retry?: boolean })
      | undefined;

    // Network errors (no response from server) — do not attempt token refresh
    if (!axiosError.response || !originalRequest) {
      return Promise.reject(error);
    }

    if (axiosError.response.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true;

      if (!originalRequest.url?.includes('/auth/refresh/')) {
        try {
          // Refresh is cookie-based - no body needed, browser sends the cookie.
          await axios.post(
            `${api.defaults.baseURL}/auth/refresh/`,
            {},
            { withCredentials: true },
          );
          return api(originalRequest);
        } catch {
          if (window.location.pathname !== '/login') {
            window.location.href = '/login';
          }
          return Promise.reject(error);
        }
      }

      if (window.location.pathname !== '/login') {
        window.location.href = '/login';
      }
    }

    return Promise.reject(error);
  },
);

export function isAbortError(error: unknown): boolean {
  if (axios.isCancel(error)) return true;
  if (error instanceof DOMException && error.name === 'AbortError') return true;
  return false;
}

export default api;
