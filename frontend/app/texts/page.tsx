'use client';

import { useState, type FormEvent } from 'react';
import { Card, inputStyle, linkStyle, Loaded, PageHeader, Quotation } from '@/components/ui';
import { useApi } from '@/lib/api';
import type { AnnalsEntry, Passage } from '@/lib/types';
import { formatYear } from '@/lib/utils';

export default function TextsPage() {
  return (
    <>
      <PageHeader title="Bible and Annals">
        The two texts behind the timeline: the King James Version, and James Ussher&rsquo;s Annals of the World of the
        1650s, in a modern-English edition.
      </PageHeader>
      <div className="grid items-start gap-6 lg:grid-cols-2">
        <Bible />
        <Annals />
      </div>
    </>
  );
}

const buttonStyle = 'rounded-md bg-slate-900 px-4 py-2 text-sm text-white';

function Bible() {
  const [input, setInput] = useState('Genesis 1:1-5');
  const [asked, setAsked] = useState(input);
  // "2 Kings 17:7" is a reference; anything else is a search for words.
  const isReference = /^\s*([123] )?[a-z][a-z ]* \d+(:\d+)?(-(\d+:)?\d+)?\s*$/i.test(asked);
  const passage = useApi<Passage>(isReference ? '/texts/passage' : null, { reference: asked });
  const search = useApi<{ reference: string; text: string }[]>(isReference || asked.trim().length < 2 ? null : '/texts/bible/search', { q: asked });
  function submit(event: FormEvent) {
    event.preventDefault();
    setAsked(input);
  }
  return (
    <Card title="King James Version">
      <form onSubmit={submit} className="mb-4 flex gap-2">
        <input className={`${inputStyle} min-w-0 flex-1`} value={input} onChange={(e) => setInput(e.target.value)} placeholder="2 Kings 17:7-23, or words to find" aria-label="Passage or words" />
        <button className={buttonStyle}>Find</button>
      </form>
      {isReference ? (
        <Loaded query={passage}>{(data) => <Quotation passage={data} />}</Loaded>
      ) : (
        search.isEnabled && (
          <Loaded query={search}>
            {(verses) =>
              verses.length === 0 ? <p>No verse has these words.</p> : (
                <ul className="space-y-3">
                  {verses.map((verse) => (
                    <li key={verse.reference}>
                      <span className="text-xs text-slate-500">{verse.reference}</span>
                      <p className="font-serif">{verse.text}</p>
                    </li>
                  ))}
                </ul>
              )
            }
          </Loaded>
        )
      )}
    </Card>
  );
}

const PAGE = 20;

function Annals() {
  const [form, setForm] = useState({ q: '', year: '588', era: 'BC' });
  const [asked, setAsked] = useState(form);
  const [offset, setOffset] = useState(0);
  const year = asked.year ? Number(asked.year) * (asked.era === 'BC' ? -1 : 1) : undefined;
  const query = useApi<{ total: number; entries: AnnalsEntry[] }>('/texts/annals', { q: asked.q.trim(), year_start: year, year_end: year, limit: PAGE, offset }, true);
  return (
    <Card title="Annals of the World">
      <form
        className="mb-4 flex flex-wrap gap-2"
        onSubmit={(event) => {
          event.preventDefault();
          setAsked(form);
          setOffset(0);
        }}
      >
        <input className={`${inputStyle} min-w-0 flex-1`} value={form.q} onChange={(e) => setForm({ ...form, q: e.target.value })} placeholder="Words to find" aria-label="Words to find" />
        <input className={`${inputStyle} w-24`} type="number" min={1} max={4004} value={form.year} onChange={(e) => setForm({ ...form, year: e.target.value })} placeholder="Any year" aria-label="Year" />
        <select className={inputStyle} value={form.era} onChange={(e) => setForm({ ...form, era: e.target.value })} aria-label="BC or AD">
          <option>BC</option>
          <option>AD</option>
        </select>
        <button className={buttonStyle}>Find</button>
      </form>
      <Loaded query={query}>
        {({ total, entries }) => (
          <>
            <p className="mb-3 text-sm text-slate-600">{total.toLocaleString('en')} {total === 1 ? 'entry' : 'entries'}. The Annals run from 4004 BC to AD 73.</p>
            <ol className="space-y-4">
              {entries.map((entry) => (
                <li key={entry.number}>
                  <span className="text-xs text-slate-500">Entry {entry.number}, {formatYear(entry.year)}{entry.season && `, ${entry.season}`}</span>
                  <p className="font-serif">{entry.text}</p>
                </li>
              ))}
            </ol>
            <div className="mt-4 flex gap-4 text-sm">
              {offset > 0 && <button className={linkStyle} onClick={() => setOffset(offset - PAGE)}>Previous</button>}
              {offset + PAGE < total && <button className={linkStyle} onClick={() => setOffset(offset + PAGE)}>Next</button>}
            </div>
          </>
        )}
      </Loaded>
    </Card>
  );
}
