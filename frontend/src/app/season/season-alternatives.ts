import { DatePipe } from '@angular/common';
import { Component, computed, inject, input, output, signal } from '@angular/core';
import { rxResource } from '@angular/core/rxjs-interop';
import { FormsModule } from '@angular/forms';
import { MatButtonModule } from '@angular/material/button';
import { HelpTip } from '../core/help-tip';
import { SeasonApi } from './season-api';
import { SeasonCategoryFocus } from './season-category-focus';
import { MoveCategory, MoveRequest } from './season-moves.models';
import { isAvailable } from './season-today-evidence';
import {
  CandidateFit,
  FitBasis,
  FitCoordinate,
  FitHorizon,
  SeasonCategory,
  SeasonPlayerFits,
  SeasonRecommendation,
  SeasonView,
} from './season.models';

@Component({
  selector: 'app-season-alternatives',
  imports: [DatePipe, FormsModule, MatButtonModule, HelpTip, SeasonCategoryFocus],
  templateUrl: './season-alternatives.html',
  styleUrl: './season-alternatives.scss',
})
export class SeasonAlternatives {
  readonly view = input.required<SeasonView>();
  readonly basis = input<FitBasis>('recent');
  readonly days = input(7);
  readonly overview = input<SeasonPlayerFits | null>(null);
  readonly result = input<SeasonRecommendation | null>(null);
  readonly selectedIds = input<string[]>([]);
  readonly dropId = input('');
  readonly horizon = input<FitHorizon>('per_game');
  readonly focus = input<string[]>([]);
  readonly addedStarts = input<number | null>(null);
  readonly removedStarts = input<number | null>(null);
  readonly loading = input(false);
  readonly error = input('');
  readonly dropChanged = output<string>();
  readonly horizonChanged = output<FitHorizon>();
  readonly addedChanged = output<number | null>();
  readonly removedChanged = output<number | null>();
  readonly targetToggled = output<string>();
  readonly targetsRequested = output<void>();
  readonly inspectRequested = output<string>();
  readonly retryRequested = output<void>();
  readonly starts = [0, 1, 2, 3, 4, 5, 6, 7];
  private readonly api = inject(SeasonApi);
  readonly impactTarget = signal('');
  readonly canCompareImpact = computed(
    () =>
      this.horizon() === 'seven_day' &&
      this.addedStarts() !== null &&
      this.removedStarts() !== null &&
      !!this.dropId(),
  );
  readonly impact = rxResource({
    params: (): MoveRequest | undefined => {
      const view = this.view();
      const team_id = view.preferences.team_id;
      const days = this.days();
      const add = this.impactTarget();
      const added_starts = this.addedStarts();
      const dropped_starts = this.removedStarts();
      if (
        !this.canCompareImpact() ||
        !team_id ||
        !this.selectedIds().includes(add) ||
        added_starts === null ||
        dropped_starts === null ||
        (days !== 7 && days !== 15 && days !== 30)
      )
        return undefined;
      return {
        context: {
          league_id: view.league_id,
          season: view.season,
          team_id,
          signature: view.signature,
        },
        basis: this.basis(),
        days,
        add_drop: { add, drop: this.dropId(), added_starts, dropped_starts },
      };
    },
    stream: ({ params }) => this.api.compareMove(params),
  });

  readonly players = computed(
    () => new Map((this.view().capture?.players ?? []).map((p) => [p.id, p])),
  );
  readonly incomingOptions = computed(() => {
    const selected = new Set(this.selectedIds());
    return (this.view().capture?.players ?? [])
      .filter((player) => isAvailable(player) && !selected.has(player.id))
      .sort((first, second) => first.name.localeCompare(second.name));
  });
  readonly replacementOptions = computed(() => {
    const ranked = this.overview()?.overview.roster;
    return (
      ranked ??
      (
        this.view().capture?.teams.find((t) => t.id === this.view().preferences.team_id)?.roster ??
        []
      )
        .filter((id) => this.players().has(id))
        .map((player_id) => ({ player_id, score: null }))
    );
  });
  readonly faab = computed(
    () =>
      this.view().capture?.teams.find((t) => t.id === this.view().preferences.team_id)
        ?.faab_remaining,
  );
  readonly selected = computed(() =>
    this.selectedIds().map((id) => ({
      id,
      row: this.result()?.fit.players.find((p) => p.player_id === id) ?? null,
    })),
  );
  name(id: string) {
    return this.players().get(id)?.name ?? 'Player details unavailable';
  }
  number(value: number | null | undefined) {
    return value == null
      ? 'Unavailable'
      : value.toLocaleString(undefined, { maximumSignificantDigits: 3 });
  }
  signed(value: number | null | undefined) {
    return value == null ? 'Unavailable' : `${value > 0 ? '+' : ''}${this.number(value)}`;
  }
  branchValue(value: number | null, category: MoveCategory) {
    return category.delta_unit === 'percentage_points' && value !== null
      ? `${this.number(value * 100)}%`
      : this.number(value);
  }

  impactDelta(category: MoveCategory) {
    if (category.delta === null) return 'Unavailable';
    return this.signed(category.delta) + (category.delta_unit === 'percentage_points' ? ' pp' : '');
  }

  shootingLine(line: { makes: number | null; attempts: number | null }) {
    return line.makes === null || line.attempts === null
      ? 'Unavailable'
      : `${this.number(line.makes)} / ${this.number(line.attempts)} M/A`;
  }

  native(values: Record<string, number | null> | undefined, c: SeasonCategory) {
    if (c.numerator && c.denominator) {
      const m = values?.[c.numerator],
        a = values?.[c.denominator];
      return m == null || a == null ? 'Unavailable' : `${this.number(m)} / ${this.number(a)} M/A`;
    }
    return this.number(values?.[c.code]);
  }
  coordinate(row: CandidateFit | null, category: string) {
    return row?.coordinates.find((c) => c.category === category);
  }
  tradeoff(row: CandidateFit, gain: boolean) {
    let strongest: FitCoordinate | undefined;
    for (const coordinate of row.coordinates) {
      const value = coordinate.weighted ?? 0;
      if (gain ? value > (strongest?.weighted ?? 0) : value < (strongest?.weighted ?? 0))
        strongest = coordinate;
    }
    const category = this.view().capture?.categories.find(
      ({ code }) => code === strongest?.category,
    );
    return category ? `${category.code} ${this.delta(strongest, category)}` : null;
  }
  delta(row: FitCoordinate | undefined, c: SeasonCategory) {
    return c.numerator
      ? row?.delta_makes == null || row.delta_attempts == null
        ? 'Unavailable'
        : `${this.signed(row.delta_makes)} / ${this.signed(row.delta_attempts)} M/A`
      : this.signed(row?.delta);
  }
}
