import type { FC } from 'react';

const GITHUB_URL = 'https://github.com/hieudoanm/companion.kernel.com';
const QT_URL = `${GITHUB_URL}/tree/master/packages/apps/cross/qt`;
const DATA_URL = `${GITHUB_URL}/tree/master/packages/data`;
const DOCS_URL = `${GITHUB_URL}/tree/master/docs`;

const capabilities = [
  {
    code: '01',
    title: 'Kernel-shaped acquisition',
    body: 'The official SDK boundary and deterministic synthetic stream expose TD-fNIRS moments, integrated EEG, retained-channel quality, and task events through the same acquisition contract.'
  },
  {
    code: '02',
    title: 'Quality-aware live sessions',
    body: 'Coupling, retention, optical availability, EEG contact state, artifact episodes, and pause-aware session timing stay visible before any trend is interpreted.'
  },
  {
    code: '03',
    title: 'Sensor-space diagnostics',
    body: 'Module geometry, source-detector positions, separation classes, channel inventories, and selected optical-channel inspection make probe behavior auditable.'
  },
  {
    code: '04',
    title: 'Portable research exports',
    body: 'Sessions export compressed arrays, channel metadata, complete event timing, human-readable reports, and validated SNIRF 1.1 files for external review.'
  },
  {
    code: '05',
    title: 'Static archive review',
    body: 'Archived sessions can be checked for completeness and reloaded for analysis, geometry, and quality context without pretending to be live playback.'
  },
  {
    code: '06',
    title: 'Local-first trust',
    body: 'No cloud account, telemetry, hidden synchronization, or proprietary analysis service is required. Storage remains explicit and operator-controlled.'
  }
] as const;

const metrics = [
  {
    name: 'Optical moment response',
    body: 'Kernel moments 0, 1, and 2 are visualized as wavelength-specific sensor-space trends. They are not validated HbO or HbR measurements.'
  },
  {
    name: 'Coupling and retention',
    body: 'Module-level coupling, retained channels, valid links, availability, and intermittent states expose acquisition weakness before interpretation.'
  },
  {
    name: 'EEG spectral context',
    body: 'Relative delta, theta, alpha, beta, and gamma power remain transparent spectral descriptors rather than cognitive or clinical scores.'
  },
  {
    name: 'Artifact burden',
    body: 'Synchronized optical transients, EEG derivative outliers, flat channels, and noisy channels produce explicit alerts and quality events.'
  }
] as const;

const pipeline = [
  {
    step: 'Acquire',
    title: 'Moments, EEG, quality, events',
    body: 'Kernel hardware or deterministic synthetic telemetry enters through one non-blocking stream boundary while modality clocks remain separate.'
  },
  {
    step: 'Gate',
    title: 'Integrity before inference',
    body: 'Retention, coupling, availability, flat/noisy EEG, artifact bursts, and intermittent optical channels decide how much confidence a view deserves.'
  },
  {
    step: 'Inspect',
    title: 'Channels and geometry',
    body: 'Source-detector positions, separation histograms, module state, and per-channel ΔOD traces keep the sensor-space evidence visible.'
  },
  {
    step: 'Export',
    title: 'SNIRF, archives, reports',
    body: 'Compressed arrays, metadata, event timing, SNIRF 1.1, and human-readable reports preserve provenance for external analysis.'
  }
] as const;

const architecture = [
  [
    'Acquisition boundary',
    'Synthetic telemetry and the public Kernel SDK implement the same read() contract; expensive hardware operations stay behind worker boundaries.'
  ],
  [
    'Python scientific core',
    'Metrics, quality detection, geometry, channel inspection, export, SNIRF, and archive validation remain outside QML rendering code.'
  ],
  [
    'Qt workstation shell',
    'PySide6/QtQuick exposes Live, Analysis, Channels, Geometry, Quality, Archive, and Settings pages with shared dark/light design tokens.'
  ],
  [
    'Research data toolkit',
    'packages/data preserves the original leakage-aware cognitive-aging benchmarking package independently from live acquisition.'
  ]
] as const;

