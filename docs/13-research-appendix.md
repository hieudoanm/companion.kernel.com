# 13 — Research appendix

## Scientific boundaries

Kernel Flow TD-fNIRS moments require careful interpretation. This project
visualizes moment trends and quality heuristics but does **not** claim that they
are validated oxyhemoglobin or deoxyhemoglobin measurements.

Current visualizations are sensor-space and probe-space diagnostics. They are
not anatomical registration, cortical reconstruction, or source localization.

Artifact detection is not artifact correction. Quality events identify periods
that deserve caution; they do not clean or repair the underlying data.

## EEG interpretation

EEG band-power summaries are transparent spectral descriptors. They are not
diagnostic biomarkers, cognitive assessments, or measurements of thoughts,
emotions, productivity, or clinical state.

## Validation posture

A displayed value is acceptable only if a reviewer can trace it to:

1. recorded or synthetic telemetry;
2. documented channel and timing metadata;
3. a deterministic Python computation;
4. explicit quality context; and
5. export provenance.

Hardware validation remains a separate milestone. Synthetic and archive tests
prove software behavior, not physiological validity.

## Data ethics

Human neuroimaging data is sensitive. Session metadata fields are local and
operator-controlled. Do not commit subject-level data, raw recordings, or
identifying notes to the repository. Use de-identified, consented data only.
