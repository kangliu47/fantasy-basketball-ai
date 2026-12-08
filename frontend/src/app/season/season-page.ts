import { HttpErrorResponse } from '@angular/common/http';
import {
  Component,
  afterNextRender,
  computed,
  effect,
  inject,
  input,
  output,
  signal,
  untracked,
  viewChild,
  ElementRef,
  Injector,
  TemplateRef,
} from '@angular/core';
import { NgTemplateOutlet } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { MatButtonModule } from '@angular/material/button';
import { MatProgressSpinnerModule } from '@angular/material/progress-spinner';
import { firstValueFrom, map, Subject, Subscription, takeUntil, timer } from 'rxjs';
import { rxResource, toSignal } from '@angular/core/rxjs-interop';
import { HelpTip } from '../core/help-tip';
import { DataSyncStore } from '../core/data-sync-store';
import { SeasonLandscape } from './season-landscape';
import { SeasonCategoryFocus } from './season-category-focus';
import { SeasonScenario } from './season-scenario';
import { SeasonInjuries } from './season-injuries';
import { InjuryInspection } from './injury.models';
import { SeasonRecommendations } from './season-recommendations';
import { SeasonPlayerResearch } from './season-player-research';
import { SeasonNewsStore } from './season-news-store';
import { SeasonApi } from './season-api';
import { SeasonToday } from './season-today';
import { SeasonDecisionWorkspace } from './season-decision-workspace';
import { MoveContext, MoveLens } from './season-moves.models';
import {
  easternTime,
  isAvailable,
  leagueEspnUrl,
  matchingBrief,
  ownershipCurrent,
  reviewablePickups,
  rosterCheckCurrent,
  statusLabel,
  TodayBriefResult,
} from './season-today-evidence';
import {
  FitHorizon,
  FitStrategy,
  FitInspection,
  SeasonCapture,
  SeasonCategory,
  SeasonPlayer,
  SeasonTeam,
  SeasonView,
  SeasonResearch,
  PlayerResearch,
  SeasonStanding,
  SeasonWatch,
} from './season.models';

type PageTab =
  | 'today'
  | 'roster'
  | 'search'
  | 'player'
  | 'landscape'
  | 'outlook'
  | 'compare'
  | 'decisions'
  | 'watchlist'
  | 'settings';
export interface SeasonEntry {
  tab: 'today' | 'outlook' | 'watchlist';
  injuries?: boolean;
}