const roadmap = [
  {
    phase: 'Now',
    title: 'Open workstation foundation',
    body: 'Seven-page Qt workstation, synthetic and SDK acquisition, event timing, quality diagnostics, sensor geometry, channel inspection, SNIRF/archive export, static landing, tests, and demo screenshots.'
  },
  {
    phase: 'Next',
    title: 'Hardware validation',
    body: 'Measure callback-to-display latency, long-session stability, disconnect behavior, laser transitions, kortex handoff, and imperfect real-world exports against physical Kernel Flow hardware.'
  },
  {
    phase: 'Gated',
    title: 'Stronger physiology claims',
    body: 'Validated HbO/HbR conversion, artifact correction, anatomical registration, source localization, neurofeedback, and biomarkers remain future research milestones — not current product claims.'
  }
] as const;

const screenshotBase = `${GITHUB_URL}/blob/master/packages/apps/cross/qt/screenshots`;

const demoShots = [
  ['Live acquisition', 'dark/live.png'],
  ['Analysis timeline', 'dark/analysis-events.png'],
  ['Channel inspection', 'dark/channels.png'],
  ['Probe geometry', 'dark/geometry.png'],
  ['Artifact quality gate', 'dark/quality-artifact.png'],
  ['Archive review', 'dark/archive-review.png'],
  ['Compact layout', 'dark/live-compact.png'],
  ['Light theme', 'light/analysis.png']
] as const;

const AcquisitionVisual: FC = () => (
  <div
    className="device-visual min-w-0"
    aria-label="Stylized Kernel Flow acquisition visualization"
  >
    <div className="relative flex items-center gap-[7px] border-b border-white/10 px-[2px] pb-3.5 text-xs tracking-[0.08em] text-white/40 uppercase">
      <span className="h-[9px] w-[9px] rounded-full bg-white/35" />
      <span className="h-[9px] w-[9px] rounded-full bg-white/20" />
      <span className="h-[9px] w-[9px] rounded-full bg-white/20" />
      <strong className="ml-auto font-bold">live optical + EEG</strong>
    </div>
    <div
      className="module-panel relative mx-auto my-5 grid grid-cols-8 gap-2.5 rounded-3xl border border-white/10 bg-black/20 p-4"
      aria-hidden="true"
    >
      {Array.from({ length: 24 }, (_, index) => (
        <i
          key={index}
          className={index % 9 === 0 ? 'warn' : index % 13 === 0 ? 'idle' : ''}
        />
      ))}
    </div>
    <div className="relative grid gap-2.5">
      {[
        [
          '760 nm · moment 0',
          'M0 34 C30 12 48 42 78 24 S128 8 158 30 S210 48 240 25 S296 10 320 28',
          'quality gated'
        ],
        [
          '850 nm · moment 0',
          'M0 29 C28 35 45 13 73 20 S125 41 157 29 S202 8 236 24 S282 40 320 20',
          'sensor space'
        ],
        [
          'integrated EEG',
          'M0 25 L20 19 L38 33 L57 14 L76 38 L96 21 L118 28 L140 15 L163 35 L188 23 L214 27 L238 11 L263 37 L289 18 L320 25',
          'spectral context'
        ]
      ].map(([label, path, value]) => (
        <div
          className="trace-row grid items-center gap-2 rounded-2xl border border-white/10 bg-black/20 px-3 py-2 sm:grid-cols-[118px_minmax(0,1fr)] sm:gap-3"
          key={label}
        >
          <span className="text-[0.72rem] font-bold tracking-[0.07em] text-white/40 uppercase">
            {label} · {value}
          </span>
          <svg
            viewBox="0 0 320 48"
            role="img"
            aria-hidden="true"
            className="h-[42px] w-full min-w-0"
          >
            <path d={path} />
          </svg>
        </div>
      ))}
    </div>
    <div className="relative mt-3.5 grid grid-cols-3 gap-2.5">
      <span className="rounded-xl bg-white/5 p-2.5 text-xs text-white/50">
        <b className="block text-sm text-white/85">3</b> moments
      </span>
      <span className="rounded-xl bg-white/5 p-2.5 text-xs text-white/50">
        <b className="block text-sm text-white/85">2</b> wavelengths
      </span>
      <span className="rounded-xl bg-white/5 p-2.5 text-xs text-white/50">
        <b className="block text-sm text-white/85">local</b> export
      </span>
    </div>
  </div>
);

