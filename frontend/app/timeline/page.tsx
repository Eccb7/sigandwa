'use client';

import { scaleLinear } from 'd3';
import { useMemo, useState } from 'react';
import { COLORS, INK, Tooltip, useWidth } from '@/components/charts';
import { EventPanel } from '@/components/EventPanel';
import { Card, inputStyle, Loaded, PageHeader } from '@/components/ui';
import { useApi } from '@/lib/api';
import type { Chronology, TimelineEvent } from '@/lib/types';
import { formatYear, formatYears, label } from '@/lib/utils';

export default function TimelinePage() {
  const [chronology, setChronology] = useState<Chronology>('ussher');
  const [search, setSearch] = useState('');
  const [era, setEra] = useState('');
  const [type, setType] = useState('');
  const [selected, setSelected] = useState<number | null>(null);
  const query = useApi<TimelineEvent[]>('/chronology/events', { chronology, limit: 1000 }, true);

  const events = useMemo(() => query.data ?? [], [query.data]);
  const eras = [...new Set(events.map((event) => event.era))];
  const types = [...new Set(events.map((event) => event.event_type))].sort();
  const shown = useMemo(() => {
    const needle = search.trim().toLowerCase();
    return events.filter(
      (event) =>
        (!era || event.era === era) &&
        (!type || event.event_type === type) &&
        `${event.name} ${event.description} ${event.biblical_source}`.toLowerCase().includes(needle)
    );
  }, [events, search, era, type]);

  return (
    <>
      <PageHeader title="Timeline">
        Ussher and modern scholars often date the same event differently. Choose whose dates to follow. Where the chosen
        one gives no date, the other is used and marked.
      </PageHeader>
      <div className="mb-4 flex flex-wrap items-center gap-3">
        <fieldset className="flex rounded-md border border-slate-300 bg-white p-0.5 text-sm">
          <legend className="sr-only">Chronology</legend>
          {(['ussher', 'modern'] as const).map((value) => (
            <label key={value} className={`cursor-pointer rounded px-3 py-1.5 ${chronology === value ? 'bg-slate-900 text-white' : 'text-slate-700'}`}>
              <input type="radio" name="chronology" className="sr-only" checked={chronology === value} onChange={() => setChronology(value)} />
              {value === 'ussher' ? 'Ussher' : 'Modern'}
            </label>
          ))}
        </fieldset>
        <input className={inputStyle} placeholder="Search events" aria-label="Search events" value={search} onChange={(e) => setSearch(e.target.value)} />
        <Choice name="All eras" value={era} options={eras} onChange={setEra} />
        <Choice name="All kinds" value={type} options={types} onChange={setType} />
      </div>
      <Loaded query={query}>
        {() => (
          <div className="space-y-6">
            <Card>
              <Dots events={shown} types={types} onSelect={setSelected} />
            </Card>
            <Card title={`${shown.length} ${shown.length === 1 ? 'event' : 'events'}`}>
              <ul className="divide-y divide-slate-100">
                {shown.map((event) => (
                  <li key={event.id}>
                    <button onClick={() => setSelected(event.id)} className="grid w-full gap-x-4 py-3 text-left hover:bg-slate-50 sm:grid-cols-[11rem_1fr]">
                      <span className="text-sm text-slate-700 tabular-nums">
                        {formatYears(event.year_start, event.year_end)}
                        {event.chronology && event.chronology !== chronology && (
                          <span className="block text-xs text-slate-500">{event.chronology === 'ussher' ? 'Ussher' : 'Modern'} date</span>
                        )}
                      </span>
                      <span>
                        <span className="font-medium text-slate-900">{event.name}</span>
                        <span className="block text-sm text-slate-600">{event.description}</span>
                      </span>
                    </button>
                  </li>
                ))}
              </ul>
              {shown.length === 0 && <p className="text-slate-600">No event matches.</p>}
            </Card>
          </div>
        )}
      </Loaded>
      {selected !== null && <EventPanel key={selected} id={selected} onClose={() => setSelected(null)} />}
    </>
  );
}

function Choice({ name, value, options, onChange }: { name: string; value: string; options: string[]; onChange: (value: string) => void }) {
  return (
    <select className={inputStyle} aria-label={name} value={value} onChange={(event) => onChange(event.target.value)}>
      <option value="">{name}</option>
      {options.map((option) => <option key={option} value={option}>{label(option)}</option>)}
    </select>
  );
}

const ROW = 34;

/** Each event as a dot, one row for each kind. A thin line shows how uncertain a date is. */
function Dots({ events, types, onSelect }: { events: TimelineEvent[]; types: string[]; onSelect: (id: number) => void }) {
  const { ref, width } = useWidth();
  const [hover, setHover] = useState<TimelineEvent | null>(null);
  const left = 76;
  const years = events.flatMap((e) => [e.year_start_min ?? e.year_start, e.year_end ?? e.year_start, e.year_start_max ?? e.year_start]);
  const from = events.length ? Math.min(...years) : -4004;
  const to = events.length ? Math.max(...years) : 2025;
  const x = scaleLinear([from, to === from ? from + 1 : to], [left + 10, Math.max(left + 20, width - 30)]);
  const row = (event: TimelineEvent) => types.indexOf(event.event_type) * ROW + ROW / 2;
  const height = types.length * ROW + 24;
  return (
    <div ref={ref} className="relative">
      <svg width={width} height={height} role="img" aria-label="Events by year and kind. The list below gives the same events.">
        {types.map((type, index) => (
          <g key={type}>
            <line x1={left} x2={width} y1={index * ROW + ROW / 2} y2={index * ROW + ROW / 2} stroke={INK.grid} />
            <text x={left - 8} y={index * ROW + ROW / 2} dy="0.32em" textAnchor="end" fontSize={12} fill={INK.soft}>{label(type)}</text>
          </g>
        ))}
        {x.ticks(Math.max(2, Math.floor(width / 110))).filter((tick) => tick !== 0 && Number.isInteger(tick)).map((tick) => (
          <text key={tick} x={x(tick)} y={height - 6} textAnchor="middle" fontSize={11} fill={INK.soft}>{formatYear(tick)}</text>
        ))}
        {events.map((event) => (
          <line
            key={event.id}
            x1={x(event.year_start_min ?? event.year_start)}
            x2={x(Math.max(event.year_start_max ?? event.year_start, event.year_end ?? event.year_start))}
            y1={row(event)} y2={row(event)} stroke={COLORS.blue} strokeWidth={2} strokeOpacity={0.45}
          />
        ))}
        {events.map((event) => (
          <circle
            key={event.id} cx={x(event.year_start)} cy={row(event)} r={hover?.id === event.id ? 7 : 5}
            fill={COLORS.blue} stroke="white" strokeWidth={2} className="cursor-pointer"
            onPointerEnter={() => setHover(event)} onPointerLeave={() => setHover(null)} onClick={() => onSelect(event.id)}
          />
        ))}
      </svg>
      {hover && (
        <Tooltip x={x(hover.year_start)} y={row(hover) + 10} width={width}>
          <p className="font-medium">{hover.name}</p>
          <p>{formatYears(hover.year_start, hover.year_end)}</p>
        </Tooltip>
      )}
    </div>
  );
}
