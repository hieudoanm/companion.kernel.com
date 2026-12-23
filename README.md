# kernel.cognitive.aging.fm

Leakage-aware benchmarking and time-domain fNIRS (TD-fNIRS) representation learning for the
[Kernel Cognitive Aging dataset](https://huggingface.co/datasets/KernelCo/cognitive-aging)
([OpenNeuro ds009191](https://openneuro.org/datasets/ds009191/versions/1.0.1)).

The project is designed for machines that cannot store the full dataset. It separates four very
different kinds of data:

| Data | Approximate size | Downloaded by default? |
|---|---:|---|
| Hugging Face metadata tables | a few MB | yes |
| Per-recording `channels.tsv` files | hundreds of KB each | only when requested |
| Selected SNIRF recordings | tens of MB each | never automatically |
| Full OpenNeuro dataset | about 265–267 GB | never |

## Goals

1. Establish leakage-aware controls before claiming neural decoding.
2. Measure whether TD-fNIRS `mean` and `variance` moments add information beyond intensity (`sum`).
3. Evaluate dense whole-head, geometry-aware representations.
4. Prepare a careful foundation-model/adapter path rather than training a large model prematurely.

The current implementation provides the first milestone:

- metadata ingestion
- task summaries
- small recording-selection manifests
- selective, byte-capped downloads
- no-signal leakage baselines
- window planning without signal downloads
- a small PyTorch TD-fNIRS encoder scaffold

## Important caveat

A high condition-decoding score is not necessarily evidence of neural decoding. The dataset authors
document strong shortcuts:

- blocks occur in nearly fixed order;
- slow drift can reveal time within a recording;
- missing channels correlate with age and sex;
- headset generation is confounded with task and age;
- recording duration can reveal behavior in self-paced tasks.

Therefore every neural model should be compared with the controls implemented here.

## Installation

Use Python 3.11–3.13. With [`uv`](https://docs.astral.sh/uv/):

```bash
uv sync --python 3.12 --group dev
```

For the official Kernel signal loader:

```bash
uv sync --python 3.12 --group dev --extra signals
```

For the optional PyTorch model scaffold:

```bash
uv sync --python 3.12 --group dev --extra torch
```

Or install normally:

```bash
pip install -e .
```

## Quickstart

### 1. Inspect metadata only

```bash
uv run kca-fm summary
```

This downloads only the small parquet metadata tables into `data/metadata/`.

### 2. Create a tiny smoke-test manifest

```bash
uv run kca-fm select \
  --task resteyes \
  --split train \
  --per-task 2 \
  --strategy smallest \
  --output artifacts/manifests/resteyes-smoke.csv
```

`smallest` is only for cheap smoke tests because it biases the sample. Use `random` for analysis
subsets.

### 3. Preview what would be downloaded

```bash
uv run kca-fm download artifacts/manifests/resteyes-smoke.csv \
  --kind channels \
  --max-mb 20 \
  --dry-run
```

### 4. Download only selected channel-layout files

```bash
uv run kca-fm download artifacts/manifests/resteyes-smoke.csv \
  --kind channels \
  --max-mb 20
```

No `.snirf` signal is downloaded unless `--kind snirf` is explicitly passed.

### 5. Run no-signal leakage baselines

```bash
uv run kca-fm leakage \
  --task resteyes \
  --output artifacts/leakage/resteyes.json
```

This uses metadata only and evaluates:

- majority baseline
- time-only baseline
- time + session + headset baseline
- recording-quality baseline

To include the exact missing-channel-mask control, run:

```bash
uv run kca-fm leakage \
  --task resteyes \
  --with-mask \
  --max-channels-mb 100 \
  --output artifacts/leakage/resteyes-with-mask.json
```

This downloads `channels.tsv` files for that task, not the large SNIRF signals.

### 6. Plan windows without downloading signals

Requires the `signals` extra:

```bash
uv run kca-fm plan-windows \
  --task resteyes \
  --split train \
  --seconds 16 \
  --event Open \
  --event Closed
```

The command reports the number of windows and the uncompressed cache they would require. It does
not download SNIRF files.

### 7. Measure test-retest reliability across repeated sessions

```bash
uv run kca-fm reliability \
  --task resteyes \
  --condition-a Open \
  --condition-b Closed \
  --split train \
  --max-participants 15 \
  --output artifacts/reliability/resteyes-train15.json
```

This selects participants with at least two sessions of the task, downloads **only their** SNIRF
files (about 40 MB per recording for `resteyes`; the cap keeps the total near 1 GB), and extracts
block-averaged condition-contrast topographies per channel, wavelength and moment. Extraction is
deliberately simple — log-transform of `sum`, per-recording z-scoring, block averages after a 5 s
hemodynamic skip — with no filtering, motion correction or hemoglobin conversion.

For each moment (`sum`, `mean`, `variance`) the report contains:

- **within-person** correlation of the contrast topography across sessions;
- **between-person** correlation across different participants;
- **discriminability** (within minus between);
- **fingerprinting**: how often a participant's second session is nearest to their own first
  session among all participants, versus the chance level.

This analysis is leakage-immune: it uses no class labels, timing or demographic information, so
the shortcut controls above do not apply to it. It is the prerequisite evidence for any
clinical-monitoring or foundation-model use — and the first direct test of whether the `mean` and
`variance` moments carry stable signal or are noise-dominated.

Extracted block responses (kilobytes each) are cached in `data/topo-cache/` per skip value, so
re-runs do not re-read the SNIRF files.

## Verified baseline results

Measured with the commands above on the frozen metadata revision `b55fbdcb` (test split,
balanced accuracy):

| Control | resteyes (Open/Closed) | nback (Control/1B/2B) | intelligence (Easy/Hard) |
|---|---:|---:|---:|
| majority | 0.500 | 0.333 | 0.500 |
| time-only, linear | 0.674 | 0.331 | 0.500 |
| time-only, decision tree | **1.000** | **0.992** | 0.548 |
| time + session + headset, tree | 1.000 | 0.998 | 0.855 |
| recording quality | 0.507 | 0.333 | 0.500 |
| missing-channel mask | 0.501 | — | — |

These reproduce the shortcuts reported by the dataset authors: block timing alone is nearly a
perfect classifier on `resteyes` and `nback`. Any neural-signal model must therefore demonstrate
performance **beyond** these controls, or use evaluation designs where the timing shortcut cannot
apply (for example, shuffled-time control windows or within-block decoding).

The missing-channel mask does not predict block condition on `resteyes` (balanced accuracy 0.501),
as expected: missingness leaks demographics and signal quality rather than the task design. It is
still an essential control because it is highly predictive of age and sex. The mask run downloaded
only about 60 MB of `channels.tsv` files — no SNIRF signals.

Artifacts from the verified runs are in `artifacts/leakage/`.

## Verified reliability results

First test-retest analysis (`resteyes`, Open − Closed contrast, 15 train participants with
repeated sessions, 1,918 shared channels, 1.27 GB downloaded — about 0.5% of the dataset):

| Moment | within-person r | between-person r | discriminability | fingerprinting (chance 6.7%) |
|---|---:|---:|---:|---:|
| sum | 0.177 | 0.036 | 0.142 | 33.3% |
| mean | 0.337 | 0.267 | 0.070 | 40.0% |
| variance | 0.248 | 0.118 | 0.130 | **46.7%** |

Preliminary interpretation, subject to scaling beyond 15 participants:

- Condition-contrast topographies are **individual fingerprints**: every moment identifies people
  far above chance, with `variance` — the moment discarded by continuous-wave pipelines such as
  Universal Brain Model's — performing best.
- The `mean` response is the most **stereotyped across people** (between-person r = 0.267), so it
  is reliable but not as person-specific; this is consistent with it reflecting deeper, more
  brain-specific physiology shared across individuals.
- The high-variance `sum` within-person distribution (std 0.30) suggests some participants have
  unstable intensity topographies, plausibly because `sum` is most sensitive to scalp coupling
  differences between sessions.

These are early evidence that dropping `mean` and `variance` loses individually stable
information — the motivating hypothesis of this project — not yet a conclusion.

### Leakage controls on the fingerprinting result

Two controls are built into the report, because a stable topography could reflect measurement
artifacts rather than physiology:

**Control 1 — dropout mask alone.** Re-running fingerprinting on the binary observed/missing
channel pattern, with no signal values at all:

- dropout-mask fingerprinting accuracy: **100%** (chance 6.7%)
- within-person mask similarity r = 0.73, between-person r = 0.31

Channel dropout is a *perfect person fingerprint*: hair, scalp coupling and headset fit are
stable within a person across sessions and differ across people. Any person-level model (age,
identity, even condition decoding with per-participant idiosyncrasies) can exploit this, so
dropout patterns must be treated as a first-class leakage channel — consistent with the dataset
authors' finding that missingness predicts age and sex.

**Control 2 — fully observed channels only.** Restricting the analysis to the 282 channels (of
1,918) observed in *every* recording, where dropout can carry no information:

| Moment | within r | between r | discriminability | fingerprinting |
|---|---:|---:|---:|---:|
| sum | 0.197 | 0.010 | 0.187 | 20.0% |
| mean | 0.303 | 0.205 | 0.098 | 20.0% |
| variance | 0.280 | 0.089 | **0.191** | **33.3%** |

The fingerprint survives on clean channels, so it is not only a dropout artifact — but part of
the original accuracy was dropout-assisted (variance fell from 46.7% to 33.3%). Notably,
discriminability *improves* on clean channels for `sum` and `variance`, meaning dropout noise was
diluting genuine physiological stability. `variance` remains the best-performing moment on both
criteria, strengthening the case that continuous-wave pipelines discarding it lose stable,
person-specific signal.

## Modeling scaffold

`kernel_cognitive_aging_fm.modeling.tdfnirs` contains a small transformer encoder whose tokens
represent one source-detector pair over one time patch. Unlike continuous-wave-only encoders, the
input can contain all six measurements per timepoint:

```text
2 wavelengths × 3 moments = 6 values
```

Input shape:

```text
(batch, time, channel, wavelength, moment)
```

The scaffold includes:

- moment/time patching
- Fourier spatial embeddings
- sinusoidal patch-time embeddings
- missing-token masks
- pooled representations for probes

It is not yet pretrained. The next step is evidence gathering: determine whether all-moment input
beats intensity-only input under the leakage-aware evaluation protocol.

## Evaluation principles

1. Keep the dataset's participant-wise train/validation/test splits.
2. Use the test split only for final evaluation.
3. Always report time-only and recording-quality controls.
4. Add the exact missingness-mask control where feasible.
5. Stratify results by headset, age, sex, race, and signal quality.
6. Do not randomly split windows from the same participant across train and test.
7. Do not treat classification performance as evidence of clinical utility.

## Dataset limitations relevant to modeling

- Events are mostly block-level; individual responses and trial-level behavior are generally absent.
- The public participant table does not include the paper's cognitive-performance factor or mental
  health scores.
- Channel positions are nominal headset positions, not measured per participant.
- There are three headset generations with partially incompatible layouts.
- Signals are minimally processed and contain drift, physiology, and motion artifacts.
- The sample is useful for aging research but is not a clinical-diagnosis cohort.

## Relation to Universal Brain Model

Meta's Universal Brain Model is an important baseline because it already supports fNIRS. However,
its public pipeline treats Kernel-style TD-fNIRS approximately as continuous-wave data by using the
zeroth moment (`sum`) and dropping `mean` and `variance`. This project explicitly tests whether
those discarded moments and the dense montage improve representations.

Universal Brain Model weights are CC BY-NC 4.0; do not use them commercially without appropriate
permission. No Meta weights are downloaded by this project at this stage.

## Verification

```bash
uv run pytest
uv run ruff check .
```

## Citation

If you use the dataset, cite the dataset and paper requested by Kernel:

- Chekin et al. (2026), *Brain dynamics supporting high cognitive performance reorganize after
  midlife*, bioRxiv. DOI: `10.64898/2026.06.02.729404`
- OpenNeuro dataset DOI: `10.18112/openneuro.ds009191.v1.0.1`

## License

MIT. The dataset itself is CC0; follow OpenNeuro's terms, including the prohibition on participant
re-identification.
