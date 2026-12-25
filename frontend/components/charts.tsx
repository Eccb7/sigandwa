'use client';

import { bisectCenter, extent, max, min, scaleLinear } from 'd3';
import { useEffect, useRef, useState, type ReactNode } from 'react';

// The chart palette, in its fixed order, checked for colour blindness.
export const COLORS = { blue: '#257de0', orange: '#f47230', aqua: '#00b894' };
export const INK = { strong: '#191919', soft: '#666666', grid: '#e5e7eb', muted: '#9ca3af' };

/** Width of the element it is attached to, so that charts fill their space. */
export function useWidth() {
  const ref = useRef<HTMLDivElement>(null);
  const [width, setWidth] = useState(0);
  useEffect(() => {
    if (!ref.current) return;
    const observer = new ResizeObserver(([entry]) => setWidth(entry.contentRect.width));
    observer.observe(ref.current);
    return () => observer.disconnect();
  }, []);
  return { ref, width };
}

export function Tooltip({ x, y, width, children }: { x: number; y: number; width: number; children: ReactNode }) {
  const left = x > width / 2;
  return (
    <div
      className="pointer-events-none absolute z-10 max-w-64 rounded border border-slate-300 bg-white px-2 py-1 text-xs text-slate-800 shadow"
      style={{ top: y, ...(left ? { right: width - x + 10 } : { left: x + 10 }) }}
    >
      {children}
    </div>
  );
}

export function Legend({ items }: { items: { name: string; color: string }[] }) {
  return (
    <ul className="mb-2 flex flex-wrap gap-x-4 gap-y-1 text-xs text-slate-600">
      {items.map((item) => (
        <li key={item.name} className="flex items-center gap-1.5">
          <span className="h-2.5 w-2.5 rounded-sm" style={{ background: item.color }} aria-hidden /> {item.name}
        </li>
      ))}
    </ul>
  );
}

const compact = new Intl.NumberFormat('en', { notation: 'compact', maximumFractionDigits: 1 });
export const plain = new Intl.NumberFormat('en', { maximumSignificantDigits: 4 });

interface LineChartProps {
  title: string;
  unit: string;
  xLabel?: string;
  series: { name: string; color: string; points: { x: number; y: number }[] }[];
  height?: number;
  reference?: { x: number; name: string } | null;
}

/** Lines over time with a crosshair and a table of the same numbers. */
export function LineChart({ title, unit, xLabel, series, height = 180, reference }: LineChartProps) {
  const { ref, width } = useWidth();
  const [hover, setHover] = useState<number | null>(null);
  const xs = [...new Set(series.flatMap((s) => s.points.map((p) => p.x)))].sort((a, b) => a - b);
  const ys = series.flatMap((s) => s.points.map((p) => p.y));
  const margin = { top: 8, right: 12, bottom: 22, left: 44 };
  const [first, last] = extent(xs) as [number, number];
  const x = scaleLinear([first, last], [margin.left, Math.max(margin.left + 1, width - margin.right)]);
  const y = scaleLinear([Math.min(0, min(ys) ?? 0), max(ys) || 1], [height - margin.bottom, margin.top]).nice(4);
  const year = String;

  return (
    <figure>
      <figcaption className="text-sm text-slate-900">
        {title} <span className="text-slate-500">({unit})</span>
      </figcaption>
      {series.length > 1 && <Legend items={series} />}
      <div
        ref={ref}
        className="relative"
        onPointerMove={(event) => {
          const position = x.invert(event.clientX - event.currentTarget.getBoundingClientRect().left);
          setHover(xs[bisectCenter(xs, position)]);
        }}
        onPointerLeave={() => setHover(null)}
      >
        <svg width={width} height={height} role="img" aria-label={`${title}, ${year(first)} to ${year(last)}`}>
          {y.ticks(4).map((tick) => (
            <g key={tick}>
              <line x1={margin.left} x2={width - margin.right} y1={y(tick)} y2={y(tick)} stroke={INK.grid} />
              <text x={margin.left - 6} y={y(tick)} dy="0.32em" textAnchor="end" fontSize={11} fill={INK.soft}>
                {compact.format(tick)}
              </text>
            </g>
          ))}
          {x.ticks(Math.max(2, Math.floor(width / 90))).filter(Number.isInteger).map((tick) => (
            <text key={tick} x={x(tick)} y={height - 6} textAnchor="middle" fontSize={11} fill={INK.soft}>
              {year(tick)}
            </text>
          ))}
          {reference && (
            <g>
              <line x1={x(reference.x)} x2={x(reference.x)} y1={margin.top} y2={height - margin.bottom} stroke={INK.soft} strokeWidth={1.5} strokeDasharray="4 3" />
              <text x={x(reference.x) + 5} y={margin.top + 9} fontSize={11} fill={INK.strong}>{reference.name}</text>
            </g>
          )}
          {series.map((line) => (
            <path key={line.name} d={linePath(line.points, x, y)} fill="none" stroke={line.color} strokeWidth={2} strokeLinejoin="round" />
          ))}
          {hover !== null && <line x1={x(hover)} x2={x(hover)} y1={margin.top} y2={height - margin.bottom} stroke={INK.muted} />}
          {hover !== null &&
            series.map((line) => {
              const point = line.points.find((p) => p.x === hover);
              return point && <circle key={line.name} cx={x(hover)} cy={y(point.y)} r={4} fill={line.color} stroke="white" strokeWidth={2} />;
            })}
        </svg>
        {hover !== null && (
          <Tooltip x={x(hover)} y={4} width={width}>
            <p className="font-medium">{xLabel ? `${xLabel} ${hover}` : hover}</p>
            {series.map((line) => {
              const point = line.points.find((p) => p.x === hover);
              return point && <p key={line.name}>{series.length > 1 && `${line.name}: `}{plain.format(point.y)}</p>;
            })}
          </Tooltip>
        )}
      </div>
      <details className="text-xs text-slate-600">
        <summary className="cursor-pointer">Table</summary>
        <div className="max-h-48 overflow-y-auto">
          <table className="mt-1">
            <thead>
              <tr>
                <th className="pr-4 text-left font-medium">{xLabel ?? 'Year'}</th>
                {series.map((line) => <th key={line.name} className="pr-4 text-right font-medium">{line.name}</th>)}
              </tr>
            </thead>
            <tbody>
              {xs.map((value) => (
                <tr key={value}>
                  <td className="pr-4">{value}</td>
                  {series.map((line) => {
                    const point = line.points.find((p) => p.x === value);
                    return <td key={line.name} className="pr-4 text-right tabular-nums">{point ? plain.format(point.y) : ''}</td>;
                  })}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </details>
    </figure>
  );
}

function linePath(points: { x: number; y: number }[], x: (n: number) => number, y: (n: number) => number) {
  return points.map((p, i) => `${i ? 'L' : 'M'}${x(p.x).toFixed(1)},${y(p.y).toFixed(1)}`).join('');
}
