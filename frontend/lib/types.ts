// Shapes returned by the backend API. Years are negative for BC and positive for AD.

export type Chronology = 'ussher' | 'modern';

export interface TimelineEvent {
  id: number;
  name: string;
  description: string | null;
  year_start: number;
  year_end: number | null;
  year_start_min: number | null;
  year_start_max: number | null;
  era: string;
  event_type: string;
  biblical_source: string | null;
  chronology: Chronology | null;
}

export interface Source {
  key: string;
  title: string;
  author: string | null;
  year: number | null;
  kind: string;
  url: string | null;
  note: string | null;
}

export interface Passage {
  reference: string;
  total_verses: number;
  truncated: boolean;
  verses: { chapter: number; verse: number; text: string }[];
}

export interface Statement {
  tradition: string | null;
  statement: string;
  citation: string | null;
  source: Source | null;
}

export interface EventDetail extends TimelineEvent {
  dates: {
    chronology: Chronology;
    year_start: number;
    year_end: number | null;
    year_min: number | null;
    year_max: number | null;
    basis: string | null;
    annals_entry: number | null;
    annals_text: string | null;
    source: Source;
  }[];
  text: Passage[];
  interpretations: Statement[];
  evidence: Statement[];
  prophecies: {
    prophecy_id: number;
    reference: string;
    tradition: string | null;
    status: string;
    explanation: string;
  }[];
}

export interface Pattern {
  id: number;
  key: string;
  name: string;
  description: string;
  preconditions: string[];
  outcomes: string[];
  biblical_basis: string | null;
  test: 'kings' | 'judges' | null;
  examples: { event_id: number; name: string; year_start: number; year_end: number | null }[];
}

export interface Prophecy {
  id: number;
  reference: string;
  summary: string;
  prophet: string | null;
  year_declared: number | null;
  elements: { id: string; description: string }[];
  interpretations: {
    tradition: string;
    summary: string;
    source: Source;
    spans: { label: string; start_year: number; end_year: number; years: number; note?: string }[];
    links: {
      elements: string[];
      event_id: number;
      event_name: string;
      event_year: number;
      status: string;
      explanation: string;
    }[];
  }[];
  passage?: Passage | null;
}

export interface King {
  order: number;
  kingdom: 'Judah' | 'Israel';
  name: string;
  house: string;
  reign_years: number | null;
  reign_months: number | null;
  reign_days: number | null;
  reign_ref: string;
  verdict: 'good' | 'evil' | 'mixed' | 'none';
  verdict_ref: string | null;
  end: 'natural' | 'killed' | 'deposed' | 'suicide';
  end_ref: string;
  defeat: boolean;
  defeat_ref: string | null;
  ussher_start: number;
  modern_start: number;
  modern_end: number;
  attested_by: string | null;
  note: string | null;
}

export interface Comparison {
  evil: { count: number; total: number };
  good: { count: number; total: number };
  p_value: number;
}

export interface KingsSummary {
  violent_end: Comparison;
  defeat: Comparison;
  reign_length: { evil_mean: number; good_mean: number; p_value: number };
}

export interface Results {
  kings: {
    conclusions: { claim: string; supported: boolean; result: string; p_value: number }[];
    judah: KingsSummary;
    judah_without_manasseh: KingsSummary;
    judah_without_last_four: KingsSummary;
    both_kingdoms: KingsSummary;
    stability: Record<
      string,
      { kings: number; violent_ends: number; houses: number; mean_reign: number }
    >;
    caveats: string[];
  };
  judges: {
    total_years: number;
    other_periods: Record<string, number>;
    exodus_to_temple_if_consecutive: number;
    exodus_to_temple_stated: number;
    conclusion: string;
  };
  spans: {
    events: number;
    pairs: number;
    periods: {
      period: number;
      reference: string;
      pairs_exact: number;
      pairs_within_2_years: number;
      average_for_nearby_numbers: number;
      share_of_nearby_numbers_matching_as_often: number;
      examples: { from: string; from_year: number; to: string; to_year: number }[];
    }[];
    caveats: string[];
  };
  instability: {
    question: string;
    training: Sample;
    test: Sample;
    brier_of_base_rate: number;
    models: Record<
      'baseline' | 'pressures' | 'combined',
      { features: string[]; auc: number; auc_interval: [number, number]; brier: number }
    >;
    gain_from_pressures: { auc: number; interval: [number, number]; supported: boolean };
    calibration: { forecast: number; observed: number; rows: number }[];
    caveats: string[];
  };
}

interface Sample {
  from: number;
  to: number;
  rows: number;
  countries: number;
  onsets: number;
  rate: number;
}

export interface Series {
  indicator: string;
  label: string;
  unit: string;
  publisher: string;
  values: { year: number; value: number }[];
}

export interface ModelRun {
  source: string;
  summary: {
    peak_population: number;
    peak_year: number;
    state_collapse_year: number | null;
    final_population: number;
  };
  rows: { year: number; population: number; state_resources: number; capacity: number }[];
}

export interface AnnalsEntry {
  number: number;
  year: number;
  season: string | null;
  text: string;
}

export interface GraphLink {
  event_id: number;
  kind: 'pattern' | 'prophecy';
  target_id: number;
  traditions: string[];
}

export interface PathNode {
  kind: 'event' | 'pattern' | 'prophecy';
  id: number;
  name: string;
  year: number | null;
}

export interface ChatReply {
  answer: string;
  written_by: 'model' | 'search';
  passages: { number: number; kind: string; id: number | null; title: string; text: string }[];
}
