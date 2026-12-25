'use client';

import { useState } from 'react';
import { EventPanel } from '@/components/EventPanel';
import { Card, linkStyle, Loaded, PageHeader, Quotation, SourceLine } from '@/components/ui';
import { useApi } from '@/lib/api';
import type { Prophecy } from '@/lib/types';
import { formatYear } from '@/lib/utils';

export default function PropheciesPage() {
  const query = useApi<Prophecy[]>('/prophecies/');
  const [chosen, setChosen] = useState<number | null>(null);
  const [eventId, setEventId] = useState<number | null>(null);
  return (
    <>
      <PageHeader title="Prophecies">
        One text, several readings. Each tradition is given in its own words and with its own source, and none is
        presented as settled.
      </PageHeader>
      <Loaded query={query}>
        {(prophecies) => {
          const prophecy = prophecies.find((p) => p.id === chosen) ?? prophecies[0];
          if (!prophecy) return <p>No prophecies are loaded.</p>;
          return (
            <div className="grid gap-6 lg:grid-cols-[12rem_1fr]">
              <nav className="flex flex-wrap gap-1 lg:block lg:space-y-1" aria-label="Prophecies">
                {prophecies.map((p) => (
                  <button
                    key={p.id}
                    onClick={() => setChosen(p.id)}
                    aria-current={p.id === prophecy.id}
                    className={`rounded-md px-3 py-2 text-left text-sm lg:w-full ${p.id === prophecy.id ? 'bg-slate-900 text-white' : 'hover:bg-slate-200'}`}
                  >
                    {p.reference}
                  </button>
                ))}
              </nav>
              <div className="space-y-6">
                <TextCard prophecy={prophecy} />
                {prophecy.interpretations.map((reading) => (
                  <Reading key={reading.tradition} reading={reading} prophecy={prophecy} onEvent={setEventId} />
                ))}
              </div>
            </div>
          );
        }}
      </Loaded>
      {eventId !== null && <EventPanel key={eventId} id={eventId} onClose={() => setEventId(null)} />}
    </>
  );
}

function TextCard({ prophecy }: { prophecy: Prophecy }) {
  const detail = useApi<Prophecy>(`/prophecies/${prophecy.id}`);
  return (
    <Card title={prophecy.reference} note={prophecy.summary}>
      {prophecy.year_declared !== null && (
        <p className="mb-3 text-sm text-slate-600">
          Traditional date: about {formatYear(prophecy.year_declared)}.
        </p>
      )}
      <Loaded query={detail}>{(data) => data.passage && <Quotation passage={data.passage} />}</Loaded>
    </Card>
  );
}

function Reading({ reading, prophecy, onEvent }: { reading: Prophecy['interpretations'][number]; prophecy: Prophecy; onEvent: (id: number) => void }) {
  const names = Object.fromEntries(prophecy.elements.map((element) => [element.id, element.description]));
  return (
    <Card title={reading.tradition}>
      <p className="text-slate-800">{reading.summary}</p>
      <SourceLine source={reading.source} />
      {reading.links.length > 0 && (
        <table className="mt-4 w-full text-sm">
          <tbody>
            {reading.links.map((link, index) => (
              <tr key={index} className="border-t border-slate-100 align-top">
                <td className="w-1/2 py-2 pr-4 text-slate-700">{link.elements.map((id) => names[id] ?? id).join(', ')}</td>
                <td className="py-2">
                  <button className={linkStyle} onClick={() => onEvent(link.event_id)}>{link.event_name}</button>
                  {link.status === 'partial' && <span className="text-slate-600"> (in part)</span>}
                  {!link.elements.some((id) => names[id] === link.explanation) && (
                    <span className="block text-xs text-slate-600">{link.explanation}</span>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
      {reading.spans.length > 0 && (
        <div className="mt-4 text-sm">
          <h3 className="font-medium text-slate-900">How this reading counts the years</h3>
          <ul className="mt-1 space-y-1">
            {reading.spans.map((span) => (
              <li key={span.label}>
                {span.label}: {formatYear(span.start_year)} to {formatYear(span.end_year)}, {span.years} years.{' '}
                {span.note && <span className="text-slate-600">{span.note}.</span>}
              </li>
            ))}
          </ul>
        </div>
      )}
    </Card>
  );
}
