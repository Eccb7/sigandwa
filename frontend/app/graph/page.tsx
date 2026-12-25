'use client';

import { extent, forceCollide, forceLink, forceManyBody, forceSimulation, forceX, forceY, scaleLinear, type SimulationNodeDatum } from 'd3';
import { useMemo, useState } from 'react';
import { COLORS, INK, Legend, Tooltip, useWidth } from '@/components/charts';
import { EventPanel } from '@/components/EventPanel';
import { Card, inputStyle, linkStyle, Loaded, Notice, PageHeader } from '@/components/ui';
import { useApi } from '@/lib/api';
import type { GraphLink, PathNode, Pattern, Prophecy, TimelineEvent } from '@/lib/types';
import { formatYear } from '@/lib/utils';

type Kind = 'event' | 'pattern' | 'prophecy';
interface Node extends SimulationNodeDatum {
  key: string;
  kind: Kind;
  id: number;
  name: string;
}
interface Edge {
  source: Node;
  target: Node;
  traditions: string[];
}

const KIND_COLORS = { event: COLORS.blue, pattern: COLORS.orange, prophecy: COLORS.aqua };
const HEIGHT = 560;

export default function GraphPage() {
  const events = useApi<TimelineEvent[]>('/chronology/events', { chronology: 'ussher', limit: 1000 });
  const patterns = useApi<Pattern[]>('/patterns/');
  const prophecies = useApi<Prophecy[]>('/prophecies/');
  const links = useApi<GraphLink[]>('/graph/links');
  const [tradition, setTradition] = useState('');
  const [eventId, setEventId] = useState<number | null>(null);
  const traditions = [...new Set((links.data ?? []).flatMap((link) => link.traditions))].sort();

  const names = useMemo(() => {
    if (!events.data || !patterns.data || !prophecies.data) return null;
    return new Map<string, string>([
      ...events.data.map((e) => [`event${e.id}`, e.name] as const),
      ...patterns.data.map((p) => [`pattern${p.id}`, p.name] as const),
      ...prophecies.data.map((p) => [`prophecy${p.id}`, p.reference] as const),
    ]);
  }, [events.data, patterns.data, prophecies.data]);
  const error = [events, patterns, prophecies].find((query) => query.error)?.error;

  return (
    <>
      <PageHeader title="Connections">
        Events joined to the prophecies and patterns they have been linked with. The links record what interpreters have
        said and what this project has chosen as examples. They are not causes.
      </PageHeader>
      <div className="space-y-6">
        <Card>
          <select className={`${inputStyle} mb-3`} aria-label="Tradition" value={tradition} onChange={(e) => setTradition(e.target.value)}>
            <option value="">All traditions and patterns</option>
            {traditions.map((name) => <option key={name}>{name}</option>)}
          </select>
          <Legend items={[{ name: 'Event', color: KIND_COLORS.event }, { name: 'Pattern', color: KIND_COLORS.pattern }, { name: 'Prophecy', color: KIND_COLORS.prophecy }]} />
          {error && <Notice>{error.message}</Notice>}
          <Loaded query={links}>
            {() => links.data && names && (
              <Network
                links={links.data.filter((link) => !tradition || link.traditions.includes(tradition))}
                names={names}
                onEvent={setEventId}
              />
            )}
          </Loaded>
        </Card>
        {events.data && <PathFinder events={events.data} onEvent={setEventId} />}
      </div>
      {eventId !== null && <EventPanel key={eventId} id={eventId} onClose={() => setEventId(null)} />}
    </>
  );
}

function layout(links: GraphLink[], names: Map<string, string>, width: number) {
  const nodes = new Map<string, Node>();
  const node = (kind: Kind, id: number) => {
    const key = `${kind}${id}`;
    if (!nodes.has(key)) nodes.set(key, { key, kind, id, name: names.get(key) ?? key });
    return nodes.get(key) as Node;
  };
  const edges: Edge[] = links.map((link) => ({
    source: node('event', link.event_id),
    target: node(link.kind, link.target_id),
    traditions: link.traditions,
  }));
  const all = [...nodes.values()];
  forceSimulation(all)
    .force('link', forceLink(edges).distance(60))
    .force('charge', forceManyBody().strength(-220))
    .force('x', forceX(width / 2).strength(0.06 * Math.min(1, HEIGHT / width)))
    .force('y', forceY(HEIGHT / 2).strength(0.09))
    .force('collide', forceCollide(22))
    .stop()
    .tick(300);
  // Fit the finished layout into the frame, with room for the labels.
  const side = Math.min(90, width / 5);
  const x = scaleLinear(extent(all, (n) => n.x) as [number, number], [side, width - side]);
  const y = scaleLinear(extent(all, (n) => n.y) as [number, number], [30, HEIGHT - 20]);
  for (const n of all) {
    n.x = x(n.x ?? 0);
    n.y = y(n.y ?? 0);
  }
  return { nodes: all, edges };
}

