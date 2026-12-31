# assets/

Canonical branding asset pipeline for Kernel Companion.

## Layout

```text
assets/
├── branding/
│   ├── svg/        # editable vector masters — edit these, never the PNGs
│   └── png/        # generated PNG renders (assets/svg-to-png.sh)
├── svg-to-png.sh   # every */svg/*.svg → sibling */png/*.png
└── sync-assets.sh  # branding → packages/landing/public/
```

## Workflow

1. Edit only the SVG masters under `branding/svg/`: `logo.svg`, `favicon.svg`,
   `square.svg`, and `og.svg`.
2. Regenerate preview rasters:

   ```bash
   assets/svg-to-png.sh
   ```

3. Sync package-facing assets:

   ```bash
   assets/sync-assets.sh
   ```

   This copies SVGs into `packages/landing/public/` and renders `logo.png`,
   `icon-192.png`, `icon-512.png`, `apple-touch-icon.png`, `og.png`, and
   `favicon.ico` when ImageMagick is available.

Requires `rsvg-convert` (librsvg). `magick` (ImageMagick) is required only for
multi-resolution `favicon.ico` generation. Commit regenerated rasters together
with the SVG change.

## Branding rules

- Keep the mark original, flat, geometric, and monochrome.
- Use black/white neutral contrast for the primary identity. In product
  interfaces, reserve blue, green, amber, and red strictly for info, success,
  warning, and error semantics.
- The abstract traces and optical nodes represent TD-fNIRS/EEG measurement
  structure without copying Kernel trademarks, logos, photography, or product
  artwork.
- Do not hand-edit generated PNG/ICO files.
