'use client';

import { scaleLinear } from 'd3';
import { useState } from 'react';
import { COLORS, INK, Legend, Tooltip, useWidth } from '@/components/charts';
import { Card, Caveats, Loaded, Outcome, PageHeader } from '@/components/ui';
import { useApi } from '@/lib/api';
import type { King, KingsSummary, Results } from '@/lib/types';
import { formatP, formatYear, formatYears, label } from '@/lib/utils';

const VERDICT_COLORS = { good: COLORS.blue, evil: COLORS.orange, mixed: COLORS.aqua, none: INK.muted };
const VERDICT_NAMES = { good: 'Did right', evil: 'Did evil', mixed: 'Mixed', none: 'No verdict given' };

function length(king: King): string {
  const parts = [[king.reign_years, 'year'], [king.reign_months, 'month'], [king.reign_days, 'day']] as const;
  return parts.filter(([n]) => n).map(([n, unit]) => `${n} ${unit}${n === 1 ? '' : 's'}`).join(', ');
}

export default function KingsPage() {
  const kings = useApi<King[]>('/cliodynamics/kings');
  const results = useApi<Results>('/cliodynamics/results');
  return (
    <>
      <PageHeader title="Kings of Israel and Judah">
        Deuteronomy, Kings and Chronicles teach that a ruler&rsquo;s faithfulness shapes the nation&rsquo;s fate. The books
        judge almost every ruler and tell how each reign ended, so the claim can be tested on their own report.
      </PageHeader>
      <div className="space-y-6">
        <Loaded query={kings}>
          {(data) => (
            <Card title="Every reign and its verdict" note="Dates by modern scholarship (Thiele). A cross marks a ruler who was killed, deposed or took their own life. Overlapping bars are shared reigns.">
              <Legend items={(['good', 'evil', 'mixed', 'none'] as const).map((v) => ({ name: VERDICT_NAMES[v], color: VERDICT_COLORS[v] }))} />
              <div className="grid gap-8 lg:grid-cols-2">
                {(['Judah', 'Israel'] as const).map((kingdom) => (
                  <Reigns key={kingdom} kingdom={kingdom} kings={data.filter((king) => king.kingdom === kingdom)} />
                ))}
              </div>
            </Card>
          )}
        </Loaded>
        <Loaded query={results}>{(data) => <Tests kings={data.kings} />}</Loaded>
        <Loaded query={kings}>{(data) => <KingsTable kings={data} />}</Loaded>
      </div>
    </>
  );
}

const ROW = 20;

function Reigns({ kingdom, kings }: { kingdom: string; kings: King[] }) {
  const { ref, width } = useWidth();
  const [hover, setHover] = useState<number | null>(null);
  const left = 112;
  const x = scaleLinear([-935, -580], [left, Math.max(left + 1, width - 14)]);
  const height = kings.length * ROW + 24;
  const active = hover === null ? null : kings[hover];
  return (
    <div>
      <h3 className="mb-1 text-sm font-medium text-slate-900">{kingdom}</h3>
      <div ref={ref} className="relative">
        <svg width={width} height={height} role="img" aria-label={`Reigns of ${kingdom}. The table below gives the same facts.`}>
          {[-900, -800, -700, -600].map((tick) => (
            <g key={tick}>
              <line x1={x(tick)} x2={x(tick)} y1={0} y2={height - 20} stroke={INK.grid} />
              <text x={x(tick)} y={height - 6} textAnchor="middle" fontSize={11} fill={INK.soft}>{formatYear(tick)}</text>
            </g>
          ))}
          {kings.map((king, index) => {
            const start = x(king.modern_start);
            const end = Math.max(start + 3, x(king.modern_end));
            const y = index * ROW + ROW / 2;
            return (
              <g key={king.order} onPointerEnter={() => setHover(index)} onPointerLeave={() => setHover(null)}>
                <rect x={0} y={index * ROW} width={width} height={ROW} fill={hover === index ? '#f1f5f9' : 'transparent'} />
                <text x={left - 8} y={y} dy="0.32em" textAnchor="end" fontSize={12} fill={INK.strong}>{king.name}</text>
                <rect x={start} y={y - 5} width={end - start} height={10} rx={2} fill={VERDICT_COLORS[king.verdict]} />
                {king.end !== 'natural' && (
                  <path d={`M${end + 4},${y - 4}l8,8m0,-8l-8,8`} stroke={INK.strong} strokeWidth={1.5} />
                )}
              </g>
            );
          })}
        </svg>
        {active && hover !== null && (
          <Tooltip x={x(active.modern_end)} y={(hover + 1) * ROW} width={width}>
            <p className="font-medium">{active.name}, {formatYears(active.modern_start, active.modern_end)}</p>
            <p>{length(active)} ({active.reign_ref})</p>
            <p>{VERDICT_NAMES[active.verdict]}{active.verdict_ref && ` (${active.verdict_ref})`}</p>
            <p>{active.end === 'natural' ? 'Died in office' : label(active.end)} ({active.end_ref})</p>
          </Tooltip>
        )}
      </div>
    </div>
  );
}

