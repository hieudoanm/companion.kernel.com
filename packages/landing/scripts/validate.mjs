import fs from 'node:fs';

const requiredFiles = [
  'src/app/page.tsx',
  'src/app/layout.tsx',
  'src/app/globals.css',
  'public/logo.svg',
  'public/favicon.svg',
  'public/og.svg',
  'public/robots.txt',
  'public/llms.txt',
];

for (const file of requiredFiles) {
  if (!fs.existsSync(file)) {
    throw new Error(`Missing required landing file: ${file}`);
  }
}

const page = fs.readFileSync('src/app/page.tsx', 'utf8');
const layout = fs.readFileSync('src/app/layout.tsx', 'utf8');
const config = fs.readFileSync('next.config.ts', 'utf8');
const combined = `${page}\n${layout}`;

const requiredPhrases = [
  'Kernel Companion',
  'TD-fNIRS',
  'integrated EEG',
  'not validated HbO or HbR',
  'packages/data',
];

for (const phrase of requiredPhrases) {
  if (!combined.includes(phrase)) {
    throw new Error(`Landing content is missing required phrase: ${phrase}`);
  }
}

if (/emotiv/i.test(combined)) {
  throw new Error('Landing content contains an Emotiv reference');
}

if (!config.includes("output: 'export'")) {
  throw new Error('Next.js static export is not configured');
}

if (!config.includes('/companion.kernel.com')) {
  throw new Error('GitHub Pages base path is not configured');
}

console.log('landing validation passed');