@Component({
  selector: 'app-season-page',
  imports: [
    FormsModule,
    NgTemplateOutlet,
    MatButtonModule,
    MatProgressSpinnerModule,
    HelpTip,
    SeasonPlayerResearch,
    SeasonRecommendations,
    SeasonLandscape,
    SeasonCategoryFocus,
    SeasonScenario,
    SeasonInjuries,
    SeasonToday,
    SeasonDecisionWorkspace,
  ],
  templateUrl: './season-page.html',
  styleUrl: './season-page.scss',
})
export class SeasonPage {
  readonly sync = inject(DataSyncStore);
  readonly leagueId = input.required<number>();
  readonly active = input(true);
  readonly entry = input<SeasonEntry | null>(null);
  readonly connectRequested = output<void>();
  readonly view = signal<SeasonView | null>(null);
  readonly loading = signal(false);
  readonly error = signal<string | null>(null);
  readonly writeError = signal<string | null>(null);
  readonly savingWatch = signal(false);
  readonly watchSaveMessage = signal('');
  readonly revisionConflict = signal(false);
  readonly tab = signal<PageTab>('today');
  readonly searchExpanded = signal(false);
  readonly playerSearch = signal('');
  readonly submittedSearch = signal('');
  readonly playerOrigin = signal<'today' | 'roster' | 'search'>('today');
  readonly compareFromPlayer = signal(false);
  readonly dailyPlayerId = signal('');
  readonly dailyPlayerSources = signal(false);
  readonly landscapeOrigin = signal<'today' | 'outlook'>('outlook');
  readonly brief = signal<TodayBriefResult | null>(null);
  readonly checkingBrief = signal(false);
  readonly clock = toSignal(timer(30000, 30000).pipe(map(() => Date.now())), {
    initialValue: Date.now(),
  });
  readonly easternTime = easternTime;
  readonly statusLabel = statusLabel;
  readonly injuryMode = signal(false);
  readonly injuryInspection = signal<InjuryInspection | null>(null);
  readonly categoryNoteOpen = signal(false);
  readonly researchMode = signal<'category' | 'overall'>('overall');
  readonly focusCategories = signal<string[]>([]);
  readonly selectedCandidates = signal<string[]>([]);
  readonly comparisonHorizon = signal<FitHorizon>('per_game');
  readonly fitStrategy = signal<FitStrategy>('balanced');
  readonly recommendationPanel = viewChild(SeasonRecommendations);
  readonly settingsTemplate = viewChild<TemplateRef<unknown>>('seasonContext');
  readonly journeyNav = viewChild<ElementRef<HTMLElement>>('journeyNav');
  readonly searchField = viewChild<ElementRef<HTMLInputElement>>('searchField');
  readonly searchToggle = viewChild<ElementRef<HTMLButtonElement>>('searchToggle');
  private readonly injector = inject(Injector);
  readonly overallInspection = signal<FitInspection | null>(null);
  private inspectionToken = 0;
  readonly overviewReady = computed(() => {
    const overview = this.recommendationPanel()?.currentOverview();
    return (
      !!overview &&
      overview.signature === this.view()?.signature &&
      overview.evidence.basis === this.basis() &&
      overview.evidence.days === this.windowDays() &&
      overview.overview.strategy === this.fitStrategy() &&
      (overview.overview.focus_categories ?? []).join(',') === this.focusCategories().join(',') &&
      [...overview.overview.available, ...overview.overview.roster].some(
        (p) => p.player_id === this.selectedPlayer(),
      )
    );
  });
  readonly fitReady = computed(() => {
    const result = this.recommendationPanel()?.currentResult();
    return (
      !!result &&
      result.evidence.basis === this.basis() &&
      result.evidence.days === this.windowDays() &&
      result.fit.strategy === this.fitStrategy() &&
      result.fit.horizon === this.comparisonHorizon() &&
      result.fit.focus_categories.join(',') === this.focusCategories().join(',') &&
      result.fit.drop_id === this.selectedDrop() &&
      result.fit.added_starts ===
        (this.comparisonHorizon() === 'per_game' ? 1 : this.addedStarts()) &&
      result.fit.removed_starts ===
        (this.comparisonHorizon() === 'per_game' ? 1 : this.removedStarts()) &&
      this.selectedCandidates().includes(this.selectedPlayer()) &&
      result.fit.players.some((p) => p.player_id === this.selectedPlayer())
    );
  });
  readonly selectedCategory = signal('');
  readonly selectedPlayer = signal('');
  readonly selectedDrop = signal('');
  readonly addedStarts = signal<number | null>(null);
  readonly removedStarts = signal<number | null>(null);
  readonly basis = signal<'recent' | 'projection'>('recent');
  readonly windowDays = signal(7);
  readonly research = signal<SeasonResearch | null>(null);
  readonly researchLoading = signal(false);
  readonly researchError = signal<string | null>(null);
  readonly researchRows = computed(
    () => new Map((this.research()?.players ?? []).map((row) => [row.player_id, row])),
  );
  readonly inspectedRow = computed(() => this.researchRows().get(this.selectedPlayer()) ?? null);
  readonly news = inject(SeasonNewsStore);
  readonly researchPanel = viewChild<ElementRef<HTMLElement>>('researchPanel');
  readonly reason = signal('');
  readonly search = signal('');
  readonly position = signal('all');
  private readonly api = inject(SeasonApi);
  private generation = 0;
  private displayedLeagueId: number | null = null;
  private poll?: Subscription;
  private readonly noteDrafts = new Map<string, string>();
  private researchGeneration = 0;
  private researchRequest?: Subscription;
  private readonly researchVisible = computed(() =>
    ['outlook', 'compare', 'landscape'].includes(this.tab()),
  );
  private readonly researchKey = computed(
    () =>
      `${this.view()?.signature}|${this.selectedCategory()}|${this.basis()}|${this.windowDays()}|${this.researchMode()}|${this.active()}|${this.leagueId()}|${this.researchVisible()}`,
  );
  private readonly scopeStop = new Subject<void>();

