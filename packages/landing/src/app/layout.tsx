import type { Metadata } from 'next';
import type { FC, ReactNode } from 'react';
import Footer from '@/components/Footer';
import Navbar from '@/components/Navbar';
import './globals.css';

const SITE_URL = 'https://hieudoanm.github.io/companion.kernel.com/';

const themeScript = `try{const t=localStorage.getItem('kernel-companion-theme');if(t==='kernel-light'||t==='kernel-dark')document.documentElement.dataset.theme=t}catch{}`;

export const metadata: Metadata = {
  metadataBase: new URL(SITE_URL),
  title: 'Kernel Companion — Local-first TD-fNIRS and EEG workstation',
  description:
    'Kernel Companion is an independent open-source local-first workstation for Kernel Flow TD-fNIRS moments, integrated EEG, quality monitoring, portable exports, and archive review.',
  keywords: [
    'Kernel Flow',
    'TD-fNIRS',
    'fNIRS',
    'EEG',
    'brain computer interface',
    'neuroscience',
    'Qt',
    'Python'
  ],
  openGraph: {
    siteName: 'Kernel Companion',
    type: 'website',
    title: 'Kernel Companion — Local-first TD-fNIRS and EEG workstation',
    description:
      'Open desktop software for Kernel Flow telemetry, sensor-space geometry, quality review, portable exports, and static archive inspection.',
    url: SITE_URL,
    images: ['/og.png']
  },
  twitter: { card: 'summary_large_image', images: ['/og.png'] }
};

interface RootLayoutProps {
  children: ReactNode;
}

const RootLayout: FC<RootLayoutProps> = ({ children }) => (
  <html lang="en" className="scroll-smooth" data-theme="kernel-dark">
    <head>
      <script dangerouslySetInnerHTML={{ __html: themeScript }} />
    </head>
    <body>
      <Navbar />
      {children}
      <Footer />
    </body>
  </html>
);

export default RootLayout;
