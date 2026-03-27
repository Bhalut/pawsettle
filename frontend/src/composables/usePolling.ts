import { onBeforeUnmount, ref, watch, type MaybeRefOrGetter, toValue } from 'vue';
import { isAbortError } from '../api/client';

const MAX_CONSECUTIVE_FAILURES = 5;

export function usePolling(
  callback: (signal: AbortSignal) => Promise<void> | void,
  intervalMs: number,
  enabled: MaybeRefOrGetter<boolean> = true,
  immediate = false,
) {
  let timer: number | null = null;
  let controller: AbortController | null = null;
  let consecutiveFailures = 0;

  const pollError = ref(false);

  async function tick() {
    controller?.abort();
    controller = new AbortController();
    try {
      await callback(controller.signal);
      consecutiveFailures = 0;
      pollError.value = false;
    } catch (error: unknown) {
      if (isAbortError(error)) return;
      consecutiveFailures++;
      if (consecutiveFailures >= MAX_CONSECUTIVE_FAILURES) {
        pollError.value = true;
        stop();
      }
    }
  }

  function stop() {
    if (timer !== null) {
      window.clearInterval(timer);
      timer = null;
    }
    controller?.abort();
    controller = null;
  }

  function start() {
    stop();
    consecutiveFailures = 0;
    pollError.value = false;
    if (immediate) {
      void tick();
    }
    timer = window.setInterval(() => {
      void tick();
    }, intervalMs);
  }

  watch(
    () => toValue(enabled),
    (isEnabled) => {
      if (isEnabled) {
        start();
      } else {
        stop();
      }
    },
    { immediate: true },
  );

  onBeforeUnmount(stop);

  return {
    start,
    stop,
    tick,
    pollError,
  };
}
