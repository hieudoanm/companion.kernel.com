import type { FC } from 'react';

const GITHUB_URL = 'https://github.com/hieudoanm/companion.kernel.com';
const DESKTOP_URL = `${GITHUB_URL}/tree/master/packages/apps/cross/qt`;
const DATA_URL = `${GITHUB_URL}/tree/master/packages/data`;

const features = [
  {
    code: 'M0–M2',
    title: 'TD-fNIRS moments',
    body: 'Geometry-aware optical channels carry zeroth, first, and second moments at two wavelengths, preserving Kernel Flow’s native measurement model instead of forcing premature hemoglobin labels.',
  },
  {
    code: 'EEG',
    title: 'Integrated EEG',
    body: 'Live EEG traces, contact-quality summaries, and band-power context sit beside optical telemetry in one synchronized desktop session view.',
  },
  {
    code: '6×N',
    title: 'Geometry-aware modules',
    body: 'Channels are constructed from Kernel module geometry with six detectors per module, preserved probe-space endpoint positions, and source-detector separations up to 60 mm.',
  },
  {
    code: '4.75 Hz',
    title: 'Whole-head sampling',
    body: 'The acquisition model reflects Kernel Flow’s whole-head optical cadence while keeping conversion and rendering off the SDK callback thread.',
  },
  {
    code: 'QA',
    title: 'Artifact-aware quality review',
    body: 'Optical motion transients, temporal dropouts, intermittent channels, synchronized EEG bursts, flat/noisy/low-contact channels, and edge-triggered quality events stay visible during acquisition.',
  },
  {
    code: 'SNIRF',
    title: 'Portable local exports',
    body: 'Compressed telemetry, channel metadata, SNIRF 1.1 TD-moment files, active-session events, and human-readable reports remain local and analysis-ready.',
  },
  {
    code: 'CH',
    title: 'Channel-level inspection',
    body: 'Searchable source-detector inventory, availability states, geometry labels, red/infrared ΔOD inspection traces, and moment summaries expose individual optical measurements.',
  },
  {
    code: 'ARC',
    title: 'Static archive review',
    body: 'Previously exported companion archives reload locally for metadata, report, event, geometry, quality, and trend inspection without hardware or cloud services.',
  },
  {
    code: 'KCA',
    title: 'Cognitive-aging toolkit',
    body: 'The original leakage-aware Kernel Cognitive Aging benchmark package remains in the monorepo for selective OpenNeuro access, reliability analysis, and modeling controls.',
  },
] as const;

const workflow = [
  ['Connect', 'Attach to the local kortex acquisition driver through the official Kernel SDK.'],
  ['Initialize', 'Prepare offline recording, tune detectors, and control lasers through non-blocking hardware operations.'],
  ['Monitor', 'Inspect coupling, moment-response quality, artifact alerts, EEG contact, channel-level detail, events, geometry, and trends while recording.'],
  ['Export', 'Write companion archives with SNIRF sidecars and human-readable reports, then reload them for static local review.'],
] as const;

const guardrails = [
  'Moment visualizations are not validated HbO or HbR concentration estimates.',
  'Optical quality and artifact heuristics are acquisition diagnostics, not biomarkers, diagnoses, or signal correction.',
  'Sensor-space topographies are not cortical source localization.',
  'Cognitive-aging claims require leakage controls, reliability analysis, and external validation.',
] as const;

const roadmap = [
  {
    phase: 'Now',
    title: 'Desktop foundation',
    body: 'PySide6/QtQuick interface, synthetic Kernel-shaped telemetry, SDK acquisition boundary, quality/artifact diagnostics, channel inspection, archive review, session metadata, SNIRF/report exports, tests, and screenshot validation.',
  },
  {
    phase: 'Next',
    title: 'Hardware hardening',
    body: 'Validate against a physical Kernel Flow headset, document kortex failure modes, and benchmark callback-to-display latency.',
  },
  {
    phase: 'Later',
    title: 'Reproducible analysis',
    body: 'Connect exported sessions to the cognitive-aging data package with transparent preprocessing, leakage controls, and reproducible reports.',
  },
] as const;

const ModuleVisual: FC = () => (
  <div className="device-visual" aria-label="Stylized Kernel Flow telemetry visualization">
    <div className="device-toolbar">
      <span />
      <span />
      <span />
      <strong>live session</strong>
    </div>
    <div className="module-panel">
      {Array.from({ length: 40 }, (_, index) => (
        <i key={index} className={index % 7 === 0 ? 'warn' : index % 11 === 0 ? 'idle' : ''} />
      ))}
    </div>
    <div className="trace-stack">
      {[0, 1, 2].map((row) => (
        <div className="trace-row" key={row}>
          <span>{['moment 0', 'moment 1', 'EEG'][row]}</span>
          <svg viewBox="0 0 320 48" role="img" aria-hidden="true">
            <path
              d={
                row === 0
                  ? 'M0 28 C24 8 44 44 68 26 S112 10 136 30 S180 44 204 24 S248 8 272 28 S304 40 320 22'
                  : row === 1
                    ? 'M0 30 C28 34 42 12 70 20 S112 42 142 30 S186 8 214 24 S260 44 288 18 L320 28'
                    : 'M0 24 L18 18 L34 32 L52 12 L70 38 L88 20 L108 28 L128 14 L150 34 L174 22 L198 26 L220 10 L244 36 L270 18 L292 30 L320 24'
              }
            />
          </svg>
        </div>
      ))}
    </div>
    <div className="visual-metrics">
      <span><b>92%</b> optical quality</span>
      <span><b>31</b> active modules</span>
      <span><b>500 Hz</b> EEG class</span>
    </div>
  </div>
);

