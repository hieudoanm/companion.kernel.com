# 11 — Deployment

## Desktop application

The desktop application is a Python package under `packages/apps/cross/qt`.
It can run from source:

```bash
cd packages/apps/cross/qt
uv sync --group dev
uv run kernel-companion
```

Or install as a local uv tool:

```bash
scripts/install-local.sh --desktop
kernel-companion
```

The curl installer downloads a repository archive and delegates to the local
installer. No platform-specific signed desktop bundle is currently published.

## Landing site

The landing deploys continuously to GitHub Pages through `ci-landing.yaml` when
landing-related changes land on `master`:

<https://hieudoanm.github.io/companion.kernel.com/>

It is a static export. Production `basePath` and `assetPrefix` are
`/companion.kernel.com`.

## Release posture

The repository does not currently publish versioned desktop artifacts. Before a
release process is introduced, hardware validation, packaging, signing, and
support expectations need explicit design. Landing updates do not require a
versioned release.
