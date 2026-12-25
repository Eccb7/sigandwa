import type { UseQueryResult } from '@tanstack/react-query';
import type { ReactNode } from 'react';
import type { Passage, Source } from '@/lib/types';

export function PageHeader({ title, children }: { title: string; children: ReactNode }) {
  return (
    <header className="mb-6">
      <h1 className="font-serif text-3xl font-semibold text-slate-900">{title}</h1>
      <p className="mt-2 max-w-3xl text-slate-600">{children}</p>
    </header>
  );
}

export function Card({ title, note, children }: { title?: string; note?: ReactNode; children: ReactNode }) {
  return (
    <section className="rounded-lg border border-slate-200 bg-white p-5">
      {title && <h2 className="text-lg font-semibold text-slate-900">{title}</h2>}
      {note && <p className="mt-1 max-w-3xl text-sm text-slate-600">{note}</p>}
      <div className={title || note ? 'mt-4' : ''}>{children}</div>
    </section>
  );
}

export function Notice({ children }: { children: ReactNode }) {
  return <p className="rounded-lg border border-slate-200 bg-white p-4 text-slate-700">{children}</p>;
}

/** Show the data of a query, or say that it is loading or has failed. */
export function Loaded<T>({ query, children }: { query: UseQueryResult<T, Error>; children: (data: T) => ReactNode }) {
  if (query.data !== undefined) return <>{children(query.data)}</>;
  if (query.error) return <Notice>{query.error.message}</Notice>;
  return <p className="p-4 text-slate-500">Loading…</p>;
}

export function Caveats({ items }: { items: string[] }) {
  return (
    <div className="mt-4 text-sm text-slate-600">
      <h3 className="font-medium text-slate-800">What to keep in mind</h3>
      <ul className="mt-1 list-disc space-y-1 pl-5">
        {items.map((item) => (
          <li key={item}>{item}</li>
        ))}
      </ul>
    </div>
  );
}

/** Whether a tested claim held, in words and not by colour alone. */
export function Outcome({ supported }: { supported: boolean }) {
  return (
    <span
      className={`inline-block whitespace-nowrap rounded border px-2 py-0.5 text-xs font-medium ${
        supported ? 'border-blue-300 bg-blue-50 text-blue-900' : 'border-slate-300 bg-slate-50 text-slate-700'
      }`}
    >
      {supported ? 'Supported' : 'Not supported'}
    </span>
  );
}

export function SourceLine({ source, citation }: { source: Source | null; citation?: string | null }) {
  if (!source) return null;
  const details = [source.author, source.title, citation].filter(Boolean).join(', ');
  return (
    <p className="mt-1 text-xs text-slate-500">
      Source: {source.url ? <a className="underline" href={source.url}>{details}</a> : details}
      {source.year ? ` (${source.year})` : ''}
    </p>
  );
}

export function Quotation({ passage }: { passage: Passage }) {
  return (
    <figure>
      <blockquote className="max-h-72 overflow-y-auto font-serif leading-relaxed text-slate-800">
        {passage.verses.map((verse, index) => (
          <span key={`${verse.chapter}:${verse.verse}`}>
            <sup className="mr-0.5 text-xs text-slate-500">
              {index === 0 || verse.verse === 1 ? `${verse.chapter}:${verse.verse}` : verse.verse}
            </sup>
            {verse.text}{' '}
          </span>
        ))}
      </blockquote>
      <figcaption className="mt-1 text-xs text-slate-500">
        {passage.reference}, King James Version
        {passage.truncated && `. First ${passage.verses.length} of ${passage.total_verses} verses`}
      </figcaption>
    </figure>
  );
}

export const inputStyle =
  'rounded-md border border-slate-300 bg-white px-3 py-2 text-sm text-slate-900 placeholder:text-slate-500';
export const linkStyle = 'text-left text-blue-700 underline-offset-2 hover:underline';
