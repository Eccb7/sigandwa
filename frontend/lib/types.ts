// Shapes returned by the backend API. Years are negative for BC and positive for AD.

export interface ChronologyEvent {
  id: number;
  name: string;
  description: string | null;
  year_start: number;
  year_end: number | null;
  year_start_min: number | null;
  year_start_max: number | null;
  year_end_min: number | null;
  year_end_max: number | null;
  era: string;
  event_type: string;
  biblical_source: string | null;
  historical_source: string | null;
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  extra_data: Record<string, any> | null;
  // Derived from extra_data by the API client
  key_actors?: string[];
  source_references?: string[];
  is_pivotal?: boolean;
  uncertainty_range?: number;
}

export interface Pattern {
  id: number;
  name: string;
  description: string;
  pattern_type: string;
  typical_duration_years: number | null;
  biblical_basis: string | null;
  preconditions: string[] | null;
  indicators: string[] | null;
  outcomes: string[] | null;
}

export interface PatternInstance {
  event_id: number;
  name: string;
  description: string | null;
  year_start: number;
  year_end: number | null;
  era: string;
  strength: number | null;
}

export interface PatternEvolution {
  pattern_id: number;
  total_instances: number;
  chronological_instances: { event_id: number; event_name: string; year: number }[];
}

export interface ProphecyElement {
  id: string;
  description: string;
  keywords?: string[];
}

export interface Prophecy {
  id: number;
  reference: string;
  text: string;
  prophet: string | null;
  year_declared: number | null;
  prophecy_type: string | null;
  scope: string | null;
  elements: ProphecyElement[] | Record<string, unknown> | null;
  // Collected from the elements by the API client
  keywords: string[];
}

export interface ProphecyFulfillment {
  id: number;
  prophecy_id: number;
  event_id: number;
  fulfillment_type: string;
  confidence_score: number | null;
  explanation: string;
  elements_fulfilled: string[] | null;
  event_name: string;
  event_year: number | null;
  event_description: string | null;
}

export interface ProphecyNetworkLink {
  prophecy1: string;
  prophecy2: string;
  shared_event: string;
  event_year: number;
}

export interface WorldIndicator {
  name: string;
  value: number;
  description: string | null;
  data_source: string | null;
  timestamp: string | null;
}

export interface IndicatorAssessment {
  total_indicators: number;
  categories: Record<string, number>;
  by_category: Record<string, WorldIndicator[]>;
  latest_timestamp: string | null;
}

export interface PatternMatch {
  pattern_id: number;
  pattern_name: string;
  total_preconditions: number;
  matched_preconditions: string[];
  missing_preconditions: string[];
  unmeasured_preconditions: string[];
  coverage: number;
  match_score: number | null;
  evidence: { precondition: string; strength: number; indicators: Record<string, number> }[];
}

export interface RiskAssessment {
  overall_risk_score: number | null;
  risk_level: string;
  message: string;
  total_patterns_assessed: number;
  patterns_with_matches: number;
  patterns_not_measurable: string[];
  top_risks: PatternMatch[];
}

export interface GraphStats {
  total_events: number;
  total_patterns: number;
  total_prophecies: number;
  total_actors: number;
  total_relationships: number;
  avg_connections_per_event: number;
}

export interface GraphLinks {
  pattern_links: { event_id: number; pattern_id: number }[];
  prophecy_links: { event_id: number; prophecy_id: number }[];
}

export interface EventChain {
  chain: { id: number; name: string; year: number }[];
  chain_length: number;
}

export interface InfluentialEvent {
  event_id: number;
  event_name: string;
  year: number;
  event_type: string;
  pattern_count: number;
  prophecy_count: number;
  total_connections: number;
}

export interface ShortestPath {
  path_nodes: { id: number; name: string | null; year: number | null; type: string }[];
  relationship_types: string[];
  path_length: number;
}
