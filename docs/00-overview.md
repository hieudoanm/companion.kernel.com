# 00 — Overview

## Vision

Kernel Companion is an open, local-first desktop workstation for inspecting
Kernel Flow acquisition before, during, and after recording. It treats optical
moments, integrated EEG, sensor geometry, quality state, task events, and
portable archives as first-class implementation objects rather than hiding them
behind proprietary workflows.

The project is independent community software. It uses the public Kernel SDK
boundary but is not affiliated with Kernel, does not copy proprietary analysis,
and is not a medical or clinically validated product.

## Product principles

1. **Local-first.** Recording controls, visualization, quality review, export,
   archive inspection, and settings work without a cloud account.
2. **Hardware-shaped without hardware.** Synthetic telemetry follows the Kernel
   stream contract closely enough for deterministic development, tests, and
   screenshots.
3. **Quality before interpretation.** Artifact state, coupling, retention,
   intermittent channels, flat/noisy EEG, and availability are visible before
   any derived summary is read.
4. **Open evidence.** Sessions export compressed arrays, TSV/JSON metadata,
   human-readable reports, and SNIRF 1.1 files that can be inspected outside
   the application.
5. **Bounded claims.** TD-fNIRS moment trends are not presented as validated
   HbO/HbR, cortical source localization, diagnosis, cognitive assessment, or
   neurofeedback.

## Target users

- Researchers and engineers evaluating Kernel Flow acquisition behavior.
- Developers building local analysis or interoperability tooling.
- Maintainers who need deterministic UI, export, and quality-regression tests.
- Reviewers who need the implementation status and scientific boundaries to be
  inspectable without marketing language.

## Scope

| In scope                                   | Out of scope                                         |
| ------------------------------------------ | ---------------------------------------------------- |
| Kernel SDK/kortex acquisition boundary     | Medical or diagnostic output                         |
| Synthetic Kernel-shaped development stream | Validated HbO/HbR claims                             |
| Live optical and EEG visualization         | Cortical source localization                         |
| Artifact and quality monitoring            | Neurofeedback or closed-loop intervention            |
| Event timing and portable export           | Cloud synchronization or account services            |
| Static archive review                      | Real-time playback pretending to be live acquisition |