  readonly capture = computed(() => this.view()?.capture ?? null);
  readonly categories = computed(() => this.capture()?.categories ?? []);
  readonly selectedTeam = computed<SeasonTeam | null>(() => {
    const capture = this.capture();
    const teamId = this.view()?.preferences.team_id;
    return capture?.teams.find((team) => team.id === teamId) ?? null;
  });
  readonly selectedCategoryInfo = computed(
    () => this.categories().find((category) => category.code === this.selectedCategory()) ?? null,
  );
  readonly selectedStanding = computed(
    () => this.view()?.standings.find((row) => row.category === this.selectedCategory()) ?? null,
  );
  readonly ownRoster = computed(() => {
    const capture = this.capture();
    const ids = new Set(this.selectedTeam()?.roster ?? []);
    return capture?.players.filter((player) => ids.has(player.id)) ?? [];
  });
  readonly allAvailablePlayers = computed(() =>
    (this.capture()?.players ?? []).filter(isAvailable),
  );
  readonly checkFailed = computed(
    () =>
      !!(this.error() || this.capture()?.pool_error || this.view()?.operation.status === 'error'),
  );
  readonly poolCurrent = computed(() =>
    ownershipCurrent(this.view(), this.checkFailed(), this.clock()),
  );
  readonly rosterCurrent = computed(() =>
    rosterCheckCurrent(this.view(), !!this.error(), this.clock()),
  );
  private readonly briefScope = computed(() => {
    const view = this.view();
    const team = this.selectedTeam();
    if (!this.active() || this.tab() !== 'player' || !view?.capture || !team || !this.poolCurrent())
      return '';
    return `${view.league_id}/${view.season}/${team.id}/${view.capture.id}`;
  });
  readonly decisionLens = signal<MoveLens>('overall');
  readonly decisionContext = computed((): MoveContext | undefined => {
    const view = this.view();
    const team = this.selectedTeam();
    if (view?.capture && team && view.operation.status !== 'running') {
      return {
        league_id: view.league_id,
        season: view.season,
        team_id: team.id,
        signature: view.signature,
      };
    }
    return undefined;
  });
  private readonly decisionsVisible = computed(
    () => this.active() && ['today', 'decisions'].includes(this.tab()),
  );
  readonly decisions = rxResource({
    params: () => (this.decisionsVisible() ? this.decisionContext() : undefined),
    stream: ({ params }) => this.api.decisions(params),
  });
  readonly currentDecisions = computed(() => {
    const result = this.decisions.hasValue() ? this.decisions.value() : undefined;
    return result?.signature === this.view()?.signature ? (result ?? null) : null;
  });
  readonly espnUrl = computed(() => leagueEspnUrl(this.leagueId(), this.view()?.season ?? 2027));
  readonly dailyPlayer = computed(
    () => this.capture()?.players.find((player) => player.id === this.dailyPlayerId()) ?? null,
  );
  readonly dailyPlayerPickup = computed(() => {
    const view = this.view();
    if (!view?.capture || !this.poolCurrent()) return null;
    const brief = matchingBrief(view, this.brief());
    return (
      reviewablePickups(view.capture, brief, this.clock()).find(
        ({ player }) => player.id === this.dailyPlayerId(),
      )?.pickup ?? null
    );
  });
  readonly dailyPlayerWaiverTime = computed(() => {
    const player = this.dailyPlayer();
    return this.poolCurrent() &&
      player?.availability === 'waiver' &&
      isAvailable(player) &&
      Date.parse(player.waiver_clear_at ?? '') > this.clock()
      ? player.waiver_clear_at
      : null;
  });
  readonly dailySearchMatches = computed(() => {
    const query = this.submittedSearch().toLowerCase();
    if (!query) return [];
    return (this.capture()?.players ?? [])
      .filter((player) => player.name.toLowerCase().includes(query))
      .sort((first, second) => first.name.localeCompare(second.name));
  });
  readonly dailyHeading = computed(() => {
    switch (this.tab()) {
      case 'today':
        return 'Today';
      case 'roster':
        return 'My roster';
      case 'search':
        return 'Player search';
      case 'player':
        return this.dailyPlayer()?.name ?? 'Player evidence';
      case 'landscape':
        return 'League standings';
      case 'outlook':
        return this.injuryMode() ? 'Injury opportunities' : 'Waivers';
      case 'compare':
        return 'Compare moves';
      case 'decisions':
        return 'Waiver alternatives';
      case 'watchlist':
        return 'Watchlist';
      case 'settings':
        return 'Team & settings';
    }
  });
  readonly activeNav = computed(() => {
    switch (this.tab()) {
      case 'player':
        return this.playerOrigin();
      case 'landscape':
        return this.landscapeOrigin();
      case 'decisions':
        return 'outlook';
      default:
        return this.tab();
    }
  });
  readonly availablePlayers = computed(() => {
    const capture = this.capture();
    const term = this.search().trim().toLowerCase();
    const position = this.position();
    return this.allAvailablePlayers()
      .filter((player) => {
        const matchesTerm =
          !term || `${player.name} ${player.positions.join(' ')}`.toLowerCase().includes(term);
        const matchesPosition = position === 'all' || player.positions.includes(position);
        return matchesTerm && matchesPosition;
      })
      .sort((a, b) => {
        const ar = this.researchRows().get(a.id)?.rank,
          br = this.researchRows().get(b.id)?.rank;
        return (ar ?? Infinity) - (br ?? Infinity) || a.name.localeCompare(b.name);
      });
  });
  readonly selectedPlayerInfo = computed(
    () => this.capture()?.players.find((player) => player.id === this.selectedPlayer()) ?? null,
  );
  readonly selectedDropInfo = computed(
    () => this.ownRoster().find((player) => player.id === this.selectedDrop()) ?? null,
  );
  readonly chartTeams = computed(() => {
    const category = this.selectedCategory();
    const teams = this.capture()?.teams ?? [];
    return [...teams].sort((a, b) => {
      const av = this.teamValue(a, this.selectedCategoryInfo());
      const bv = this.teamValue(b, this.selectedCategoryInfo());
      if (av === null) return bv === null ? a.name.localeCompare(b.name) : 1;
      if (bv === null) return -1;
      const higher = this.selectedCategoryInfo()?.higher_is_better ?? true;
      return higher ? bv - av : av - bv;
    });
  });
  readonly chartRange = computed(() => {
    const values = this.chartTeams()
      .map((team) => this.teamValue(team, this.selectedCategoryInfo()))
      .filter((v): v is number => v !== null && Number.isFinite(v));
    return { min: Math.min(...values, 0), max: Math.max(...values, 1) };
  });
  readonly chartHeight = computed(() => Math.max(100, this.chartTeams().length * 27 + 30));
  readonly hasCapture = computed(() => !!this.capture());
  readonly ownershipStale = computed(() => {
    const date = this.view()?.capture?.pool_captured_at;
    const age = date ? Date.now() - Date.parse(date) : Infinity;
    return (
      !Number.isFinite(age) ||
      age < 0 ||
      age > 30 * 60 * 1000 ||
      this.recommendationPanel()?.currentTrends()?.availability_fresh === false
    );
  });
  readonly isConnected = computed(() =>
    ['connected', 'saved'].includes(this.view()?.connection ?? ''),
  );
  readonly recentTrend = computed(() => this.view()?.trend.slice(-14) ?? []);
  readonly trendPath = computed(() => {
    const rows = this.recentTrend();
    const values = rows.flatMap((row) => (row.points == null ? [] : [row.points]));
    if (!values.length) return '';
    const first = Date.parse(rows[0].date),
      last = Date.parse(rows.at(-1)!.date);
    const min = Math.min(...values),
      max = Math.max(...values);
    let previousDate: number | null = null;
    return rows
      .map((row) => {
        if (row.points == null) {
          previousDate = null;
          return '';
        }
        const date = Date.parse(row.date);
        const x = 20 + ((date - first) / (last - first || 1)) * 330;
        const y = 80 - ((row.points - min) / (max - min || 1)) * 55;
        const command = previousDate !== null && date - previousDate === 86400000 ? 'L' : 'M';
        previousDate = date;
        return `${command}${x},${y}`;
      })
      .join(' ');
  });

