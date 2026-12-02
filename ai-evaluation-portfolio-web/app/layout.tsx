import type { Metadata } from 'next';
import './globals.css';
export const metadata: Metadata = {
  title: 'AI Evaluation & Engineering Portfolio | Jinkun Huang',
  description: '2026 public portfolio edition: seven inspectable case studies across AI response, code and model evaluation, Chinese language and search quality, and annotation QA.',
};
export default function RootLayout({children}: Readonly<{children: React.ReactNode}>) {
  return <html lang="en"><body>{children}</body></html>;
}
