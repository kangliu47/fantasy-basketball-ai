import { FitBasis } from './season.models';

export interface MoveContext {
  league_id: number;
  season: number;
  team_id: string;
  signature: string;
}

export type MoveLens = 'overall' | 'stocks' | 'protect' | 'injury';

export interface TradePlayer {
  player: string;
  starts_if_kept: number;
  starts_if_traded: number;
}

export interface MoveRequest {
  context: MoveContext;
  basis: FitBasis;
  days: 7 | 15 | 30;
  lens?: MoveLens;
  add_drop?: {
    add: string;
    drop: string;
    added_starts: number;
    dropped_starts: number;
  };
  trade?: { send: TradePlayer[]; receive: TradePlayer[] };
}

interface ShootingLine {
  makes: number | null;
  attempts: number | null;
}

export interface MoveCategory {
  category: string;
  delta_unit: 'count' | 'percentage_points';
  credited: number | null;
  keep: number | null;
  alternative: number | null;
  delta: number | null;
  gap_up: number | null;
  buffer_down: number | null;
  shooting: {
    credited: ShootingLine;
    keep_addition: ShootingLine;
    alternative_addition: ShootingLine;
  } | null;
}

export interface MoveResult {
  state: 'partial' | 'unavailable' | 'context_changed';
  data: {
    teams: { team_id: string; team_name: string; categories: MoveCategory[] }[];
    assessment?: PairAssessment | null;
    players: { player_id: string; name: string; actual_games: number | null }[];
  } | null;
  evidence: {
    observed_at: string;
    pool_captured_at: string | null;
    selected_source_at: string | null;
    actual_start: string | null;
    actual_end: string | null;
  } | null;
  limitations: { code: string; message: string }[];
}

export interface PairAssessment {
  verdict: 'review' | 'hold' | 'unavailable' | 'hypothetical';
  gains: MoveCategory[];
  costs: MoveCategory[];
}

export interface DecisionNews {
  player_id: string;
  player_name: string;
  kind: 'availability' | 'return' | 'role' | 'opening';
  reported: string;
  implication: string;
  attribution: string;
  at: string;
  source_url: string | null;
}

export interface RankedSwap {
  add_id: string;
  add_name: string;
  drop_id: string;
  drop_name: string;
  positions: string[];
  availability: 'free_agent' | 'waiver';
  waiver_clear_at: string | null;
  sample_games: number;
  drop_sample_games: number;
  assessment: PairAssessment;
  hold_at_starts: number | null;
  opening: DecisionNews | null;
}

export interface DropReview {
  state: 'protected' | 'hold' | 'fringe';
  reason: string;
  roster_percent: number | null;
}

export interface DecisionResult {
  state: 'ready' | 'partial' | 'stale' | 'unavailable';
  message: string;
  signature: string | null;
  shortlists: Partial<Record<MoveLens, RankedSwap[]>>;
  news: DecisionNews[];
  news_checked_at: string | null;
  added_starts: number;
  dropped_starts: number;
  pool_at: string | null;
  actual_start: string | null;
  actual_end: string | null;
  considered_pickups: number;
  observed_pickups: number;
  drop_reviews?: Record<string, DropReview>;
}