  constructor() {
    effect(() => {
      const entry = this.entry();
      if (entry)
        untracked(() => {
          if (entry.injuries) this.openInjuries();
          else if (entry.tab === 'outlook') this.openOverall();
          else this.openTab(entry.tab);
        });
    });
    effect((onCleanup) => {
      const scope = this.briefScope();
      this.brief.set(null);
      this.checkingBrief.set(!!scope);
      if (!scope) return;
      const request = this.api.morningBrief().subscribe({
        next: (result) => {
          if (scope !== this.briefScope()) return;
          this.brief.set(result);
          this.checkingBrief.set(false);
        },
        error: () => this.checkingBrief.set(false),
      });
      onCleanup(() => request.unsubscribe());
    });
    effect(() => {
      const revision = this.sync.revision();
      const active = this.active();
      if (revision > 0 && active) untracked(() => this.retry());
    });
    effect((onCleanup) => {
      this.researchKey();
      untracked(() => this.loadResearch());
      onCleanup(() => this.researchRequest?.unsubscribe());
    });
    effect(() => {
      const tab = this.tab(),
        watches = this.view()?.watches ?? [],
        league = this.leagueId(),
        active = this.active();
      if (tab === 'watchlist' && active)
        untracked(() => watches.forEach((w) => this.news.load(league, w.player_id)));
    });
    effect((onCleanup) => {
      const active = this.active();
      const leagueId = this.leagueId();
      const generation = ++this.generation;
      this.savingWatch.set(false);
      this.watchSaveMessage.set('');
      this.poll?.unsubscribe();
      this.poll = undefined;
      if (this.displayedLeagueId !== leagueId) {
        if (this.displayedLeagueId !== null) {
          untracked(() => this.rememberReason(this.displayedLeagueId!));
          this.tab.set('today');
          this.playerSearch.set('');
          this.submittedSearch.set('');
          this.dailyPlayerId.set('');
          this.compareFromPlayer.set(false);
          this.injuryMode.set(false);
          this.researchMode.set('overall');
        }
        this.displayedLeagueId = leagueId;
        this.view.set(null);
        this.error.set(null);
        this.writeError.set(null);
        this.revisionConflict.set(false);
        this.categoryNoteOpen.set(false);
        this.selectedCategory.set('');
        this.selectedPlayer.set('');
        this.overallInspection.set(null);
        this.selectedDrop.set('');
        this.selectedCandidates.set([]);
        this.focusCategories.set([]);
        this.reason.set('');
        this.research.set(null);
        this.addedStarts.set(null);
        this.removedStarts.set(null);
      }
      if (!active) return;
      this.loading.set(true);
      void this.load(generation, leagueId, true).finally(() => {
        if (generation === this.generation && this.active()) {
          this.schedulePoll(
            generation,
            leagueId,
            this.view()?.operation.status === 'running' ? 1000 : 60000,
          );
        }
      });
      onCleanup(() => {
        this.scopeStop.next();
        this.poll?.unsubscribe();
        this.poll = undefined;
      });
    });
  }

