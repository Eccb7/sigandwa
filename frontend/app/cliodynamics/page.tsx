'use client';

import { scaleLinear } from 'd3';
import { useState } from 'react';
import { COLORS, INK, LineChart, useWidth } from '@/components/charts';
import { Card, Caveats, inputStyle, Loaded, Outcome, PageHeader } from '@/components/ui';
import { useApi } from '@/lib/api';
import type { ModelRun, Results, Series } from '@/lib/types';
import { formatYear, label } from '@/lib/utils';

export default function CliodynamicsPage() {
  const results = useApi<Results>('/cliodynamics/results');
  return (
    <>
      <PageHeader title="Cliodynamics">
        History studied with measurements and models. A model has to prove itself on events it has not seen before anyone
        should trust what it says about the future. None here has earned that, so this page shows no forecasts.
      </PageHeader>
      <div className="space-y-6">
        <Loaded query={results}>
          {(data) => (
            <>
              <Backtest data={data.instability} />
              <Periods data={data.spans} />
              <Card title="How long was the time of the judges?" note={data.judges.conclusion}>
                <p className="text-sm text-slate-700">
                  Years in Judges, added up: {data.judges.total_years}. With the wilderness, Eli, Saul, David and
                  Solomon&rsquo;s first years: {data.judges.exodus_to_temple_if_consecutive}. Stated in 1 Kings 6:1:{' '}
                  {data.judges.exodus_to_temple_stated}.
                </p>
              </Card>
            </>
          )}
        </Loaded>
        <ModelLab />
        <Countries />
      </div>
    </>
  );
}

const MODEL_NAMES = {
  baseline: 'Plain model',
  pressures: 'Pressures alone',
  combined: 'Both together',
};

