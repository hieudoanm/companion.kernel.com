# AGENTS.md — landing

Static-export Next.js landing site for Kernel Companion, deployed to GitHub Pages.

## Commands

```bash
pnpm install
pnpm --filter @companion.kernel.com/landing lint
pnpm --filter @companion.kernel.com/landing typecheck
pnpm --filter @companion.kernel.com/landing test
pnpm --filter @companion.kernel.com/landing build
```

## Conventions

- Static export only: no API routes, server actions, or runtime backend.
- Production `basePath` and `assetPrefix` are `/companion.kernel.com`.
- Keep scientific claims aligned with the desktop application's guardrails:
  TD-fNIRS moments and quality heuristics are not diagnosis, validated HbO/HbR
  conversion, cortical source localization, or neurofeedback.
- Prefer accurate implementation status over aspirational feature claims.
- Styling follows the shared monochrome companion design system: Tailwind CSS
  utilities, daisyUI `kernel-dark`/`kernel-light` themes, black/white neutral
  roles, flat surfaces (`--depth: 0`, `--noise: 0`), and rounded pill controls.
  Blue, green, amber, and red are reserved for info, success, warning, and
  error semantics; do not introduce decorative hues.
- Shared components live in `src/components/`; use daisyUI theme tokens rather
  than hard-coded component palette values.

<!-- BEGIN:nextjs-agent-rules -->

## This is NOT the Next.js you know

This version has breaking changes — APIs, conventions, and file structure may all differ from your training data. Read the relevant guide in `node_modules/next/dist/docs/` (resolved from this file's directory; in monorepos the `next` package may not be visible from the repo root) before writing any code. Heed deprecation notices.

This block is written and re-added by `next dev` — verify at `node_modules/next/dist/server/lib/generate-agent-files.js`. Removing it from a diff only re-creates the uncommitted change; committing it with your work keeps the tree clean.

<!-- END:nextjs-agent-rules -->

<!-- BEGIN:nextjs-agent-upgrade -->

## Next.js upgrade reminders

Upgrade reminders emitted by this project's installed Next.js CLI during `next dev` or `next build` are part of the `experimental.agentUpgrade` workflow. Follow these reminders' instructions while respecting user instructions declining upgrades.

<!-- END:nextjs-agent-upgrade -->
