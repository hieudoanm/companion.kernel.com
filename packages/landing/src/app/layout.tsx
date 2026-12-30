import type { Metadata } from 'next';
import type { FC, ReactNode } from 'react';
import Footer from '@/components/Footer';
import Navbar from '@/components/Navbar';
import './globals.css';

const SITE_URL = 'https://hieudoanm.github.io/companion.kernel.com/';

export const metadata: Metadata = {
  metadataBase: new URL(SITE_URL),
  title: 'Kernel Companion — Local-first TD-fNIRS and EEG workstation',
  description:
    'Kernel Companion is an open, local-first desktop workstation for Kernel Flow TD-fNIRS moments, integrated EEG, session monitoring, export, and leakage-aware cognitive-aging analysis.',
  keywords: [
    'Kernel Flow',
    'TD-fNIRS',
    'fNIRS',
    'EEG',
    'brain computer interface',
    'neuroscience',
    'Qt',
    'Python',
  ],
  openGraph: {
    siteName: 'Kernel Companion',
    type: 'website',
    title: 'Kernel Companion — Local-first TD-fNIRS and EEG workstation',
    description:
      'Open desktop software for Kernel Flow telemetry, session quality, portable exports, and cautious cognitive-aging research.',
    url: SITE_URL,
    images: ['/og.svg'],
  },
  twitter: { card: 'summary_large_image', images: ['/og.svg'] },
};

interface RootLayoutProps {
  children: ReactNode;
}

const RootLayout: FC<RootLayoutProps> = ({ children }) => (
  <html lang="en" className="scroll-smooth">
    <body>
      <Navbar />
      {children}
      <Footer />
    </body>
  </html>
);

export default RootLayout;