  loadResearch() {
    const generation = ++this.researchGeneration,
      league = this.leagueId(),
      signature = this.view()?.signature;
    const basis = this.researchMode() === 'overall' ? 'recent' : this.basis(),
      days = this.windowDays(),
      category = this.selectedCategory();
    this.researchRequest?.unsubscribe();
    this.research.set(null);
    this.researchError.set(null);
    if (!this.active() || !signature || !this.selectedCategory() || !this.researchVisible()) {
      this.researchLoading.set(false);
      return;
    }
    this.researchLoading.set(true);
    this.researchRequest = this.api.research(league, category, days, basis).subscribe({
      next: (result) => {
        if (
          generation !== this.researchGeneration ||
          signature !== this.view()?.signature ||
          league !== this.leagueId()
        )
          return;
        if (
          result.signature !== signature ||
          result.basis !== basis ||
          result.days !== days ||
          result.category !== category
        ) {
          this.researchError.set('Evidence changed. Reload current data before ranking players.');
          this.researchLoading.set(false);
          return;
        }
        this.research.set(result);
        this.researchLoading.set(false);
      },
      error: (err) => {
        if (generation === this.researchGeneration) {
          this.researchError.set(this.safeError(err));
          this.researchLoading.set(false);
        }
      },
    });
  }

  categoryBand(standing: SeasonStanding | undefined) {
    const n = this.capture()?.teams.length ?? 0;
    if (standing?.rank == null || standing.reconciled === false || n < 2) return 'unknown';
    const position = (standing.rank - 1) / (n - 1);
    return position <= 1 / 3 ? 'high' : position >= 2 / 3 ? 'low' : 'middle';
  }

  categoryBandLabel(standing: SeasonStanding | undefined) {
    if (this.categoryBand(standing) === 'unknown') return 'Unknown';
    return standing?.rank === 1
      ? 'Leading'
      : this.categoryBand(standing) === 'high'
        ? 'Higher standing'
        : this.categoryBand(standing) === 'low'
          ? 'Lower standing'
          : 'Middle standing';
  }

  researchValue(playerId: string) {
    const rates = this.researchRows().get(playerId)?.per_game,
      category = this.selectedCategoryInfo();
    if (!rates || !category) return '—';
    if (category.numerator && category.denominator) {
      const makes = rates[category.numerator],
        attempts = rates[category.denominator];
      if (makes == null || attempts == null || attempts <= 0 || makes < 0 || makes > attempts)
        return '—';
      return `${this.format(makes / attempts, category)} · ${this.format(makes)} / ${this.format(attempts)}`;
    }
    return this.format(rates[category.code], category);
  }

  availableCoverage() {
    return this.allAvailablePlayers().filter((p) => this.researchRows().get(p.id)?.rank != null)
      .length;
  }

  watchHeadline(playerId: string) {
    const saved = this.news.state(this.leagueId(), playerId)?.value?.saved;
    return (
      saved?.fantasy_update?.headline ??
      saved?.articles[0]?.headline ??
      'No saved news. Review the player to check ESPN.'
    );
  }

  watchPublished(playerId: string) {
    const saved = this.news.state(this.leagueId(), playerId)?.value?.saved;
    const at = saved?.fantasy_update?.published_at ?? saved?.articles[0]?.published_at;
    return at ? this.freshness(at) : 'Publication time unknown';
  }

  toggleCandidate(id: string) {
    if (!id) return;
    this.selectedCandidates.update((ids) =>
      ids.includes(id) ? ids.filter((p) => p !== id) : [...ids, id],
    );
  }

  compareCurrent() {
    if (!this.selectedCandidates().includes(this.selectedPlayer()))
      this.toggleCandidate(this.selectedPlayer());
    this.openTab('compare');
  }

  openTarget(id: string) {
    this.openTab('outlook');
    this.choosePlayer(id);
    this.overallInspection.set({ playerId: id, token: ++this.inspectionToken, compare: false });
  }

  openOverall() {
    this.injuryMode.set(false);
    this.openTab('outlook');
    this.overallInspection.set(null);
    this.recommendationPanel()?.back();
    this.researchMode.set('overall');
  }

  chooseOverallPlayer(id: string) {
    if (id !== this.selectedPlayer()) this.choosePlayer(id);
  }

  inspectOverallCategory(category: string) {
    this.selectedCategory.set(category);
  }

  inspectCategory(category: string) {
    this.openStandings('outlook');
    this.selectedCategory.set(category);
    this.researchMode.set('category');
  }

