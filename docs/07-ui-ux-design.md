# 07 — UI/UX design

## Shared design language

The desktop and landing presentation follow the same companion-repository
language:

- dark-first technical workspace with an accessible light theme;
- black/white monochrome base, primary, secondary, accent, and neutral roles;
- reserved semantic hues only for info, success, warning, and error states;
- compact scientific typography, rounded cards, blurred navigation, and subtle
  grid/signal motifs;
- implementation status and guardrails visible rather than buried.

## Qt desktop

The Qt application uses monochrome semantic design tokens in
`controllers/theme.py`, with separate dark/light palettes. Application chrome,
focus/selection state, meters, and data series use black/white neutral roles;
blue, green, amber, and red are reserved for info, success, warning, and error
semantics. QML components consume those tokens instead of hard-coding
independent palettes.

The desktop is organized into seven pages:

1. Live — acquisition control and immediate signal state;
2. Analysis — trends, events, and spectral/optical summaries;
3. Channels — optical-channel inventory and inspection;
4. Geometry — sensor-space module/probe review;
5. Quality — artifact, alert, and integrity review;
6. Archive — static export validation and review;
7. Settings — source, session metadata, export, theme, and wavelengths.

## Landing

The landing uses Tailwind CSS utilities with daisyUI light/dark themes. It
follows sibling companion repositories: sticky blurred navbar, theme toggle,
rounded pill buttons, large balanced headings, card grids, command panels,
scientific-guardrail sections, and demo screenshot links.
