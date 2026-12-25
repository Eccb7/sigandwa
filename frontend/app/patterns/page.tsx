'use client';

import Link from 'next/link';
import { useState } from 'react';
import { EventPanel } from '@/components/EventPanel';
import { Card, linkStyle, Loaded, PageHeader } from '@/components/ui';
import { useApi } from '@/lib/api';
import type { Pattern, Results } from '@/lib/types';
import { formatYears } from '@/lib/utils';

export default function PatternsPage() {
  const patterns = useApi<Pattern[]>('/patterns/');
  const results = useApi<Results>('/cliodynamics/results');
  const [eventId, setEventId] = useState<number | null>(null);
  return (
    <>
      <PageHeader title="Patterns">
        Cycles the Bible suggests in history, held here as hypotheses. The examples were chosen because they fit, so they
        illustrate a pattern and do not prove it. A fair test has to count the cases that do not fit too.
      </PageHeader>
      <Loaded query={patterns}>
        {(data) => (
          <div className="grid gap-5 lg:grid-cols-2">
            {data.map((pattern) => (
              <Card key={pattern.id} title={pattern.name}>
                <p className="text-slate-700">{pattern.description}.</p>
                <dl className="mt-3 space-y-2 text-sm">
                  <Row name="Begins with">{pattern.preconditions.join(', ')}</Row>
                  <Row name="Leads to">{pattern.outcomes.join(', ')}</Row>
                  <Row name="Based on">{pattern.biblical_basis}</Row>
                  <Row name="Examples">
                    {pattern.examples.length === 0 && 'None entered'}
                    <ul>
                      {pattern.examples.map((example) => (
                        <li key={example.event_id}>
                          <button className={linkStyle} onClick={() => setEventId(example.event_id)}>{example.name}</button>, {formatYears(example.year_start, example.year_end)}
                        </li>
                      ))}
                    </ul>
                  </Row>
                  <Row name="Tested?"><TestResult pattern={pattern} results={results.data} /></Row>
                </dl>
              </Card>
            ))}
          </div>
        )}
      </Loaded>
      {eventId !== null && <EventPanel key={eventId} id={eventId} onClose={() => setEventId(null)} />}
    </>
  );
}

function Row({ name, children }: { name: string; children: React.ReactNode }) {
  return (
    <div className="grid grid-cols-[6rem_1fr] gap-2">
      <dt className="text-slate-500">{name}</dt>
      <dd className="text-slate-800">{children}</dd>
    </div>
  );
}

function TestResult({ pattern, results }: { pattern: Pattern; results?: Results }) {
  if (!pattern.test) return 'Not yet. No data set covers it.';
  if (!results) return null;
  if (pattern.test === 'judges') return <>In part. {results.judges.conclusion}</>;
  const { conclusions } = results.kings;
  return (
    <>
      Yes, on the kings of Judah: {conclusions.filter((c) => c.supported).length} of {conclusions.length} claims
      supported. <Link className="text-blue-700 underline" href="/kings">See the test</Link>
    </>
  );
}