const HomePage: FC = () => (
  <main>
    <section className="hero">
      <div className="container hero-grid">
        <div className="hero-copy">
          <p className="eyebrow">Open · local-first · Kernel Flow compatible</p>
          <h1>A desktop workstation for TD-fNIRS and EEG, without the data silo.</h1>
          <p className="hero-lede">
            Kernel Companion monitors Kernel Flow optical moments and integrated EEG,
            keeps acquisition quality visible, and exports portable local sessions for
            reproducible analysis.
          </p>
          <div className="hero-actions">
            <a className="button primary" href={DESKTOP_URL} target="_blank" rel="noreferrer">
              Explore the desktop app
            </a>
            <a className="button secondary" href={GITHUB_URL} target="_blank" rel="noreferrer">
              View source
            </a>
          </div>
          <dl className="hero-stats" aria-label="Project statistics">
            <div><dt>2</dt><dd>wavelengths</dd></div>
            <div><dt>3</dt><dd>moments</dd></div>
            <div><dt>0</dt><dd>cloud accounts</dd></div>
          </dl>
        </div>
        <ModuleVisual />
      </div>
    </section>

    <section id="platform" className="section">
      <div className="container">
        <p className="eyebrow">Platform</p>
        <div className="section-heading">
          <h2>Built around Kernel Flow’s actual signal model.</h2>
          <p>
            The application does not flatten time-domain fNIRS into opaque scores. It keeps the
            measurement structure visible while making acquisition state understandable.
          </p>
        </div>
        <div className="card-grid">
          {features.map((feature) => (
            <article className="feature-card" key={feature.title}>
              <span>{feature.code}</span>
              <h3>{feature.title}</h3>
              <p>{feature.body}</p>
            </article>
          ))}
        </div>
      </div>
    </section>

    <section id="workflow" className="section section-alt">
      <div className="container split">
        <div>
          <p className="eyebrow">Workflow</p>
          <h2>From kortex connection to portable session archive.</h2>
          <div className="steps">
            {workflow.map(([title, body], index) => (
              <article key={title}>
                <b>{String(index + 1).padStart(2, '0')}</b>
                <div>
                  <h3>{title}</h3>
                  <p>{body}</p>
                </div>
              </article>
            ))}
          </div>
        </div>
        <div className="terminal-card" aria-label="Desktop application commands">
          <div className="terminal-title">kernel companion</div>
          <pre><code>{`cd packages/apps/cross/qt
uv sync --group dev
uv run kernel-companion

# validation
uv run pytest
uv run ruff check .
QT_QPA_PLATFORM=offscreen \\
  uv run python -m kernel_companion --smoke`}</code></pre>
        </div>
      </div>
    </section>

    <section id="science" className="section">
      <div className="container split science-split">
        <div>
          <p className="eyebrow">Scientific guardrails</p>
          <h2>Useful acquisition diagnostics, carefully bounded claims.</h2>
          <p className="section-copy">
            Kernel Companion is research software. It exposes what is measured, how quality
            heuristics are computed, and where interpretation must stop.
          </p>
          <ul className="guardrail-list">
            {guardrails.map((item) => <li key={item}>{item}</li>)}
          </ul>
        </div>
        <article className="data-card">
          <span className="card-kicker">packages/data</span>
          <h3>Leakage-aware cognitive-aging analysis</h3>
          <p>
            The original Kernel Cognitive Aging project remains a first-class package:
            selective byte-capped OpenNeuro access, metadata ingestion, reliability analysis,
            and modeling scaffolds that separate neural signal from demographic leakage.
          </p>
          <a href={DATA_URL} target="_blank" rel="noreferrer">Inspect the data toolkit</a>
        </article>
      </div>
    </section>

    <section id="roadmap" className="section section-alt">
      <div className="container">
        <p className="eyebrow">Roadmap</p>
        <div className="section-heading">
          <h2>Honest status, explicit next steps.</h2>
          <p>Kernel Companion is an early research prototype. The roadmap prioritizes hardware validation before stronger scientific interpretation.</p>
        </div>
        <div className="roadmap-grid">
          {roadmap.map((item) => (
            <article key={item.phase}>
              <span>{item.phase}</span>
              <h3>{item.title}</h3>
              <p>{item.body}</p>
            </article>
          ))}
        </div>
      </div>
    </section>

    <section className="final-cta">
      <div className="container">
        <p className="eyebrow">Open source</p>
        <h2>Inspect every layer. Keep every session.</h2>
        <p>
          Explore the monorepo, run the hardware-free synthetic mode, or connect a Kernel Flow
          headset through kortex.
        </p>
        <a className="button primary" href={GITHUB_URL} target="_blank" rel="noreferrer">
          Open the repository
        </a>
      </div>
    </section>
  </main>
);

export default HomePage;
