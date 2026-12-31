# Kernel Companion releases

No versioned binary release process is currently published.

The landing site deploys continuously to GitHub Pages and always reflects the
relevant `master` state:

<https://hieudoanm.github.io/companion.kernel.com/>

The desktop application currently runs from source or as a locally installed
`uv` tool:

```bash
scripts/install-local.sh --desktop
kernel-companion
```

Before tagged desktop releases are introduced, the repository needs explicit
hardware-validation evidence, packaging/signing decisions, support expectations,
and release notes that preserve the scientific guardrails documented in
`docs/13-research-appendix.md`.
