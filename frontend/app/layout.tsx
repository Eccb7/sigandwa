import type { Metadata } from 'next';
import type { ReactNode } from 'react';
import './globals.css';
import { Chat } from '@/components/Chat';
import { Navigation } from '@/components/Navigation';
import { Providers } from '@/components/Providers';

export const metadata: Metadata = {
  title: 'Sigandwa: Biblical cliodynamics',
  description: 'Biblical chronology with its sources, its interpretations and tested claims',
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <body>
        <Providers>
          <Navigation />
          <main className="px-4 pt-8 pb-24 sm:px-8 md:ml-56">
            <div className="mx-auto max-w-6xl">{children}</div>
          </main>
          <Chat />
        </Providers>
      </body>
    </html>
  );
}
