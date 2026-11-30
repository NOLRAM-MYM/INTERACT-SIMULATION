/**
 * frontend/src/modules/shared/utils.js
 * =======================================
 * Global UI utilities: toast notifications, loading overlay.
 */

/**
 * Show a toast notification.
 * @param {string} message
 * @param {'success'|'error'|'info'} type
 * @param {number} duration — ms to display
 */
export function showToast(message, type = 'info', duration = 4000) {
  const container = document.getElementById('toast-container');
  if (!container) return;

  const toast = document.createElement('div');
  toast.className = `toast toast--${type}`;

  // Built with textContent rather than innerHTML: `message` is frequently a
  // server-supplied string (validation errors are echoed back through
  // describeApiError), and interpolating that into markup would let any HTML
  // the server returns execute in the page.
  const icon = document.createElement('span');
  icon.setAttribute('aria-hidden', 'true');
  icon.textContent = { success: '✓', error: '✕', info: 'ℹ' }[type] ?? 'ℹ';

  const text = document.createElement('span');
  text.textContent = message;

  toast.append(icon, text);
  container.appendChild(toast);

  setTimeout(() => {
    toast.style.animation = 'toast-in 0.3s ease reverse';
    setTimeout(() => toast.remove(), 300);
  }, duration);
}

/**
 * Show the full-page loading overlay.
 *
 * With no text, falls back to the active locale's "loading-computing" string
 * rather than hard-coded English. base.html's translation engine publishes
 * window.TRANSLATIONS and stores the chosen locale under 'app-language'; this
 * mirrors the behaviour the inline copy in base.html used to provide, so the
 * overlay stays localised now that this is the only implementation.
 *
 * @param {string} [text] — explicit label; omit to use the localised default
 */
export function showLoading(text) {
  const overlay = document.getElementById('loading-overlay');
  if (!overlay) return;

  const lang = localStorage.getItem('app-language') || 'pt';
  const fallback = window.TRANSLATIONS?.[lang]?.['loading-computing'] || 'Computing…';

  const label = document.getElementById('loading-text');
  if (label) label.textContent = text || fallback;

  overlay.hidden = false;
  overlay.setAttribute('aria-hidden', 'false');
}

/**
 * Hide the loading overlay.
 */
export function hideLoading() {
  const overlay = document.getElementById('loading-overlay');
  if (!overlay) return;
  overlay.hidden = true;
  overlay.setAttribute('aria-hidden', 'true');
}

const LOCALE_MAP = {
  pt: 'pt-BR',
  ja: 'ja-JP',
};

function resolveLocale(opts = {}) {
  if (opts.useLocale === false) return 'en-US';
  if (opts.locale) return opts.locale;
  if (opts.useLocale === true) {
    const raw = document.documentElement?.lang || localStorage.getItem('app-language') || '';
    const lang = raw.slice(0, 2).toLowerCase();
    return LOCALE_MAP[lang] || 'en-US';
  }
  return 'en-US';
}

/**
 * Format a finite number with thousands separators and fixed decimals.
 * @param {number|string|null|undefined} value
 * @param {number} [decimals=2]
 * @param {{locale?: string, useLocale?: boolean, fallback?: string, sciDigits?: number, largeDecimals?: number}} [opts]
 * @returns {string}
 */
export function formatNumber(value, decimals = 2, opts = {}) {
  const fallback = opts.fallback ?? '—';
  if (value === null || value === undefined || (typeof value === 'string' && value.trim() === '')) {
    return fallback;
  }
  const raw = Number(value);
  if (!Number.isFinite(raw)) return fallback;

  // Normalize -0 to 0 so zero always formats cleanly and never as "-0.00".
  const num = Object.is(raw, -0) ? 0 : raw;
  const parsedDecimals = Number(decimals);
  const d = Number.isFinite(parsedDecimals)
    ? Math.min(20, Math.max(0, Math.floor(parsedDecimals)))
    : 2;
  const locale = resolveLocale(opts);

  if (Math.abs(num) >= 1e6) return num.toExponential(opts.sciDigits ?? 3);
  if (Math.abs(num) >= 1000) {
    return num.toLocaleString(locale, { maximumFractionDigits: opts.largeDecimals ?? 0 });
  }
  if (opts.locale || opts.useLocale === true) {
    return num.toLocaleString(locale, {
      minimumFractionDigits: d,
      maximumFractionDigits: d,
      useGrouping: false,
    });
  }
  return num.toFixed(d);
}

/**
 * Format a finite number in scientific notation with the requested significant figures.
 * @param {number|string|null|undefined} value
 * @param {number} [sigFigs=3]
 * @param {string} [fallback='—']
 * @returns {string}
 */
export function formatSci(value, sigFigs = 3, fallback = '—') {
  if (value === null || value === undefined || (typeof value === 'string' && value.trim() === '')) {
    return fallback;
  }
  const num = Number(value);
  if (!Number.isFinite(num)) return fallback;
  if (num === 0) return '0';

  const figs = Math.min(21, Math.max(1, Math.floor(Number(sigFigs) || 3)));
  return num.toExponential(figs - 1);
}

/**
 * Re-apply the active translation to the whole page.
 *
 * Why a page module needs this: the template's inline i18n block merges the
 * page's dictionary and calls translatePage from a DOMContentLoaded listener
 * that is registered during parsing — i.e. before this module's listener. So
 * translatePage runs *before* the controllers have built their DOM, and any
 * markup they generate (KPI labels, headers, legends, table rows) would keep
 * its hard-coded default language.
 *
 * In the original single-script templates this could not happen: init() and
 * translatePage lived in the same handler, with translatePage last. Calling
 * this at the end of a module's boot restores that order.
 */
export function retranslate() {
  const lang = localStorage.getItem('app-language') || 'pt';
  window.translatePage?.(lang);
}

/**
 * Debounce a function call.
 * @param {Function} fn
 * @param {number} delay
 * @returns {Function}
 */
export function debounce(fn, delay) {
  let timer;
  return (...args) => {
    clearTimeout(timer);
    timer = setTimeout(() => fn(...args), delay);
  };
}
