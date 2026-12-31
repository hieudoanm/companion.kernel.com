import type { FC } from 'react';

const GITHUB_URL = 'https://github.com/hieudoanm/companion.kernel.com';

const Footer: FC = () => (
  <footer className="bg-black/10 py-8">
    <div className="mx-auto flex w-[min(1120px,calc(100%-40px))] flex-wrap items-start justify-between gap-8">
      <div className="max-w-md">
        <strong>Kernel Companion</strong>
        <p className="text-base-content/55 mt-2 text-sm">
          Independent open-source software for inspectable Kernel Flow TD-fNIRS
          moments, integrated EEG, quality control, portable exports, and local
          archive review.
        </p>
      </div>
      <nav
        aria-label="Footer navigation"
        className="flex gap-5 text-sm font-semibold"
      >
        <a
          href={GITHUB_URL}
          target="_blank"
          rel="noreferrer"
          className="hover:text-primary"
        >
          Source
        </a>
        <a
          href={`${GITHUB_URL}/tree/master/packages/apps/cross/qt`}
          target="_blank"
          rel="noreferrer"
          className="hover:text-primary"
        >
          Desktop app
        </a>
        <a
          href={`${GITHUB_URL}/tree/master/docs`}
          target="_blank"
          rel="noreferrer"
          className="hover:text-primary"
        >
          Documentation
        </a>
      </nav>
    </div>
  </footer>
);

export default Footer;
