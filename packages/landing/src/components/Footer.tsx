import type { FC } from 'react';

const GITHUB_URL = 'https://github.com/hieudoanm/companion.kernel.com';

const Footer: FC = () => (
  <footer className="site-footer">
    <div className="container footer-grid">
      <div>
        <strong>Kernel Companion</strong>
        <p>Local-first research software for Kernel Flow optical and EEG telemetry.</p>
      </div>
      <nav aria-label="Footer navigation">
        <a href={GITHUB_URL} target="_blank" rel="noreferrer">
          Source
        </a>
        <a href={`${GITHUB_URL}/tree/master/packages/apps/cross/qt`} target="_blank" rel="noreferrer">
          Desktop app
        </a>
        <a href={`${GITHUB_URL}/tree/master/packages/data`} target="_blank" rel="noreferrer">
          Data toolkit
        </a>
      </nav>
    </div>
  </footer>
);

export default Footer;
