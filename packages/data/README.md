# kernel.cognitive.aging.fm

Leakage-aware benchmarking and time-domain fNIRS (TD-fNIRS) representation learning for the
[Kernel Cognitive Aging dataset](https://huggingface.co/datasets/KernelCo/cognitive-aging)
([OpenNeuro ds009191](https://openneuro.org/datasets/ds009191/versions/1.0.1)).

The project is designed for machines that cannot store the full dataset. It separates four very
different kinds of data:

| Data                               |    Approximate size | Downloaded by default? |
| ---------------------------------- | ------------------: | ---------------------- |
| Hugging Face metadata tables       |            a few MB | yes                    |
| Per-recording `channels.tsv` files | hundreds of KB each | only when requested    |
| Selected SNIRF recordings          |     tens of MB each | never automatically    |
| Full OpenNeuro dataset             |    about 265–267 GB | never                  |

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

| Control                        | resteyes (Open/Closed) | nback (Control/1B/2B) | intelligence (Easy/Hard) |
| ------------------------------ | ---------------------: | --------------------: | -----------------------: |
| majority                       |                  0.500 |                 0.333 |                    0.500 |
| time-only, linear              |                  0.674 |                 0.331 |                    0.500 |
| time-only, decision tree       |              **1.000** |             **0.992** |                    0.548 |
| time + session + headset, tree |                  1.000 |                 0.998 |                    0.855 |
| recording quality              |                  0.507 |                 0.333 |                    0.500 |
| missing-channel mask           |                  0.501 |                     — |                        — |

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

Test-retest analysis of the Open − Closed contrast in `resteyes`, all 53 participants with
repeated sessions (4.2 GB downloaded — 1.6% of the dataset; `artifacts/reliability/resteyes-all53.json`).

### Main result: condition-contrast topographies are individual fingerprints

With 53 participants (chance level 1.9%), identification of a participant's second session from
their first ranges from 36–40% depending on the moment — far above chance in all moments,
including `mean` and `variance`, which continuous-wave pipelines discard.

### Leakage controls

**Control 1 — dropout mask alone.** Fingerprinting using only the binary observed/missing channel
pattern, no signal values: **86.8% accuracy**. Channel dropout is nearly a perfect person
fingerprint — hair, scalp coupling and headset fit are stable within a person and differ across
people. Missingness is therefore a first-class leakage channel for any person-level model.

**Control 2 — fully observed channels only.** Restricted to the 183 channels (of 1,918) observed
in every recording, where dropout carries no information:

| Moment   | within r | between r | discriminability | fingerprinting |
| -------- | -------: | --------: | ---------------: | -------------: |
| sum      |    0.285 |     0.048 |            0.237 |          26.4% |
| mean     |    0.307 |     0.122 |            0.185 |          24.5% |
| variance |    0.306 |     0.097 |            0.209 |          17.0% |

The fingerprint survives, so it is not only a dropout artifact — but the uncontrolled accuracies
(36–40%) are partly dropout-assisted.

**Control 3 — separation-resolved physiology.** Within the fully observed channels, comparing
short-separation channels (≤15 mm, scalp/systemic-dominated) with long-separation channels
(≥30 mm, brain-sensitive) shows a double dissociation:

| Moment   | short: fingerprint | long: fingerprint | short: discriminability | long: discriminability |
| -------- | -----------------: | ----------------: | ----------------------: | ---------------------: |
| sum      |            **21%** |               13% |                   0.194 |                  0.225 |
| mean     |                 8% |           **25%** |                   0.104 |              **0.225** |
| variance |                17% |               17% |                   0.164 |                  0.171 |

`sum` fingerprints best on scalp-dominated channels and worst on brain-sensitive ones, while
`mean` shows the opposite pattern — collapsing on scalp-only channels (8%) and becoming the best
fingerprint on brain-sensitive ones (25%). This is the expected signature if `mean` carries
brain-specific physiology that `sum` lacks, direct evidence for this project's motivating
hypothesis. Caveat: channel counts are small (57 short, 28 long) because fully observed channels
are scarce, so these numbers are noisy; they motivate the all-moments encoder comparison rather
than settling it.

### Age dependence

Within-person stability correlates with age only weakly in this sample (mean moment r = −0.21,
others near zero): no strong evidence in `resteyes` that older adults have less stable contrast
topographies. The cognitive tasks, where the paper's midlife reorganization was found, are the
more relevant test bed.

### Cognitive task: nback 2-Back − Control (30 train participants)

Same analysis on a working-memory task (`artifacts/reliability/nback-train30.json`, 4.3 GB).
Fully observed channels (152):

| Moment   |  within r | discriminability | fingerprinting (chance 3.3%) |
| -------- | --------: | ---------------: | ---------------------------: |
| sum      |     0.289 |            0.130 |                        16.7% |
| mean     |     0.204 |            0.100 |                        23.3% |
| variance | **0.362** |            0.105 |                    **36.7%** |

The picture reverses relative to `resteyes`: for a cognitive task the `variance` moment is the
strongest fingerprint by a wide margin — more than double `sum` on identical, fully observed
channels. The dropout-mask control remains dominant (86.2%), replicating the leakage finding
independently. A preliminary age analysis also differs from `resteyes`: within-person stability
_increases_ with age in nback (r = 0.52 for `sum`, 0.45 for `variance`, n = 30), a correlation
worth testing at scale before interpreting — it may reflect age-related signal-quality or
behavioral-strategy differences rather than neurophysiology.

Across both tasks the conclusion is consistent: the moments discarded by continuous-wave
pipelines carry stable, person-specific signal, and which moment dominates depends on the task —
exactly why an encoder should use all three rather than `sum` alone.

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

- Chekin et al. (2026), _Brain dynamics supporting high cognitive performance reorganize after
  midlife_, bioRxiv. DOI: `10.64898/2026.06.02.729404`
- OpenNeuro dataset DOI: `10.18112/openneuro.ds009191.v1.0.1`

## License

MIT. The dataset itself is CC0; follow OpenNeuro's terms, including the prohibition on participant
re-identification.
