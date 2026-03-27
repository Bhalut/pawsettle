import { defineStore } from 'pinia';
import { fetchProfileRequest, loginRequest, logoutRequest, registerRequest } from '../api/auth';
import type {
  UserRole,
  UserProfile,
  LoginPayload,
  NoticeMessage,
  RegisterPayload,
} from '../api/contracts';

let bootstrapPromise: Promise<void> | null = null;

/**
 * Pinia store for managing authentication state and user sessions.
 * 
 * This store handles user profile fetching, login/logout flows, and
 * provides reactive access to user roles and permissions across the application.
 */
export const useAuthStore = defineStore('auth', {
  state: () => ({
    /** Current authenticated user profile or null if guest. */
    user: null as UserProfile | null,
    /** Whether the initial auth check has completed. */
    bootstrapped: false,
    /** Global notification or alert message. */
    notice: null as NoticeMessage | null,
  }),
  getters: {
    /** Returns true if a user session is active. */
    isAuthenticated: (state) => Boolean(state.user),
    /** Returns the current user's role identifier. */
    role: (state) => state.user?.role ?? null,
    /** Returns true if the user has Support or Admin privileges. */
    isStaff: (state) => state.user?.role === 'SUPPORT' || state.user?.role === 'ADMIN',
    /** Returns the most appropriate display name for the user. */
    displayName: (state) => {
      const firstName = state.user?.first_name?.trim();
      const lastName = state.user?.last_name?.trim();
      const name = [firstName, lastName].filter(Boolean).join(' ').trim();
      return name || state.user?.email || 'Guest';
    },
    /** Suggests the default home route based on the user's role. */
    homeRoute: (state) => {
      if (state.user?.role === 'SUPPORT' || state.user?.role === 'ADMIN') {
        return '/app/support/claims';
      }
      return '/app';
    },
  },
  actions: {
    /**
     * Initializes the auth store by fetching the current user profile.
     * Prevents multiple concurrent initialization requests.
     */
    async initialize() {
      if (this.bootstrapped) return;
      if (bootstrapPromise) return bootstrapPromise;

      bootstrapPromise = (async () => {
        try {
          await this.fetchProfile();
        } catch {
          this.user = null;
        } finally {
          this.bootstrapped = true;
        }
      })().finally(() => {
        bootstrapPromise = null;
      });

      return bootstrapPromise;
    },

    /**
     * Authenticates a user with the provided credentials.
     * @param credentials Login payload containing email and password.
     */
    async login(credentials: LoginPayload) {
      await loginRequest(credentials);
      await this.fetchProfile();
      this.setNotice({
        tone: 'success',
        message: `Welcome back, ${this.displayName}.`,
      });
    },

    /**
     * Registers a new user account.
     * @param payload Registration data.
     */
    async register(payload: RegisterPayload) {
      await registerRequest(payload);
      this.setNotice({
        tone: 'info',
        message: 'Account created. Log in to continue.',
      });
    },

    /** Fetches the latest user profile from the API. */
    async fetchProfile() {
      const profile = await fetchProfileRequest();
      this.user = profile;
      return profile;
    },

    /** Terminates the current user session and clears local state. */
    async logout() {
      try {
        await logoutRequest();
      } catch {
        // Fallback: clear state even if API call fails
      }
      this.user = null;
      this.setNotice({
        tone: 'info',
        message: 'You have been signed out.',
      });
    },

    /** Checks if the current user has any of the specified roles. */
    hasAnyRole(roles: UserRole[]) {
      return Boolean(this.user?.role && roles.includes(this.user.role));
    },

    /** Sets a global notification message. */
    setNotice(notice: NoticeMessage | null) {
      this.notice = notice;
    },

    /** Clears the current global notification. */
    clearNotice() {
      this.notice = null;
    },
  },
});