  revisitWatch(watch: SeasonWatch) {
    if (watch.injury_context) {
      this.basis.set(watch.basis ?? 'recent');
      this.windowDays.set(watch.window_days ?? 7);
      this.fitStrategy.set(watch.fit_strategy ?? 'balanced');
      this.focusCategories.set(
        (watch.focus_categories ?? []).filter((code) =>
          this.categories().some((c) => c.code === code),
        ),
      );
      this.injuryMode.set(true);
      this.injuryInspection.set({
        playerId: watch.player_id,
        reason: watch.reason,
        snapshotId: watch.injury_context.snapshot_id,
        token: ++this.inspectionToken,
      });
      this.openTab('outlook');
      return;
    }
    this.injuryMode.set(false);
    if (watch.category && this.categories().some((c) => c.code === watch.category))
      this.selectedCategory.set(watch.category);
    this.basis.set(watch.basis ?? 'projection');
    this.windowDays.set(
      [7, 15, 30].includes(watch.window_days ?? 7) ? (watch.window_days ?? 7) : 7,
    );
    const replacement = watch.drop_id;
    const canCompare =
      !!replacement &&
      this.ownRoster().some((p) => p.id === replacement) &&
      this.allAvailablePlayers().some((p) => p.id === watch.player_id);
    this.revisit(
      watch.player_id,
      watch.fit_strategy && !canCompare ? null : replacement,
      watch.reason,
      watch.added_starts,
      watch.removed_starts,
      watch.fit_strategy ? (canCompare ? 'compare' : 'outlook') : 'landscape',
    );
    this.researchMode.set(watch.fit_strategy ? 'overall' : 'category');
    this.categoryNoteOpen.set(!watch.fit_strategy);
    if (watch.fit_strategy) {
      this.fitStrategy.set(watch.fit_strategy);
      this.focusCategories.set(
        (watch.focus_categories ?? []).filter((code) =>
          this.categories().some((c) => c.code === code),
        ),
      );
      this.comparisonHorizon.set(watch.fit_horizon ?? (watch.drop_id ? 'seven_day' : 'per_game'));
      this.selectedCandidates.set(canCompare ? [watch.player_id] : []);
      this.overallInspection.set({
        playerId: watch.player_id,
        token: ++this.inspectionToken,
        compare: canCompare,
      });
    }
  }

  private schedulePoll(generation: number, leagueId: number, delay: number) {
    this.poll?.unsubscribe();
    this.poll = timer(delay).subscribe(() => {
      if (generation !== this.generation || !this.active()) return;
      void this.load(generation, leagueId, false).finally(() => {
        if (generation === this.generation && this.active()) {
          this.schedulePoll(
            generation,
            leagueId,
            this.view()?.operation.status === 'running' ? 1000 : 60000,
          );
        }
      });
    });
  }

  private async load(generation: number, leagueId: number, initial: boolean) {
    if (initial) this.loading.set(true);
    try {
      const result = await firstValueFrom(this.api.view(leagueId).pipe(takeUntil(this.scopeStop)), {
        defaultValue: undefined,
      });
      if (generation !== this.generation || !this.active() || !result) return;
      if (result.league_id !== leagueId || result.season !== 2027) return;
      if (this.isOlderView(result)) return;
      this.view.set(result);
      this.error.set(null);
      this.writeError.set(null);
      this.revisionConflict.set(false);
      this.ensureSelections(result.capture);
    } catch (err) {
      if (generation === this.generation && this.active()) this.error.set(this.safeError(err));
    } finally {
      if (generation === this.generation) this.loading.set(false);
    }
  }

  private ensureSelections(capture: SeasonCapture | null) {
    if (!capture) return;
    if (!capture.categories.some((category) => category.code === this.selectedCategory())) {
      this.selectedCategory.set(capture.categories[0]?.code ?? '');
    }
    const available = this.allAvailablePlayers();
    const availableIds = new Set(available.map((player) => player.id));
    this.selectedCandidates.update((ids) => ids.filter((id) => availableIds.has(id)));
    if (
      this.selectedDrop() &&
      !this.ownRoster().some((player) => player.id === this.selectedDrop())
    ) {
      this.selectedDrop.set('');
    }
    if (!this.selectedPlayer()) this.selectedPlayer.set(available[0]?.id ?? '');
  }

  retry() {
    const id = this.leagueId();
    void this.load(this.generation, id, true);
  }

  savePreferences(teamId: string, automaticDaily: boolean) {
    const current = this.view();
    if (!current) return;
    const generation = this.generation;
    const leagueId = this.leagueId();
    this.writeError.set(null);
    this.api
      .savePreferences(leagueId, {
        team_id: teamId,
        automatic_daily: automaticDaily,
        expected_revision: current.preferences.revision,
      })
      .subscribe({
        next: (view) => {
          if (generation === this.generation && leagueId === this.leagueId())
            this.acceptWrite(view, generation, leagueId);
        },
        error: (err: unknown) => {
          if (generation === this.generation && leagueId === this.leagueId())
            this.handleWriteError(err, 'Could not save team preferences.');
        },
      });
  }

  selectCategory(code: string) {
    this.selectedCategory.set(code);
  }

  openInjuries() {
    this.openTab('outlook');
    this.injuryMode.set(true);
  }

  openStandings(origin: 'today' | 'outlook') {
    this.landscapeOrigin.set(origin);
    this.openTab('landscape');
  }

  openDailyPlayer(id: string, origin: 'today' | 'roster' | 'search') {
    this.dailyPlayerId.set(id);
    this.dailyPlayerSources.set(false);
    this.playerOrigin.set(origin);
    this.openTab('player');
  }

  loadDailyPlayerSources(event: Event) {
    if ((event.target as HTMLDetailsElement).open) this.dailyPlayerSources.set(true);
  }

  playerAvailability(player: SeasonPlayer): string {
    if (player.availability === 'rostered') {
      return this.capture()?.teams.find((team) => team.id === player.team_id)?.name ?? 'Rostered';
    }
    if (player.availability === 'free_agent') return 'Free agent';
    if (player.availability === 'waiver') return 'On waivers';
    return 'Availability not captured';
  }

