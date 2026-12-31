'use client';

import type { FC } from 'react';

export const THEME_STORAGE_KEY = 'kernel-companion-theme';
export const LIGHT_THEME = 'kernel-light';
export const DARK_THEME = 'kernel-dark';

const toggleTheme = () => {
  const root = document.documentElement;
  const next = root.dataset.theme === DARK_THEME ? LIGHT_THEME : DARK_THEME;
  root.setAttribute('data-theme', next);
  try {
    localStorage.setItem(THEME_STORAGE_KEY, next);
  } catch {
    // Storage can be unavailable in private browsing; the session theme still changes.
  }
};

const ThemeToggle: FC<{ className?: string }> = ({ className }) => (
  <button
    type="button"
    onClick={toggleTheme}
    aria-label="Toggle dark mode"
    title="Toggle dark mode"
    className={className ?? 'btn btn-ghost btn-sm btn-square'}
  >
    <svg
      className="theme-icon-moon h-4 w-4"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="2"
      aria-hidden="true"
    >
      <path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8Z" />
    </svg>
    <svg
      className="theme-icon-sun h-4 w-4"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="2"
      aria-hidden="true"
    >
      <circle cx="12" cy="12" r="4" />
      <path d="M12 2v2m0 16v2M4.9 4.9l1.4 1.4m11.4 11.4 1.4 1.4M2 12h2m16 0h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4" />
    </svg>
  </button>
);

export default ThemeToggle;
