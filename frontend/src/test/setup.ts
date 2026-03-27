import { afterEach, vi } from 'vitest';

const storage = (() => {
  let store: Record<string, string> = {};

  return {
    getItem(key: string) {
      return key in store ? store[key] : null;
    },
    setItem(key: string, value: string) {
      store[key] = value;
    },
    removeItem(key: string) {
      delete store[key];
    },
    clear() {
      store = {};
    },
  };
})();

Object.defineProperty(window, 'scrollTo', {
  value: vi.fn(),
  writable: true,
});

Object.defineProperty(window, 'localStorage', {
  value: storage,
  writable: true,
});

afterEach(() => {
  window.localStorage.clear();
  vi.clearAllMocks();
});