function Tests({ kings }: { kings: Results['kings'] }) {
  const groups: [string, KingsSummary][] = [
    ['Judah, all kings', kings.judah],
    ['Judah without Manasseh', kings.judah_without_manasseh],
    ['Judah without its last four kings', kings.judah_without_last_four],
    ['Both kingdoms together', kings.both_kingdoms],
  ];
  const count = (part: { count: number; total: number }) => `${part.count} of ${part.total}`;
  return (
    <Card
      title="Did evil kings fare worse?"
      note="Only Judah had kings of both kinds, so it gives the fair comparison. p is the chance of a difference this large if verdict and fate were unrelated. Below 0.05 counts as support."
    >
      <ul className="mb-5 divide-y divide-slate-100">
        {kings.conclusions.map((item) => (
          <li key={item.claim} className="flex flex-wrap items-baseline justify-between gap-2 py-2">
            <span>
              <span className="font-medium">{item.claim}.</span> <span className="text-slate-600">{item.result}</span>
            </span>
            <Outcome supported={item.supported} />
          </li>
        ))}
      </ul>
      <div className="overflow-x-auto">
        <table className="w-full text-sm">
          <thead className="text-left text-slate-600">
            <tr className="border-b border-slate-200">
              <th className="py-2 pr-4 font-medium">Group</th>
              <th className="pr-4 font-medium">Killed or deposed: evil, good</th>
              <th className="pr-4 font-medium">Defeated: evil, good</th>
              <th className="font-medium">Average reign: evil, good</th>
            </tr>
          </thead>
          <tbody>
            {groups.map(([name, group]) => (
              <tr key={name} className="border-b border-slate-100">
                <td className="py-2 pr-4">{name}</td>
                <td className="pr-4">{count(group.violent_end.evil)}, {count(group.violent_end.good)} (p = {formatP(group.violent_end.p_value)})</td>
                <td className="pr-4">{count(group.defeat.evil)}, {count(group.defeat.good)} (p = {formatP(group.defeat.p_value)})</td>
                <td>{group.reign_length.evil_mean}, {group.reign_length.good_mean} years (p = {formatP(group.reign_length.p_value)})</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p className="mt-4 text-sm text-slate-700">
        The clearest contrast is between the kingdoms. Israel had {kings.stability.Israel.houses} ruling houses in{' '}
        {kings.stability.Israel.kings} reigns, averaging {kings.stability.Israel.mean_reign} years. Judah had{' '}
        {kings.stability.Judah.kings} reigns averaging {kings.stability.Judah.mean_reign} years, all of the house of David
        except Athaliah&rsquo;s.
      </p>
      <Caveats items={kings.caveats} />
    </Card>
  );
}

function KingsTable({ kings }: { kings: King[] }) {
  return (
    <Card title="The data" note="Each judgement cites the verse it rests on. A defeat means that the text reports land, towns, tribute, treasure, captives or the ruler lost to an enemy, or a subject nation breaking away.">
      <div className="overflow-x-auto">
        <table className="w-full min-w-[56rem] text-sm">
          <thead className="text-left text-slate-600">
            <tr className="border-b border-slate-200">
              {['Ruler', 'Kingdom', 'Modern dates', 'Ussher, from', 'Reign', 'Verdict', 'End', 'Defeat', 'Named outside the Bible', 'Note'].map((h) => (
                <th key={h} className="py-2 pr-4 align-bottom font-medium">{h}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {kings.map((king) => (
              <tr key={king.kingdom + king.order} className="border-b border-slate-100 align-top">
                <td className="py-2 pr-4 font-medium">{king.name}</td>
                <td className="py-2 pr-4">{king.kingdom}</td>
                <td className="py-2 pr-4 whitespace-nowrap">{formatYears(king.modern_start, king.modern_end)}</td>
                <td className="py-2 pr-4 whitespace-nowrap">{formatYear(king.ussher_start)}</td>
                <td className="py-2 pr-4">{length(king)} <Ref value={king.reign_ref} /></td>
                <td className="py-2 pr-4">{VERDICT_NAMES[king.verdict]} <Ref value={king.verdict_ref} /></td>
                <td className="py-2 pr-4">{label(king.end)} <Ref value={king.end_ref} /></td>
                <td className="py-2 pr-4">{king.defeat ? 'Yes' : 'No'} <Ref value={king.defeat_ref} /></td>
                <td className="py-2 pr-4">{king.attested_by}</td>
                <td className="py-2 text-slate-600">{king.note}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </Card>
  );
}

function Ref({ value }: { value: string | null }) {
  return value && <span className="block text-xs text-slate-500">{value}</span>;
}
