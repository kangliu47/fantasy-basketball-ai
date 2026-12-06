import { SeasonCapture, SeasonPlayer, SeasonView } from './season.models';

export interface TodayPickup {
  player_id: string;
  signal: 'became_available' | 'cleared_waivers' | 'new_reason_to_look';
  availability: 'free_agent' | 'waiver';
  waiver_clear_at: string | null;
  current_at: string;
  next_step: 'review' | 'check_at_clearance' | 'watch';
  games_in_fit_sample: number | null;
  helpful: { category: string } | null;
  harmful: { category: string } | null;
  news: { headline: string; published_at: string; attribution: string } | null;
  role: {
    before_minutes: number | null;
    after_minutes: number | null;
    before_games: number;
    after_games: number;
    report_at: string | null;
  } | null;
}

export interface TodayBriefResult {
  availability_current: boolean;
  brief: {
    observation_id: string;
    league_id: number;
    season: number;
    team_id: string;
    availability_at: string | null;
    availability_status: 'checked' | 'partial' | 'baseline' | 'unavailable';
    game_status: 'checked' | 'partial' | 'unavailable';
    fit_start: string | null;
    fit_end: string | null;
    pickups: TodayPickup[];
  } | null;
}

const EASTERN = 'America/New_York';
const day = new Intl.DateTimeFormat('en-CA', { timeZone: EASTERN });
const timestamp = new Intl.DateTimeFormat('en-US', {
  timeZone: EASTERN,
  weekday: 'short',
  month: 'short',
  day: 'numeric',
  hour: 'numeric',
  minute: '2-digit',
  timeZoneName: 'short',
});
const dateHeading = new Intl.DateTimeFormat('en-US', { dateStyle: 'full', timeZone: EASTERN });
const exceptionStatuses = new Set([
  'DAY_TO_DAY',
  'DAY-TO-DAY',
  'QUESTIONABLE',
  'DOUBTFUL',
  'OUT',
  'IR',
  'INJURY_RESERVE',
  'SUSPENDED',
]);
const normalStatuses = new Set(['ACTIVE', 'NORMAL', 'HEALTHY']);

export function easternTime(value: string): string {
  const time = Date.parse(value);
  return Number.isFinite(time) ? timestamp.format(time) : 'Time unavailable';
}

export function easternDate(now: number): string {
  return dateHeading.format(now);
}

export function rosterException(player: SeasonPlayer): boolean {
  return exceptionStatuses.has(player.status?.toUpperCase() ?? '');
}

export function rosterStatusKnown(player: SeasonPlayer): boolean {
  return rosterException(player) || normalStatuses.has(player.status?.toUpperCase() ?? '');
}

export function statusLabel(player: SeasonPlayer): string {
  if (!rosterStatusKnown(player)) return player.status || 'Status not captured';
  const status = player.status!.toUpperCase();
  if (status === 'IR' || status === 'INJURY_RESERVE') return 'Injury reserve designation';
  if (status === 'DAY_TO_DAY' || status === 'DAY-TO-DAY') return 'Day-to-day';
  return status[0] + status.slice(1).toLowerCase();
}

export function isAvailable(player: SeasonPlayer): boolean {
  return (
    player.team_id === null &&
    (player.availability === 'free_agent' || player.availability === 'waiver')
  );
}

function recentCheck(at: string | null | undefined, now: number): boolean {
  const time = Date.parse(at ?? '');
  const age = now - time;
  return age >= 0 && age <= 30 * 60 * 1000 && day.format(time) === day.format(now);
}

export function ownershipCurrent(view: SeasonView | null, failed: boolean, now: number): boolean {
  return (
    rosterCheckCurrent(view, failed, now) &&
    !view?.capture?.pool_error &&
    recentCheck(view?.capture?.pool_captured_at, now)
  );
}

export function rosterCheckCurrent(view: SeasonView | null, failed: boolean, now: number): boolean {
  return (
    !failed &&
    view?.connection === 'connected' &&
    !['running', 'error'].includes(view.operation.status) &&
    recentCheck(view.capture?.captured_at, now)
  );
}

export function matchingBrief(
  view: SeasonView,
  result: TodayBriefResult | null,
): TodayBriefResult['brief'] {
  const brief = result?.brief;
  if (
    !result?.availability_current ||
    !brief ||
    brief.observation_id !== view.capture?.id ||
    brief.league_id !== view.league_id ||
    brief.season !== view.season ||
    brief.team_id !== view.preferences.team_id ||
    !brief.availability_at ||
    brief.availability_at !== view.capture.pool_captured_at ||
    !['checked', 'partial'].includes(brief.availability_status)
  )
    return null;
  return brief;
}

export function nextWaiver(capture: SeasonCapture, now: number): SeasonPlayer | null {
  let next: SeasonPlayer | null = null;
  let nextAt = Infinity;
  for (const player of capture.players) {
    if (!isAvailable(player) || player.availability !== 'waiver' || !player.waiver_clear_at)
      continue;
    const at = Date.parse(player.waiver_clear_at);
    if (at > now && at < nextAt) {
      next = player;
      nextAt = at;
    }
  }
  return next;
}

export function reviewablePickups(
  capture: SeasonCapture,
  brief: TodayBriefResult['brief'],
  now: number,
) {
  if (!brief || brief.game_status === 'unavailable' || capture.recent_error) return [];
  const byId = new Map(capture.players.map((player) => [player.id, player]));
  return brief.pickups.flatMap((pickup) => {
    const player = byId.get(pickup.player_id);
    if (
      !player ||
      !isAvailable(player) ||
      rosterException(player) ||
      pickup.current_at !== capture.pool_captured_at ||
      pickup.availability !== player.availability
    )
      return [];
    if (player.availability === 'free_agent' && pickup.next_step === 'review')
      return [{ player, pickup }];
    if (
      player.availability === 'waiver' &&
      pickup.next_step === 'check_at_clearance' &&
      pickup.waiver_clear_at === player.waiver_clear_at &&
      Date.parse(player.waiver_clear_at ?? '') > now
    ) {
      return [{ player, pickup }];
    }
    return [];
  });
}

export function leagueEspnUrl(leagueId: number, season: number): string {
  return `https://fantasy.espn.com/basketball/league?leagueId=${leagueId}&seasonId=${season}`;
}