  openCompareFromPlayer(asDrop: boolean) {
    const player = this.dailyPlayer();
    if (!player) return;
    if (asDrop) this.chooseDrop(player.id);
    else if (this.poolCurrent() && isAvailable(player)) this.selectedCandidates.set([player.id]);
    else return;
    this.compareFromPlayer.set(true);
    this.comparisonHorizon.set('per_game');
    this.openTab('compare');
  }

  openCompare() {
    this.compareFromPlayer.set(false);
    this.openTab('compare');
  }

  togglePlayerSearch() {
    this.searchExpanded.update((open) => !open);
    afterNextRender(
      () => {
        const target = this.searchExpanded() ? this.searchField : this.searchToggle;
        target()?.nativeElement.focus();
      },
      { injector: this.injector },
    );
  }

  submitPlayerSearch() {
    this.submittedSearch.set(this.playerSearch().trim());
    this.searchExpanded.set(false);
    if (this.tab() === 'search') this.focusHeading();
    else this.openTab('search');
  }

  openRosterFit() {
    this.openOverall();
    afterNextRender(() => this.recommendationPanel()?.openRosterReview(), {
      injector: this.injector,
    });
  }

  returnFromDetail() {
    switch (this.tab()) {
      case 'player':
        this.openTab(this.playerOrigin());
        break;
      case 'compare':
        this.openTab('player');
        break;
      case 'landscape':
        if (this.landscapeOrigin() === 'today') this.openTab('today');
        else this.openOverall();
        break;
    }
  }

  private focusHeading() {
    afterNextRender(() => this.journeyNav()?.nativeElement.focus(), { injector: this.injector });
  }

  openTab(tab: PageTab) {
    if (tab !== this.tab()) {
      this.watchSaveMessage.set('');
      this.focusHeading();
    }
    this.recommendationPanel()?.back(false);
    this.overallInspection.set(null);
    this.categoryNoteOpen.set(false);
    this.tab.set(tab);
    if (tab !== 'compare') this.compareFromPlayer.set(false);
    if (tab === 'landscape') this.researchMode.set('category');
    if (tab === 'outlook' || tab === 'compare') this.researchMode.set('overall');
  }

  private draftKey(leagueId = this.leagueId()) {
    return `${leagueId}|${this.selectedPlayer()}|${this.researchMode() === 'overall' ? 'player-fit' : this.selectedDrop()}`;
  }

  private rememberReason(leagueId = this.leagueId()) {
    this.noteDrafts.set(this.draftKey(leagueId), this.reason());
  }

  choosePlayer(id: string) {
    this.watchSaveMessage.set('');
    this.rememberReason();
    this.selectedPlayer.set(id);
    this.reason.set(this.noteDrafts.get(this.draftKey()) ?? '');

    if (this.researchMode() === 'category')
      this.researchPanel()?.nativeElement.scrollIntoView?.({ behavior: 'smooth', block: 'start' });
  }

  chooseDrop(id: string) {
    this.rememberReason();
    this.selectedDrop.set(id);
    this.reason.set(this.noteDrafts.get(this.draftKey()) ?? '');
  }

  saveWatch(playerOnly = false) {
    const current = this.view();
    const player = this.selectedPlayerInfo();
    const drop = this.selectedDropInfo();
    const overall = this.researchMode() === 'overall';
    const added = overall && this.comparisonHorizon() === 'per_game' ? 1 : this.addedStarts();
    const removed = overall && this.comparisonHorizon() === 'per_game' ? 1 : this.removedStarts();
    if (overall && (playerOnly ? !this.overviewReady() : !this.fitReady())) return;
    if (
      !current ||
      !player ||
      (!playerOnly && (!drop || added === null || removed === null)) ||
      !current.signature ||
      this.savingWatch() ||
      this.revisionConflict()
    )
      return;
    const generation = this.generation;
    const leagueId = this.leagueId();
    this.writeError.set(null);
    this.savingWatch.set(true);
    this.watchSaveMessage.set('');
    this.api
      .saveWatch(leagueId, {
        player_id: player.id,
        drop_id: playerOnly ? null : drop!.id,
        reason: this.reason(),
        added_starts: playerOnly ? 0 : added!,
        removed_starts: playerOnly ? 0 : removed!,
        signature: current.signature,
        expected_revision: current.watch_revision,
        category: overall ? undefined : this.selectedCategory(),
        basis: overall || playerOnly ? this.basis() : 'projection',
        window_days: this.windowDays(),
        fit_strategy: overall ? this.fitStrategy() : undefined,
        fit_context: overall ? (playerOnly ? 'player' : 'move') : undefined,
        focus_categories: overall ? this.focusCategories() : [],
        fit_horizon: overall && !playerOnly ? this.comparisonHorizon() : undefined,
      })
      .subscribe({
        next: (view) => {
          if (generation === this.generation && leagueId === this.leagueId()) {
            this.acceptWrite(view, generation, leagueId);
            this.savingWatch.set(false);
            this.watchSaveMessage.set(`Saved ${player.name} to your watchlist.`);
          }
        },
        error: (err: unknown) => {
          if (generation === this.generation && leagueId === this.leagueId()) {
            this.handleWriteError(err, 'Could not save this watch note.');
            this.savingWatch.set(false);
          }
        },
      });
  }

