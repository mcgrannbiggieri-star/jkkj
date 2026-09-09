import type { Metadata } from 'next';
import './globals.css';
export const metadata: Metadata = {
  title: 'Jinkun Huang | AI Evaluation & Engineering',
  description: 'Independent evaluation projects with inspectable methods, reproducible results and explicit evidence limits.',
};
export default function RootLayout({children}: Readonly<{children: React.ReactNode}>) {
  return <html lang="en"><body>{children}</body></html>;
}
