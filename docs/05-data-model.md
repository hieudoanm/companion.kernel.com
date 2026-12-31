# 05 — Data model

## Telemetry model

Kernel streams are not sample-aligned across modalities. The application keeps
separate optical, EEG, retained-quality, and event clocks.

| Concept          | Representation                                                              |
| ---------------- | --------------------------------------------------------------------------- |
| Optical chunk    | time × channel × wavelength × moment                                        |
| EEG chunk        | time × EEG channel                                                          |
| Retained quality | per-optical-channel retention/quality samples                               |
| Events           | UNIX time, active session time, device/stream time, source, label, metadata |
| Active time      | acquisition time excluding paused intervals                                 |

## Optical channel metadata

Each logical optical measurement can carry:

- source and detector indices;
- source/detector positions in millimetres;
- source-detector separation;
- wavelength indices and nominal wavelengths;
- Kernel module assignment;
- long/short separation class;
- valid-link, availability, and intermittent state.

Coordinates are sensor-space/probe coordinates. They are not anatomical
coordinates and do not imply cortical source localization.

## Export archive

A session export includes combinations of:

- compressed NumPy telemetry;
- `channels.tsv` channel inventory;
- `events.json` complete timing model;
- `summary.json` acquisition and quality metadata;
- human-readable report text;
- SNIRF 1.1 output;
- trend arrays used for static archive review.

## SNIRF mapping

TD-fNIRS moments are encoded with `dataType = 301` rather than being mislabeled
as hemoglobin concentration. Moment 0, moment 1, and moment 2 are represented at
two nominal wavelengths. Probe geometry, measurement-list mappings, stim events,
and EEG auxiliary channels are included where available.
