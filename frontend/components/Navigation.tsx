'use client';

import { BookOpen, Calendar, Crown, Home, LineChart, Menu, Network, Repeat, ScrollText, X } from 'lucide-react';
import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { useState } from 'react';

const PAGES = [
  { name: 'Home', href: '/', icon: Home },
  { name: 'Timeline', href: '/timeline', icon: Calendar },
  { name: 'Kings', href: '/kings', icon: Crown },
  { name: 'Prophecies', href: '/prophecies', icon: ScrollText },
  { name: 'Patterns', href: '/patterns', icon: Repeat },
  { name: 'Cliodynamics', href: '/cliodynamics', icon: LineChart },
  { name: 'Bible and Annals', href: '/texts', icon: BookOpen },
  { name: 'Connections', href: '/graph', icon: Network },
];

export function Navigation() {
  const pathname = usePathname();
  const [open, setOpen] = useState(false);
  return (
    <div className="bg-slate-900 text-slate-200 md:fixed md:inset-y-0 md:w-56">
      <div className="flex items-center justify-between px-5 py-4">
        <Link href="/" className="font-serif text-xl font-semibold text-white">
          Sigandwa
        </Link>
        <button className="p-2 md:hidden" onClick={() => setOpen(!open)} aria-expanded={open} aria-label="Menu">
          {open ? <X className="h-5 w-5" /> : <Menu className="h-5 w-5" />}
        </button>
      </div>
      <nav className={`${open ? 'block' : 'hidden'} space-y-1 px-3 pb-4 md:block`}>
        {PAGES.map(({ name, href, icon: Icon }) => (
          <Link
            key={href}
            href={href}
            onClick={() => setOpen(false)}
            aria-current={pathname === href ? 'page' : undefined}
            className={`flex items-center gap-3 rounded-md px-3 py-2 text-sm ${
              pathname === href ? 'bg-slate-700 text-white' : 'hover:bg-slate-800'
            }`}
          >
            <Icon className="h-4 w-4" aria-hidden /> {name}
          </Link>
        ))}
      </nav>
    </div>
  );
}
