'use client';

import { X } from 'lucide-react';
import { useEffect, useRef, type ReactNode } from 'react';
import { useApi } from '@/lib/api';
import type { EventDetail, Statement } from '@/lib/types';
import { formatYears, label } from '@/lib/utils';
import { Loaded, Quotation, SourceLine } from './ui';

const CHRONOLOGY_NAMES = { ussher: 'Ussher', modern: 'Modern scholarship' };

/** One event, with what the Bible says, how it is read and outside evidence kept apart. */
export function EventPanel({ id, onClose }: { id: number; onClose: () => void }) {
  const query = useApi<EventDetail>(`/chronology/events/${id}`);
  const dialog = useRef<HTMLDialogElement>(null);
  useEffect(() => {
    dialog.current?.showModal();
  }, []);

  return (
    <dialog
      ref={dialog}
      onClose={onClose}
      onClick={(event) => event.target === dialog.current && onClose()}
      className="fixed inset-y-0 right-0 left-auto m-0 h-dvh max-h-none w-full max-w-2xl overflow-y-auto bg-white p-0 backdrop:bg-black/40"
    >
      <div className="p-6">
        <button onClick={onClose} className="float-right p-2 text-slate-500 hover:text-slate-900" aria-label="Close">
          <X className="h-5 w-5" />
        </button>
        <Loaded query={query}>{(event) => <Details event={event} />}</Loaded>
      </div>
    </dialog>
  );
}

function Details({ event }: { event: EventDetail }) {
  return (
    <div className="space-y-7">
      <div>
        <h2 className="font-serif text-2xl font-semibold text-slate-900">{event.name}</h2>
        <p className="mt-1 text-sm text-slate-500">
          {label(event.era)} · {label(event.event_type)}
        </p>
        {event.description && <p className="mt-3 text-slate-700">{event.description}.</p>}
      </div>

      <Section title="Date">
        {event.dates.length === 0 && <p>{formatYears(event.year_start, event.year_end)}, without a source.</p>}
        {event.dates.map((date) => (
          <div key={date.chronology}>
            <p>
              <span className="font-medium">{formatYears(date.year_start, date.year_end)}</span>{' '}
              <span className="text-slate-600">{CHRONOLOGY_NAMES[date.chronology]}</span>
              {date.year_min !== null && date.year_max !== null && (
                <span className="text-slate-600">. Possible range {formatYears(date.year_min, date.year_max)}</span>
              )}
            </p>
            {date.basis && <p className="text-sm text-slate-600">{date.basis}.</p>}
            {date.annals_text && (
              <details className="mt-1 text-sm text-slate-600">
                <summary className="cursor-pointer">Annals of the World, entry {date.annals_entry}</summary>
                <p className="mt-1 max-h-48 overflow-y-auto font-serif">{date.annals_text}</p>
              </details>
            )}
            {date.chronology === 'modern' && <SourceLine source={date.source} />}
          </div>
        ))}
      </Section>

      <Section title="What the Bible says">
        {event.text.map((passage) => (
          <Quotation key={passage.reference} passage={passage} />
        ))}
        {event.text.length === 0 && <p className="text-slate-600">The Bible does not report this event.</p>}
      </Section>

      <Section title="How it is interpreted">
        <Statements items={event.interpretations} />
        {event.prophecies.length > 0 && (
          <ul className="space-y-1 text-sm">
            {event.prophecies.map((link, index) => (
              <li key={index}>
                <span className="font-medium">{link.tradition ?? 'Unattributed'}:</span> linked to {link.reference} (
                {link.explanation})
              </li>
            ))}
          </ul>
        )}
        {event.interpretations.length + event.prophecies.length === 0 && (
          <p className="text-slate-600">No interpretation recorded.</p>
        )}
      </Section>

      <Section title="Evidence outside the Bible">
        <Statements items={event.evidence} />
        {event.evidence.length === 0 && (
          <p className="text-slate-600">None recorded here. That means it has not been entered, not that none exists.</p>
        )}
      </Section>
    </div>
  );
}

function Section({ title, children }: { title: string; children: ReactNode }) {
  return (
    <section>
      <h3 className="mb-2 border-b border-slate-200 pb-1 text-sm font-semibold text-slate-900">{title}</h3>
      <div className="space-y-3 text-slate-800">{children}</div>
    </section>
  );
}

function Statements({ items }: { items: Statement[] }) {
  return items.map((item) => (
    <div key={item.statement}>
      {item.tradition && <p className="text-sm font-medium">{item.tradition}</p>}
      <p>{item.statement}</p>
      <SourceLine source={item.source} citation={item.citation} />
    </div>
  ));
}
