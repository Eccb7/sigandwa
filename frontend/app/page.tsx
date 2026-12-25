'use client';

import Link from 'next/link';
import { Card, Loaded, Outcome, PageHeader } from '@/components/ui';
import { useApi } from '@/lib/api';
import type { Results } from '@/lib/types';
import { formatP } from '@/lib/utils';

const SECTIONS = [
  { href: '/timeline', name: 'Timeline', text: 'Events from Creation to today, each with its date by Ussher and by modern scholarship.' },
  { href: '/kings', name: 'Kings', text: 'All 39 reigns of Israel and Judah: how the Bible judged each ruler and how each reign ended.' },
  { href: '/prophecies', name: 'Prophecies', text: 'Daniel, Isaiah and Jeremiah as read by different traditions, side by side.' },
  { href: '/patterns', name: 'Patterns', text: 'Cycles the Bible suggests, and which of them have been tested.' },
  { href: '/cliodynamics', name: 'Cliodynamics', text: 'Claims tested against data, country statistics, and a model of how states rise and collapse.' },
  { href: '/texts', name: 'Bible and Annals', text: "Search the King James Version and 6,988 entries of Ussher's Annals of the World." },
];

export default function Home() {
  const results = useApi<Results>('/cliodynamics/results');
  return (
    <>
      <PageHeader title="Biblical history, with its sources">
        Sigandwa studies history through the Bible and through data. It keeps three things apart: what the text says, how
        a tradition interprets it, and what other evidence shows. Claims about history are tested, and the result is
        reported whichever way it falls.
      </PageHeader>
      <div className="space-y-6">
        <Card title="What the tests found so far">
          <Loaded query={results}>{(data) => <Findings results={data} />}</Loaded>
        </Card>
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {SECTIONS.map((section) => (
            <Link key={section.href} href={section.href} className="rounded-lg border border-slate-200 bg-white p-5 hover:border-blue-400">
              <h2 className="font-semibold text-slate-900">{section.name}</h2>
              <p className="mt-1 text-sm text-slate-600">{section.text}</p>
            </Link>
          ))}
        </div>
      </div>
    </>
  );
}

function Findings({ results }: { results: Results }) {
  const { models, gain_from_pressures: gain } = results.instability;
  const rows = [
    ...results.kings.conclusions.map((c) => ({ ...c, result: `${c.result} (p = ${formatP(c.p_value)})` })),
    {
      claim: 'Population pressures help to foresee armed conflict',
      supported: gain.supported,
      result: `Accuracy ${models.combined.auc.toFixed(2)} with them, ${models.baseline.auc.toFixed(2)} without them`,
    },
  ];
  return (
    <>
      <ul className="divide-y divide-slate-100">
        {rows.map((row) => (
          <li key={row.claim} className="flex flex-wrap items-baseline justify-between gap-x-4 gap-y-1 py-3">
            <div>
              <p className="font-medium text-slate-900">{row.claim}</p>
              <p className="text-sm text-slate-600">{row.result}</p>
            </div>
            <Outcome supported={row.supported} />
          </li>
        ))}
      </ul>
      <p className="mt-3 text-sm text-slate-600">
        The methods and their limits are on the <Link className="text-blue-700 underline" href="/cliodynamics">Cliodynamics</Link> page.
      </p>
    </>
  );
}