  revisit(
    playerId: string,
    dropId: string | null,
    savedReason: string,
    added: number,
    removed: number,
    targetTab?: PageTab,
  ) {
    this.rememberReason();
    this.selectedPlayer.set(playerId);
    this.selectedDrop.set(dropId ?? '');
    this.reason.set(savedReason);
    this.addedStarts.set(dropId ? added : null);
    this.removedStarts.set(dropId ? removed : null);
    this.openTab(targetTab ?? (dropId ? 'compare' : 'outlook'));
  }

  playerValue(player: SeasonPlayer, category: SeasonCategory | null): string {
    if (!category) return '—';
    if (!player.per_game) return '—';
    if (category.numerator && category.denominator) {
      const makes = player.per_game[category.numerator];
      const attempts = player.per_game[category.denominator];
      return makes == null || attempts == null
        ? '—'
        : `${this.format(makes)} / ${this.format(attempts)}`;
    }
    const value = player.per_game[category.code];
    return value == null ? '—' : this.format(value);
  }

  teamValue(team: SeasonTeam, category: SeasonCategory | null): number | null {
    if (!category) return null;
    if (category.numerator && category.denominator) {
      return this.view()?.league_values?.[team.id]?.[category.code] ?? null;
    }
    return team.values[category.code] ?? null;
  }

  comparisonValue(values: Record<string, number | null>, category: SeasonCategory) {
    if (category.numerator && category.denominator) {
      return `${this.statFormat(values[category.numerator])} / ${this.statFormat(values[category.denominator])}`;
    }
    return this.format(values[category.code], category);
  }

  private statFormat(value: number | null | undefined) {
    if (value == null || !Number.isFinite(value)) return '—';
    return new Intl.NumberFormat('en-US', { maximumFractionDigits: 2 }).format(value);
  }

  format(value: number | null | undefined, category?: SeasonCategory | null) {
    if (value == null || !Number.isFinite(value)) return '—';
    const isPercent = category?.code.includes('%') ?? false;
    return (
      new Intl.NumberFormat('en-US', { maximumFractionDigits: 2 }).format(
        isPercent ? value * 100 : value,
      ) + (isPercent ? '%' : '')
    );
  }

  formatGap(value: number | null | undefined, category?: SeasonCategory | null) {
    if (value == null) return '—';
    return category?.code.includes('%') ? `${(value * 100).toFixed(2)} pp` : this.format(value);
  }

  lineupLock(value: string | null) {
    if (value === 'INDIVIDUAL_GAME') return 'Individual game';
    return value ? 'Reported rule · unverified' : 'Unknown · legality unverified';
  }

  freshness(value: string | null | undefined) {
    if (!value) return 'Not yet collected';
    const date = new Date(value);
    return Number.isNaN(date.getTime()) ? value : date.toLocaleString();
  }

  compareInjuryPlayer(playerId: string) {
    this.choosePlayer(playerId);
    this.selectedCandidates.set([playerId]);
    this.comparisonHorizon.set('per_game');
    this.openTab('compare');
  }

  acceptInjuryWatch(view: SeasonView) {
    this.acceptWrite(view, this.generation, this.leagueId());
  }

  private acceptWrite(view: SeasonView, generation: number, leagueId: number) {
    if (
      generation !== this.generation ||
      leagueId !== this.leagueId() ||
      view.league_id !== leagueId ||
      view.season !== 2027
    )
      return;
    if (this.isOlderView(view)) return;
    if (this.view()?.preferences.team_id !== view.preferences.team_id) {
      this.selectedDrop.set('');
      this.selectedCandidates.set([]);
      this.overallInspection.set(null);
      this.recommendationPanel()?.back();
    }
    this.view.set(view);
    this.writeError.set(null);
    this.revisionConflict.set(false);
    this.ensureSelections(view.capture);
  }

  private isOlderView(incoming: SeasonView) {
    const current = this.view();
    if (!current) return false;
    if (
      incoming.preferences.revision < current.preferences.revision ||
      incoming.watch_revision < current.watch_revision
    )
      return true;
    return (
      !!current.capture &&
      (!incoming.capture ||
        Date.parse(incoming.capture.captured_at) < Date.parse(current.capture.captured_at))
    );
  }

  private handleWriteError(error: unknown, fallback: string) {
    if (error instanceof HttpErrorResponse && error.status === 409) {
      this.revisionConflict.set(true);
      this.writeError.set(
        'This view is out of date. Reload current data before retrying; your reason is still here.',
      );
      return;
    }
    this.writeError.set(this.safeError(error, fallback));
  }

  private safeError(error: unknown, fallback = 'Could not load live-season data. Please retry.') {
    if (error instanceof HttpErrorResponse && typeof error.error?.message === 'string')
      return error.error.message;
    return fallback;
  }
}