const HomePage: FC = () => (
  <main>
    <section className="relative overflow-hidden pt-24 pb-20">
      <div className="mx-auto grid w-[min(1120px,calc(100%-40px))] grid-cols-[minmax(0,1fr)] items-center gap-14 lg:grid-cols-[minmax(0,0.92fr)_minmax(380px,1.08fr)]">
        <div className="min-w-0 max-lg:mb-10">
          <p className="text-primary mb-4 inline-flex items-center gap-2 text-xs font-extrabold tracking-[0.12em] uppercase before:h-[7px] before:w-[7px] before:rounded-full before:bg-current before:shadow-[0_0_20px_currentColor] before:content-['']">
            Open · local-first · quality-aware
          </p>
          <h1 className="mb-6 max-w-3xl text-[clamp(3.1rem,7vw,6.4rem)] leading-[1.02] font-extrabold tracking-[-0.055em] text-balance">
            A transparent workstation for Kernel Flow.
          </h1>
          <p className="text-base-content/65 max-w-2xl text-lg">
            Kernel Companion is an independent open-source desktop application
            for Kernel Flow TD-fNIRS moments, integrated EEG, quality
            monitoring, sensor-space geometry, portable exports, and static
            archive review.
          </p>
          <div className="mt-8 flex flex-wrap gap-3">
            <a
              className="btn btn-primary rounded-full px-5 font-bold"
              href="#platform"
            >
              Explore the platform
            </a>
            <a
              className="btn btn-neutral rounded-full px-5 font-bold"
              href={GITHUB_URL}
              target="_blank"
              rel="noreferrer"
            >
              View source
            </a>
          </div>
          <dl
            className="border-base-content/10 mt-10 grid max-w-md grid-cols-3 gap-4 border-t pt-5"
            aria-label="Project statistics"
          >
            <div>
              <dt className="text-2xl font-extrabold tracking-tight">3×2</dt>
              <dd className="text-base-content/45 m-0 text-sm">
                moments × wavelengths
              </dd>
            </div>
            <div>
              <dt className="text-2xl font-extrabold tracking-tight">7</dt>
              <dd className="text-base-content/45 m-0 text-sm">
                desktop pages
              </dd>
            </div>
            <div>
              <dt className="text-2xl font-extrabold tracking-tight">0</dt>
              <dd className="text-base-content/45 m-0 text-sm">
                cloud accounts
              </dd>
            </div>
          </dl>
        </div>
        <AcquisitionVisual />
      </div>
    </section>

    <section className="border-warning/25 bg-warning/10 border-y py-4 text-sm">
      <div className="mx-auto w-[min(1120px,calc(100%-40px))]">
        <strong>Independent project.</strong> Kernel Companion is not affiliated
        with or endorsed by Kernel. It does not copy proprietary Kernel
        analysis, and its optical and EEG heuristics are not medical,
        diagnostic, source-localized, neurofeedback, or vendor-validated
        measurements.
      </div>
    </section>

    <section id="platform" className="py-24">
      <div className="mx-auto w-[min(1120px,calc(100%-40px))]">
        <p className="text-primary mb-4 inline-flex items-center gap-2 text-xs font-extrabold tracking-[0.12em] uppercase before:h-[7px] before:w-[7px] before:rounded-full before:bg-current before:shadow-[0_0_20px_currentColor] before:content-['']">
          Platform
        </p>
        <div className="mb-12 max-w-3xl">
          <h2 className="mb-4 text-[clamp(2.1rem,4vw,3.7rem)] leading-[1.02] font-extrabold tracking-[-0.055em] text-balance">
            Acquisition control, quality evidence, and open exports share one
            workstation.
          </h2>
          <p className="text-base-content/65">
            The application is designed for inspection first: Kernel-shaped
            streams, transparent Python computation, explicit hardware actions,
            and a Qt interface that keeps uncertainty visible.
          </p>
        </div>
        <div className="grid gap-5 md:grid-cols-2 lg:grid-cols-3">
          {capabilities.map((capability) => (
            <article
              key={capability.code}
              className="border-base-content/10 from-base-content/8 to-base-content/3 rounded-3xl border bg-gradient-to-b p-6"
            >
              <span className="bg-primary/15 text-primary mb-4 inline-flex rounded-full px-2.5 py-1 text-xs font-bold tracking-widest">
                {capability.code}
              </span>
              <h3 className="mb-2 text-xl font-bold">{capability.title}</h3>
              <p className="text-base-content/60 text-sm">{capability.body}</p>
            </article>
          ))}
        </div>
      </div>
    </section>

    <section id="metrics" className="bg-base-200/60 py-24">
      <div className="mx-auto grid w-[min(1120px,calc(100%-40px))] gap-14 lg:grid-cols-[minmax(0,0.95fr)_minmax(340px,1.05fr)]">
        <div>
          <p className="text-primary mb-4 inline-flex items-center gap-2 text-xs font-extrabold tracking-[0.12em] uppercase before:h-[7px] before:w-[7px] before:rounded-full before:bg-current before:shadow-[0_0_20px_currentColor] before:content-['']">
            Evidence
          </p>
          <h2 className="mb-4 text-[clamp(2.1rem,4vw,3.7rem)] leading-[1.02] font-extrabold tracking-[-0.055em] text-balance">
            Signal summaries with the calculation and quality context left
            visible.
          </h2>
          <p className="text-base-content/65 max-w-2xl">
            Kernel Companion does not convert display trends into unsupported
            physiology. Optical moments, EEG spectra, geometry, and artifact
            state remain separate so reviewers can inspect what is actually
            measured.
          </p>
          <div className="mt-8 grid gap-5">
            {metrics.map((metric) => (
              <article
                key={metric.name}
                className="border-base-content/10 bg-base-content/4 rounded-2xl border p-4"
              >
                <h3 className="mb-1 font-bold">{metric.name}</h3>
                <p className="text-base-content/60 text-sm">{metric.body}</p>
              </article>
            ))}
          </div>
        </div>
        <aside className="border-base-content/10 from-base-content/8 to-base-content/3 rounded-3xl border bg-gradient-to-b p-7">
          <span className="bg-error/15 text-error mb-4 inline-flex rounded-full px-3 py-1 text-xs font-bold tracking-widest uppercase">
            quality gate
          </span>
          <h3 className="mb-3 text-2xl font-bold">
            A warning is better than confident artifact.
          </h3>
          <p className="text-base-content/65">
            Hair, coupling, motion, disconnected sensors, clipping, electrical
            interference, and incomplete streams can invalidate optical or EEG
            interpretation. The workstation exposes those states before a trend
            is read.
          </p>
          <ul className="text-base-content/70 mt-4 list-disc pl-5 text-sm">
            <li>optical retention and availability checks</li>
            <li>intermittent channel and motion-transient detection</li>
            <li>EEG flat, noisy, and low-contact diagnostics</li>
            <li>edge-triggered artifact events in the session timeline</li>
          </ul>
        </aside>
      </div>
    </section>

    <section id="pipeline" className="py-24">
      <div className="mx-auto w-[min(1120px,calc(100%-40px))]">
        <p className="text-primary mb-4 inline-flex items-center gap-2 text-xs font-extrabold tracking-[0.12em] uppercase before:h-[7px] before:w-[7px] before:rounded-full before:bg-current before:shadow-[0_0_20px_currentColor] before:content-['']">
          Pipeline
        </p>
        <div className="mb-12 max-w-3xl">
          <h2 className="mb-4 text-[clamp(2.1rem,4vw,3.7rem)] leading-[1.02] font-extrabold tracking-[-0.055em] text-balance">
            From acquisition boundary to portable evidence.
          </h2>
          <p className="text-base-content/65">
            The implementation is shaped like a research tool first: small
            contracts, deterministic test data, pure signal processing, quality
            gates, and explicit provenance.
          </p>
        </div>
        <div className="grid gap-5 md:grid-cols-2 lg:grid-cols-4">
          {pipeline.map((item) => (
            <article
              key={item.step}
              className="border-base-content/10 from-base-content/8 to-base-content/3 rounded-3xl border bg-gradient-to-b p-5"
            >
              <span className="bg-primary/15 text-primary mb-2 inline-flex rounded-full px-2.5 py-1 text-xs font-bold tracking-widest uppercase">
                {item.step}
              </span>
              <h3 className="mb-2 text-lg font-bold">{item.title}</h3>
              <p className="text-base-content/60 text-sm">{item.body}</p>
            </article>
          ))}
        </div>
      </div>
    </section>

    <section id="architecture" className="bg-base-200/60 py-24">
      <div className="mx-auto grid w-[min(1120px,calc(100%-40px))] gap-14 lg:grid-cols-[minmax(0,0.95fr)_minmax(340px,1.05fr)]">
        <div>
          <p className="text-primary mb-4 inline-flex items-center gap-2 text-xs font-extrabold tracking-[0.12em] uppercase before:h-[7px] before:w-[7px] before:rounded-full before:bg-current before:shadow-[0_0_20px_currentColor] before:content-['']">
            Architecture
          </p>
          <h2 className="mb-4 text-[clamp(2.1rem,4vw,3.7rem)] leading-[1.02] font-extrabold tracking-[-0.055em] text-balance">
            Scientific computation stays outside the interface.
          </h2>
          <p className="text-base-content/65 max-w-2xl">
            Kernel SDK behavior, worker scheduling, optical/EEG metrics, quality
            detection, geometry, export, SNIRF validation, and archive loading
            are Python boundaries consumed by the Qt shell.
          </p>
          <div className="mt-8 grid gap-5">
            {architecture.map(([title, body]) => (
              <article
                key={title}
                className="border-base-content/10 bg-base-content/4 rounded-2xl border p-4"
              >
                <h3 className="mb-1 font-bold">{title}</h3>
                <p className="text-base-content/60 text-sm">{body}</p>
              </article>
            ))}
          </div>
        </div>
        <div
          className="border-base-content/10 self-start overflow-hidden rounded-3xl border bg-[#060809]"
          aria-label="Kernel Companion commands"
        >
          <div className="border-b border-white/10 px-4 py-3 text-xs font-bold tracking-widest text-white/40 uppercase">
            kernel companion
          </div>
          <pre className="overflow-x-auto p-5 text-sm leading-7 text-white/72">
            <code>{`cd packages/apps/cross/qt
uv sync --group dev
uv run pytest
uv run ruff check .
QT_QPA_PLATFORM=offscreen \
  uv run python -m kernel_companion --smoke
uv run python scripts/capture_screenshots.py

cd ../../data
uv sync --python 3.12 --group dev
uv run pytest`}</code>
          </pre>
          <a
            className="text-primary inline-block px-5 pb-5 font-semibold hover:underline"
            href={QT_URL}
            target="_blank"
            rel="noreferrer"
          >
            Inspect the desktop workstation
          </a>
        </div>
      </div>
    </section>

    <section className="py-24">
      <div className="mx-auto grid w-[min(1120px,calc(100%-40px))] gap-14 lg:grid-cols-[minmax(0,0.95fr)_minmax(340px,1.05fr)]">
        <div>
          <p className="text-primary mb-4 inline-flex items-center gap-2 text-xs font-extrabold tracking-[0.12em] uppercase before:h-[7px] before:w-[7px] before:rounded-full before:bg-current before:shadow-[0_0_20px_currentColor] before:content-['']">
            Scientific guardrails
          </p>
          <h2 className="mb-4 text-[clamp(2.1rem,4vw,3.7rem)] leading-[1.02] font-extrabold tracking-[-0.055em] text-balance">
            Useful software signals, carefully bounded claims.
          </h2>
          <p className="text-base-content/65 max-w-2xl">
            Optical moments and EEG spectra can be useful acquisition evidence,
            but they are not diagnoses, biomarkers, cognitive scores, anatomical
            maps, or validated hemoglobin concentrations in this application.
          </p>
          <a
            className="text-primary mt-4 inline-block font-semibold hover:underline"
            href={DOCS_URL}
            target="_blank"
            rel="noreferrer"
          >
            Read the architecture and research documentation
          </a>
        </div>
        <ul className="m-0 grid list-none gap-4 self-center p-0">
          <li className="border-error/25 bg-error/8 rounded-xl border p-3.5 text-sm">
            TD-fNIRS moment trends are not validated HbO or HbR measurements.
          </li>
          <li className="border-error/25 bg-error/8 rounded-xl border p-3.5 text-sm">
            No medical, diagnostic, therapeutic, cognitive-aging, or biomarker
            claims.
          </li>
          <li className="border-error/25 bg-error/8 rounded-xl border p-3.5 text-sm">
            Probe-space visualizations do not imply cortical source
            localization.
          </li>
          <li className="border-error/25 bg-error/8 rounded-xl border p-3.5 text-sm">
            Artifact detection is not artifact correction or physiological
            validation.
          </li>
          <li className="border-error/25 bg-error/8 rounded-xl border p-3.5 text-sm">
            No neurofeedback, hidden cloud synchronization, telemetry, or
            account dependency.
          </li>
        </ul>
      </div>
    </section>

    <section id="demo" className="py-24">
      <div className="mx-auto w-[min(1120px,calc(100%-40px))]">
        <p className="text-primary mb-4 inline-flex items-center gap-2 text-xs font-extrabold tracking-[0.12em] uppercase before:h-[7px] before:w-[7px] before:rounded-full before:bg-current before:shadow-[0_0_20px_currentColor] before:content-['']">
          Demo evidence
        </p>
        <div className="mb-12 max-w-3xl">
          <h2 className="mb-4 text-[clamp(2.1rem,4vw,3.7rem)] leading-[1.02] font-extrabold tracking-[-0.055em] text-balance">
            Every application state has deterministic screenshots.
          </h2>
          <p className="text-base-content/65">
            The committed gallery covers Live, Analysis, Channels, Geometry,
            Quality, Archive, Settings, compact layouts, artifact states,
            event-rich states, dark themes, and light themes. Regenerate it from
            the Qt package rather than editing PNGs by hand.
          </p>
        </div>
        <div className="grid gap-5 md:grid-cols-2 lg:grid-cols-4">
          {demoShots.map(([label, file]) => (
            <a
              key={file}
              className="border-base-content/10 from-base-content/8 to-base-content/3 hover:border-primary/50 rounded-3xl border bg-gradient-to-b p-5 transition-colors"
              href={`${screenshotBase}/${file}`}
              target="_blank"
              rel="noreferrer"
            >
              <span className="bg-primary/15 text-primary mb-2 inline-flex rounded-full px-2.5 py-1 text-xs font-bold tracking-widest uppercase">
                PNG
              </span>
              <h3 className="mb-2 text-lg font-bold">{label}</h3>
              <p className="text-base-content/60 text-sm">
                Open generated demo screenshot
              </p>
            </a>
          ))}
        </div>
      </div>
    </section>

    <section id="roadmap" className="bg-base-200/60 py-24">
      <div className="mx-auto w-[min(1120px,calc(100%-40px))]">
        <p className="text-primary mb-4 inline-flex items-center gap-2 text-xs font-extrabold tracking-[0.12em] uppercase before:h-[7px] before:w-[7px] before:rounded-full before:bg-current before:shadow-[0_0_20px_currentColor] before:content-['']">
          Roadmap
        </p>
        <div className="mb-12 max-w-3xl">
          <h2 className="mb-4 text-[clamp(2.1rem,4vw,3.7rem)] leading-[1.02] font-extrabold tracking-[-0.055em] text-balance">
            Honest status, explicit next steps.
          </h2>
          <p className="text-base-content/65">
            The repository contains a working local workstation. Hardware
            hardening and stronger physiological interpretation remain separate
            validation milestones.
          </p>
        </div>
        <div className="grid gap-5 md:grid-cols-3">
          {roadmap.map((item) => (
            <article
              key={item.phase}
              className="border-base-content/10 from-base-content/8 to-base-content/3 rounded-3xl border bg-gradient-to-b p-6"
            >
              <span className="bg-primary/15 text-primary mb-2 inline-flex rounded-full px-2.5 py-1 text-xs font-bold tracking-widest uppercase">
                {item.phase}
              </span>
              <h3 className="mb-2 text-lg font-bold">{item.title}</h3>
              <p className="text-base-content/60 text-sm">{item.body}</p>
            </article>
          ))}
        </div>
      </div>
    </section>

    <section className="py-28 text-center">
      <div className="mx-auto w-[min(1120px,calc(100%-40px))]">
        <p className="text-primary mb-4 inline-flex items-center gap-2 text-xs font-extrabold tracking-[0.12em] uppercase before:h-[7px] before:w-[7px] before:rounded-full before:bg-current before:shadow-[0_0_20px_currentColor] before:content-['']">
          Build in public
        </p>
        <h2 className="mb-4 text-[clamp(2.1rem,4vw,3.7rem)] leading-[1.02] font-extrabold tracking-[-0.055em] text-balance">
          Open the signal. Inspect the quality. Own the archive.
        </h2>
        <p className="text-base-content/65 mx-auto max-w-2xl">
          Start with the local desktop workstation, inspect the export evidence,
          and help shape a companion that treats trust as part of the product.
        </p>
        <div className="mt-8 flex flex-wrap justify-center gap-3">
          <a
            className="btn btn-primary rounded-full px-5 font-bold"
            href={QT_URL}
            target="_blank"
            rel="noreferrer"
          >
            Explore the desktop app
          </a>
          <a
            className="btn btn-neutral rounded-full px-5 font-bold"
            href={DATA_URL}
            target="_blank"
            rel="noreferrer"
          >
            Inspect packages/data
          </a>
        </div>
      </div>
    </section>
  </main>
);

export default HomePage;