function Network({ links, names, onEvent }: { links: GraphLink[]; names: Map<string, string>; onEvent: (id: number) => void }) {
  const { ref, width } = useWidth();
  const [hover, setHover] = useState<Node | null>(null);
  const { nodes, edges } = useMemo(() => layout(links, names, width || 800), [links, names, width]);
  const near = new Set(hover ? edges.filter((e) => e.source === hover || e.target === hover).flatMap((e) => [e.source, e.target]) : []);
  const faded = (...ends: Node[]) => hover !== null && !ends.includes(hover) && !(ends.length === 1 && near.has(ends[0]));
  return (
    <div ref={ref} className="relative">
      <svg width={width} height={HEIGHT} role="img" aria-label="Network of events, patterns and prophecies">
        {edges.map((edge, index) => (
          <line key={index} x1={edge.source.x} y1={edge.source.y} x2={edge.target.x} y2={edge.target.y} stroke={INK.muted} strokeOpacity={faded(edge.source, edge.target) ? 0.15 : 0.7} />
        ))}
        {nodes.map((node) => (
          <g
            key={node.key} opacity={faded(node) ? 0.25 : 1} className={node.kind === 'event' ? 'cursor-pointer' : ''}
            onPointerEnter={() => setHover(node)} onPointerLeave={() => setHover(null)}
            onClick={() => node.kind === 'event' && onEvent(node.id)}
          >
            <circle cx={node.x} cy={node.y} r={14} fill="transparent" />
            <circle cx={node.x} cy={node.y} r={node.kind === 'event' ? 5 : 8} fill={KIND_COLORS[node.kind]} stroke="white" strokeWidth={2} />
            {(node.kind !== 'event' || near.has(node)) && (
              <text x={node.x} y={(node.y ?? 0) - 12} textAnchor="middle" fontSize={11} fill={INK.strong} stroke="white" strokeWidth={3} paintOrder="stroke">{node.name}</text>
            )}
          </g>
        ))}
      </svg>
      {hover && (
        <Tooltip x={hover.x ?? 0} y={(hover.y ?? 0) + 10} width={width}>
          <p className="font-medium">{hover.name}</p>
          {edges.filter((e) => e.source === hover || e.target === hover).map((edge, index) => (
            <p key={index}>{(edge.source === hover ? edge.target : edge.source).name}{edge.traditions.length > 0 && ` (${edge.traditions.join(', ')})`}</p>
          ))}
        </Tooltip>
      )}
      <details className="text-sm text-slate-600">
        <summary className="cursor-pointer">The same links as a list</summary>
        <ul className="mt-2 max-h-72 space-y-1 overflow-y-auto">
          {edges.map((edge, index) => (
            <li key={index}>
              <button className={linkStyle} onClick={() => onEvent(edge.source.id)}>{edge.source.name}</button>: {edge.target.name}
              {edge.traditions.length > 0 && ` (${edge.traditions.join(', ')})`}
            </li>
          ))}
        </ul>
      </details>
    </div>
  );
}

function PathFinder({ events, onEvent }: { events: TimelineEvent[]; onEvent: (id: number) => void }) {
  const [ends, setEnds] = useState({ from: '', to: '' });
  const ready = ends.from !== '' && ends.to !== '';
  const path = useApi<PathNode[]>(ready ? '/graph/path' : null, { event1_id: ends.from, event2_id: ends.to });
  return (
    <Card title="How are two events connected?" note="The shortest route through patterns and prophecies they share.">
      <div className="flex flex-wrap gap-3">
        {(['from', 'to'] as const).map((end) => (
          <select key={end} className={`${inputStyle} max-w-full`} aria-label={end === 'from' ? 'First event' : 'Second event'} value={ends[end]} onChange={(e) => setEnds({ ...ends, [end]: e.target.value })}>
            <option value="">{end === 'from' ? 'First event' : 'Second event'}</option>
            {events.map((event) => <option key={event.id} value={event.id}>{event.name}</option>)}
          </select>
        ))}
      </div>
      {ready && (
        <div className="mt-4">
          <Loaded query={path}>
            {(nodes) => (
              <ol className="list-decimal space-y-1 pl-5">
                {nodes.map((node) => (
                  <li key={`${node.kind}${node.id}`}>
                    {node.kind === 'event' ? <button className={linkStyle} onClick={() => onEvent(node.id)}>{node.name}</button> : `${node.name} (${node.kind})`}
                    {node.kind === 'event' && node.year !== null && `, ${formatYear(node.year)}`}
                  </li>
                ))}
              </ol>
            )}
          </Loaded>
        </div>
      )}
    </Card>
  );
}
