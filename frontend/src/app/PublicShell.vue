<template>
  <div class="public-shell">
    <div class="public-shell__bg-glow" />
    <main class="public-shell__hero">
      <div class="public-shell__copy animate-slide-up">
        <div class="eyebrow-wrapper">
          <span class="eyebrow">Pet Insurance Platform</span>
        </div>
        <h1>
          Claims processing,<br />
          <span class="text-gradient">made effortless.</span>
        </h1>
        <p class="lead">
          Submit invoices, track reimbursements in real-time, and get faster resolutions &mdash; all in one place.
        </p>

        <div class="feature-grid">
          <div class="feature-card">
            <div class="feature-card__icon-box">
              <svg class="feature-card__icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 2L2 7l10 5 10-5-10-5z"/><path d="M2 17l10 5 10-5"/><path d="M2 12l10 5 10-5"/></svg>
            </div>
            <div>
              <span class="feature-card__title">For pet owners</span>
              <p class="feature-card__copy">Register pets, submit invoices, and follow every claim from submission to settlement.</p>
            </div>
          </div>
          <div class="feature-card">
            <div class="feature-card__icon-box">
              <svg class="feature-card__icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2"/><rect x="9" y="3" width="6" height="4" rx="1"/><path d="M9 14l2 2 4-4"/></svg>
            </div>
            <div>
              <span class="feature-card__title">For support teams</span>
              <p class="feature-card__copy">Review, approve, or reject claims with a purpose-built queue and keyboard shortcuts.</p>
            </div>
          </div>
        </div>

        <div class="trust-signals">
          <div class="trust-item">
            <span class="trust-value">60s</span>
            <span class="trust-label">avg. processing</span>
          </div>
          <div class="trust-divider"></div>
          <div class="trust-item">
            <span class="trust-value">SHA-256</span>
            <span class="trust-label">invoice dedup</span>
          </div>
          <div class="trust-divider"></div>
          <div class="trust-item">
            <span class="trust-value">Real-time</span>
            <span class="trust-label">status tracking</span>
          </div>
        </div>
      </div>

      <div class="public-shell__panel-wrapper animate-pop-in">
        <div class="public-shell__panel">
          <slot />
        </div>
      </div>
    </main>
  </div>
</template>

<script setup lang="ts"></script>

<style scoped>
.text-gradient {
  background: linear-gradient(135deg, #ffffff 0%, #a5b4fc 50%, #c084fc 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.public-shell__bg-glow {
  position: absolute;
  top: -10%;
  left: -10%;
  width: 120%;
  height: 120%;
  background: radial-gradient(circle at 20% 20%, rgba(99, 102, 241, 0.15) 0%, transparent 40%),
              radial-gradient(circle at 80% 80%, rgba(139, 92, 246, 0.15) 0%, transparent 40%);
  z-index: 0;
  pointer-events: none;
}

.eyebrow-wrapper {
  display: inline-flex;
  padding: 0.3rem 0.875rem;
  background: rgba(255, 255, 255, 0.06);
  border: 1px solid rgba(255, 255, 255, 0.12);
  border-radius: var(--ps-radius-full);
  margin-bottom: var(--ps-space-2);
}

.eyebrow {
  font-size: 0.8125rem;
  font-weight: 600;
  letter-spacing: 0.04em;
  color: rgba(165, 180, 252, 0.9);
}

.feature-grid {
  display: grid;
  gap: var(--ps-space-4);
  margin-top: var(--ps-space-2);
}

.feature-card {
  display: flex;
  gap: var(--ps-space-4);
  padding: var(--ps-space-5);
  background: rgba(255, 255, 255, 0.04);
  border: 1px solid rgba(255, 255, 255, 0.08);
  border-radius: var(--ps-radius-lg);
  transition: all var(--ps-transition-base);
}

.feature-card:hover {
  background: rgba(255, 255, 255, 0.07);
  border-color: rgba(255, 255, 255, 0.16);
  transform: translateX(4px);
}

.feature-card__icon-box {
  width: 2.5rem;
  height: 2.5rem;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: var(--ps-radius-md);
  background: rgba(99, 102, 241, 0.15);
  flex-shrink: 0;
}

.feature-card__icon {
  width: 1.25rem;
  height: 1.25rem;
  color: #a5b4fc;
}

.feature-card__title {
  display: block;
  font-weight: 600;
  font-size: 0.9375rem;
  color: white;
  margin-bottom: 0.25rem;
}

.feature-card__copy {
  font-size: 0.875rem;
  color: rgba(255, 255, 255, 0.55);
  line-height: 1.5;
}

.trust-signals {
  display: flex;
  align-items: center;
  gap: var(--ps-space-5);
  margin-top: var(--ps-space-6);
  padding-top: var(--ps-space-6);
  border-top: 1px solid rgba(255, 255, 255, 0.08);
}

.trust-item {
  display: flex;
  flex-direction: column;
  gap: 0.125rem;
}

.trust-value {
  font-family: var(--ps-font-display);
  font-size: 1.125rem;
  font-weight: 800;
  color: white;
  letter-spacing: -0.02em;
}

.trust-label {
  font-size: 0.75rem;
  color: rgba(255, 255, 255, 0.45);
  font-weight: 500;
}

.trust-divider {
  width: 1px;
  height: 2rem;
  background: rgba(255, 255, 255, 0.12);
}

.public-shell__panel-wrapper {
  position: relative;
}

.public-shell__panel-wrapper::before {
  content: '';
  position: absolute;
  top: -20px;
  left: -20px;
  right: -20px;
  bottom: -20px;
  background: radial-gradient(circle at center, rgba(99, 102, 241, 0.15) 0%, transparent 70%);
  z-index: -1;
  filter: blur(40px);
}

@media (max-width: 768px) {
  .trust-signals {
    flex-wrap: wrap;
    gap: var(--ps-space-4);
  }
  .trust-divider {
    display: none;
  }
}
</style>