function Backtest({ data }: { data: Results['instability'] }) {
  const { gain_from_pressures: gain } = data;
  return (
    <Card title="Do population pressures help to foresee armed conflict?">
      <div className="mb-3 flex flex-wrap items-baseline gap-3">
        <Outcome supported={gain.supported} />
        <p className="text-slate-700">
          Adding them changed accuracy by {gain.auc.toFixed(3)} (likely range {gain.interval[0].toFixed(3)} to{' '}
          {gain.interval[1].toFixed(3)}).
        </p>
      </div>
      <p className="max-w-3xl text-sm text-slate-600">
        {data.question} Structural-demographic theory, the best-known theory in cliodynamics, says that pressures such as
        many young people, crowded towns and too many graduates build up before a crisis. Models learned from{' '}
        {data.training.from} to {data.training.to} in {data.training.countries} countries and were scored on forecasts made
        in {data.test.from} to {data.test.to}, when {data.test.onsets} of {data.test.rows} country-years were followed by
        conflict. The plain model knows only wealth, population, infant deaths and past conflict.
      </p>
      <Accuracy models={data.models} />
      <details className="mt-3 text-sm text-slate-600">
        <summary className="cursor-pointer">Did the chances given match what happened? (both together)</summary>
        <table className="mt-2">
          <thead>
            <tr className="text-left">
              <th className="pr-6 font-medium">Average chance given</th>
              <th className="pr-6 font-medium">Share that saw conflict</th>
              <th className="font-medium">Cases</th>
            </tr>
          </thead>
          <tbody className="tabular-nums">
            {data.calibration.map((group) => (
              <tr key={group.forecast}>
                <td>{(group.forecast * 100).toFixed(1)}%</td>
                <td>{(group.observed * 100).toFixed(1)}%</td>
                <td>{group.rows}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </details>
      <Caveats items={data.caveats} />
    </Card>
  );
}

function Accuracy({ models }: { models: Results['instability']['models'] }) {
  const { ref, width } = useWidth();
  const names = Object.keys(MODEL_NAMES) as (keyof typeof MODEL_NAMES)[];
  const x = scaleLinear([0.45, 1], [12, Math.max(13, width - 16)]);
  const row = 46;
  const height = names.length * row + 40;
  return (
    <figure className="mt-5">
      <figcaption className="text-sm text-slate-900">
        Accuracy on unseen years{' '}
        <span className="text-slate-500">(chance of ranking a country headed for conflict above one that is not; bars show 95% ranges)</span>
      </figcaption>
      <div ref={ref} className="mt-2">
        <svg width={width} height={height} role="img" aria-label="Accuracy of three models">
          {[0.6, 0.7, 0.8, 0.9, 1].map((tick) => (
            <g key={tick}>
              <line x1={x(tick)} x2={x(tick)} y1={16} y2={height - 20} stroke={INK.grid} />
              <text x={x(tick)} y={height - 6} textAnchor="middle" fontSize={11} fill={INK.soft}>{tick.toFixed(1)}</text>
            </g>
          ))}
          <line x1={x(0.5)} x2={x(0.5)} y1={16} y2={height - 20} stroke={INK.soft} strokeWidth={1.5} strokeDasharray="4 3" />
          <text x={x(0.5)} y={11} fontSize={11} textAnchor="middle" fill={INK.strong}>Guessing 0.5</text>
          {names.map((name, index) => {
            const { auc, auc_interval: interval } = models[name];
            const y = index * row + 48;
            return (
              <g key={name}>
                <text x={x(0.5) + 8} y={y - 14} fontSize={12} fill={INK.strong}>{MODEL_NAMES[name]}</text>
                <line x1={x(interval[0])} x2={x(interval[1])} y1={y} y2={y} stroke={COLORS.blue} strokeWidth={2} strokeOpacity={0.5} />
                <circle cx={x(auc)} cy={y} r={5} fill={COLORS.blue} stroke="white" strokeWidth={2} />
                <text x={x(interval[1]) + 8} y={y} dy="0.32em" fontSize={12} fill={INK.strong}>{auc.toFixed(2)}</text>
                <title>{`${MODEL_NAMES[name]}: ${auc} (${interval[0]} to ${interval[1]})`}</title>
              </g>
            );
          })}
        </svg>
      </div>
    </figure>
  );
}

function Periods({ data }: { data: Results['spans'] }) {
  return (
    <Card
      title="How easily do prophetic periods fit?"
      note={`Any long list of events holds many pairs that happen to lie a given number of years apart. This counts them among the ${data.events} events of the timeline (${data.pairs.toLocaleString('en')} pairs of years), and compares each period with ordinary numbers of about the same size.`}
    >
      <div className="overflow-x-auto">
        <table className="w-full min-w-[44rem] text-sm">
          <thead className="text-left text-slate-600">
            <tr className="border-b border-slate-200">
              {['Years', 'Exact pairs', 'Average for numbers nearby', 'Within 2 years', 'Examples of exact pairs'].map((h) => (
                <th key={h} className="py-2 pr-4 align-bottom font-medium">{h}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {data.periods.map((period) => (
              <tr key={period.period} className="border-b border-slate-100 align-top">
                <td className="py-2 pr-4">{period.period}<span className="block text-xs text-slate-500">{period.reference}</span></td>
                <td className="py-2 pr-4 tabular-nums">{period.pairs_exact}</td>
                <td className="py-2 pr-4 tabular-nums">{period.average_for_nearby_numbers}</td>
                <td className="py-2 pr-4 tabular-nums">{period.pairs_within_2_years}</td>
                <td className="py-2 text-xs text-slate-600">
                  {period.examples.slice(0, 3).map((pair, index) => (
                    <span key={index} className="block">{pair.from} ({formatYear(pair.from_year)}) to {pair.to} ({formatYear(pair.to_year)})</span>
                  ))}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <Caveats items={data.caveats} />
    </Card>
  );
}

const CONTROLS = [
  { key: 'growth_rate', name: 'Population growth per year', min: 0.005, max: 0.04, step: 0.005, start: 0.02 },
  { key: 'tax_rate', name: 'Share of surplus the state takes', min: 0.1, max: 3, step: 0.1, start: 1 },
  { key: 'state_cost', name: 'State spending per head', min: 0.05, max: 1, step: 0.05, start: 0.25 },
  { key: 'state_benefit', name: 'How much a strong state helps farming', min: 0, max: 6, step: 0.5, start: 3 },
];

function ModelLab() {
  const [values, setValues] = useState<Record<string, number>>(Object.fromEntries(CONTROLS.map((c) => [c.key, c.start])));
  const query = useApi<ModelRun>('/cliodynamics/model', values, true);
  return (
    <Card
      title="Why states collapse: Turchin's model"
      note="A strong state lets more people live off the land. As the land fills up, the surplus shrinks, the state runs out of money, order breaks down and the population falls. The curves are simulated from theory and are not fitted to any real country."
    >
      <div className="grid gap-6 lg:grid-cols-[16rem_1fr]">
        <div className="space-y-4">
          {CONTROLS.map((control) => (
            <label key={control.key} className="block text-sm text-slate-700">
              <span className="flex justify-between gap-2"><span>{control.name}</span><span className="tabular-nums">{values[control.key]}</span></span>
              <input
                type="range" className="w-full" min={control.min} max={control.max} step={control.step} value={values[control.key]}
                onChange={(event) => setValues({ ...values, [control.key]: Number(event.target.value) })}
              />
            </label>
          ))}
        </div>
        <Loaded query={query}>
          {({ rows, summary, source }) => {
            const collapse = summary.state_collapse_year;
            const reference = collapse === null ? null : { x: collapse, name: `State runs out, year ${collapse}` };
            return (
              <div className="space-y-4">
                <LineChart
                  title="Simulated population" unit="1 = what the land feeds without a state" xLabel="Year" reference={reference}
                  series={[
                    { name: 'Population', color: COLORS.blue, points: rows.map((r) => ({ x: r.year, y: r.population })) },
                    { name: 'Most the land can feed', color: COLORS.orange, points: rows.map((r) => ({ x: r.year, y: r.capacity })) },
                  ]}
                />
                <LineChart
                  title="Simulated wealth of the state" unit="same scale" xLabel="Year" reference={reference}
                  series={[{ name: 'Wealth of the state', color: COLORS.blue, points: rows.map((r) => ({ x: r.year, y: r.state_resources })) }]}
                />
                <p className="text-xs text-slate-500">Source: {source}</p>
              </div>
            );
          }}
        </Loaded>
      </div>
    </Card>
  );
}

function Countries() {
  const [country, setCountry] = useState('KEN');
  const countries = useApi<{ iso3: string; name: string }[]>('/cliodynamics/countries');
  const query = useApi<Series[]>(`/cliodynamics/countries/${country}`, {}, true);
  return (
    <Card title="Countries in numbers" note="Published figures, shown as they are. They replace the earlier scores from 0 to 10, which had been entered by hand.">
      <select className={inputStyle} aria-label="Country" value={country} onChange={(event) => setCountry(event.target.value)}>
        {(countries.data ?? [{ iso3: 'KEN', name: 'Kenya' }]).map((c) => <option key={c.iso3} value={c.iso3}>{c.name}</option>)}
      </select>
      <Loaded query={query}>
        {(series) => (
          <div className="mt-5 grid gap-x-8 gap-y-6 md:grid-cols-2">
            {series.map((item) => (
              <div key={item.indicator}>
                <LineChart
                  title={item.label} unit={item.unit} height={150}
                  series={[{ name: label(item.label), color: COLORS.blue, points: item.values.map((v) => ({ x: v.year, y: v.value })) }]}
                />
                <p className="text-xs text-slate-500">Source: {item.publisher}</p>
              </div>
            ))}
          </div>
        )}
      </Loaded>
    </Card>
  );
}
