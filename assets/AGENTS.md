# Asset notes

`assets/branding/svg/` contains the editable vector masters. Generated rasters
live in `assets/branding/png/` and package `public/` directories; do not edit
generated files directly.

## Conventions

- Keep the mark flat and geometric; use a monochrome dark tile, white primary trace, gray secondary
  trace, and neutral grid palette.
- The mark is original to Kernel Companion: abstract TD-fNIRS/EEG traces and
  optical measurement nodes. Do not copy Kernel trademarks, logos, product
  photography, or brand assets.
- `logo.svg` is the canonical app mark; `favicon.svg`, `square.svg`, and
  `og.svg` are derived layouts.
- Run `assets/svg-to-png.sh` and `assets/sync-assets.sh` after changing a
  vector master.
