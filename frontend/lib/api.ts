import axios from 'axios';
import type {
  ChronologyEvent,
  EventChain,
  GraphLinks,
  GraphStats,
  IndicatorAssessment,
  InfluentialEvent,
  Pattern,
  PatternEvolution,
  PatternInstance,
  Prophecy,
  ProphecyFulfillment,
  ProphecyNetworkLink,
  RiskAssessment,
  ShortestPath,
} from './types';
import { yearsBetween } from './utils';

export const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL ?? 'http://localhost:8000/api/v1';

const client = axios.create({ baseURL: API_BASE_URL });

const EVENTS_PER_PAGE = 1000; // the most the API returns at once

function toEvent(event: ChronologyEvent): ChronologyEvent {
  return {
    ...event,
    key_actors: event.extra_data?.key_actors,
    source_references: event.extra_data?.source_references,
    is_pivotal: Boolean(event.extra_data?.foundational),
  };
}

function toProphecy(prophecy: Omit<Prophecy, 'keywords'>): Prophecy {
  const elements = Array.isArray(prophecy.elements) ? prophecy.elements : [];
  return { ...prophecy, keywords: [...new Set(elements.flatMap((e) => e.keywords ?? []))] };
}

export const chronologyAPI = {
  /** Every event in the timeline, oldest first. */
  getEvents: async () => {
    const events: ChronologyEvent[] = [];
    for (;;) {
      const { data } = await client.get<ChronologyEvent[]>('/chronology/events', {
        params: { limit: EVENTS_PER_PAGE, offset: events.length },
      });
      events.push(...data.map(toEvent));
      if (data.length < EVENTS_PER_PAGE) return { data: events };
    }
  },
};

export const patternAPI = {
  getPatterns: () => client.get<Pattern[]>('/patterns/'),
  getInstances: async (id: number) => {
    const { data } = await client.get<{ instances: PatternInstance[] }>(`/patterns/${id}/instances`);
    return { data: data.instances };
  },
};

async function getProphecies() {
  const { data } = await client.get<Omit<Prophecy, 'keywords'>[]>('/prophecies/');
  return { data: data.map(toProphecy) };
}

async function getFulfillments(id: number) {
  const { data } = await client.get<
    {
      fulfillment: Omit<ProphecyFulfillment, 'event_name' | 'event_year' | 'event_description'>;
      event_name: string;
      event_year: number | null;
      event_description: string | null;
    }[]
  >(`/prophecies/${id}/fulfillments`);
  return { data: data.map(({ fulfillment, ...event }) => ({ ...fulfillment, ...event })) };
}

export const prophecyAPI = {
  getProphecies,
  getFulfillments,
  /** Totals across all prophecies and the events linked to them. */
  getTimeline: async () => {
    const { data: prophecies } = await getProphecies();
    const fulfillments = (
      await Promise.all(prophecies.map((p) => getFulfillments(p.id)))
    ).flatMap((response) => response.data);
    const years = [
      ...prophecies.map((p) => p.year_declared),
      ...fulfillments.map((f) => f.event_year),
    ].filter((year): year is number => year !== null);
    return {
      data: {
        total_prophecies: prophecies.length,
        total_fulfillments: fulfillments.length,
        time_span_years: years.length ? yearsBetween(Math.min(...years), Math.max(...years)) : 0,
      },
    };
  },
};

export const simulationAPI = {
  getIndicators: () => client.get<IndicatorAssessment>('/simulation/indicators'),
  getRiskAssessment: () => client.get<RiskAssessment>('/simulation/risk-assessment'),
};

export const graphAPI = {
  getStats: () => client.get<GraphStats>('/graph/stats'),
  getLinks: () => client.get<GraphLinks>('/graph/links'),
  sync: () => client.post('/graph/sync'),
  getEventChains: (minLength: number) =>
    client.get<EventChain[]>('/graph/event-chains', { params: { min_length: minLength } }),
  getInfluentialEvents: (limit: number) =>
    client.get<InfluentialEvent[]>('/graph/influential-events', { params: { limit } }),
  getPatternEvolution: (id: number) => client.get<PatternEvolution>(`/graph/pattern-evolution/${id}`),
  getProphecyNetworks: async () => {
    const { data } = await client.get<{ connections: ProphecyNetworkLink[] }>('/graph/prophecy-networks');
    return { data: data.connections };
  },
  getShortestPath: (event1Id: number, event2Id: number) =>
    client.get<ShortestPath>('/graph/shortest-path', {
      params: { event1_id: event1Id, event2_id: event2Id },
    }),
};
