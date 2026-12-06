import { FitBasis } from './season.models';

export interface MoveRequest {
  context: {
    league_id: number;
    season: number;
    team_id: string;
    signature: string;
  };
  basis: FitBasis;
  days: 7 | 15 | 30;
  add_drop: {
    add: string;
    drop: string;
    added_starts: number;
    dropped_starts: number;
  };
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
    teams: { team_id: string; categories: MoveCategory[] }[];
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
