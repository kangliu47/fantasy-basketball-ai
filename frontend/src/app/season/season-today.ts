import { Component, computed, input, output } from '@angular/core';
import { MatButtonModule } from '@angular/material/button';
import {
  categoryLabel,
  formatAmount,
  formatEffect,
  formatSigned,
  shortDate,
} from './decision-display';
import { DecisionResult } from './season-moves.models';
import { SeasonPlayer, SeasonView } from './season.models';
import { easternTime, nextWaiver, rosterException, statusLabel } from './season-today-evidence';

const DAY = 86_400_000;

@Component({
  selector: 'app-season-today',
  imports: [MatButtonModule],
  templateUrl: './season-today.html',
  styleUrl: './season-today.scss',
})
export class SeasonToday {
  readonly view = input.required<SeasonView>();
  readonly roster = input.required<SeasonPlayer[]>();
  readonly teamName = input.required<string>();
  readonly poolCurrent = input.required<boolean>();
  readonly rosterCurrent = input.required<boolean>();
  readonly checking = input.required<boolean>();
  readonly decisions = input<DecisionResult | null>(null);
  readonly now = input.required<number>();
  readonly espnUrl = input.required<string>();
  readonly showRoster = output<void>();
  readonly showDecisions = output<void>();
  readonly showStandings = output<void>();
  readonly showData = output<void>();

  readonly easternTime = easternTime;
  readonly shortDate = shortDate;
  readonly formatAmount = formatAmount;
  readonly formatSigned = formatSigned;
  readonly formatEffect = formatEffect;
  readonly categoryLabel = categoryLabel;
  readonly capture = computed(() => this.view().capture!);
  readonly exceptions = computed(() => this.roster().filter(rosterException));
  readonly statusLabel = statusLabel;
  readonly position = computed(() =>
    this.view().league_positions?.find((p) => p.team_id === this.view().preferences.team_id),
  );
  readonly scheduled = computed(() =>
    this.poolCurrent() ? nextWaiver(this.capture(), this.now()) : null,
  );
  readonly lead = computed(() =>
    this.poolCurrent() ? this.decisions()?.shortlists.overall?.[0] : undefined,
  );
  readonly lineup = computed(() =>
    this.rosterCurrent() ? this.decisions()?.news.find((entry) => entry.kind !== 'opening') : null,
  );
  readonly trendDays = computed(() => {
    const points = new Map(this.view().trend.map((row) => [row.date, row.points]));
    const dates = [...points.keys(), ...this.view().missed_dates].sort();
    if (!dates.length) return [];
    const newest = Date.parse(dates.at(-1)!);
    const dayCount = Math.min(4, (newest - Date.parse(dates[0])) / DAY + 1);
    return Array.from({ length: dayCount }, (_, index) => {
      const date = new Date(newest - (dayCount - index - 1) * DAY).toISOString().slice(0, 10);
      return { date, points: points.get(date) ?? null };
    });
  });
  readonly change = computed(() => {
    const [prior, latest] = this.view()
      .trend.filter((row) => row.points !== null)
      .slice(-2);
    if (latest?.points == null || prior?.points == null) return null;
    const categories = latest.category_changes
      ? Object.entries(latest.category_changes)
          .filter(([, delta]) => delta !== 0)
          .sort((a, b) => Math.abs(b[1]) - Math.abs(a[1]))
      : null;
    return {
      from: prior.date,
      to: latest.date,
      points: latest.points - prior.points,
      categories: categories?.slice(0, 3) ?? null,
      more: (categories?.length ?? 0) > 3,
    };
  });
  readonly gaps = computed(() => {
    const standings = this.view().standings;
    const row = (code: string, side: 'gap_up' | 'buffer_down') => {
      const standing = standings.find((item) => item.category === code);
      const value = standing?.[side];
      if (standing?.reconciled === false || value == null || !Number.isFinite(value)) return null;
      return value * (code.endsWith('%') ? 100 : 1);
    };
    const show = (code: string, value: number | null) =>
      value === null
        ? []
        : [
            code.endsWith('%')
              ? `${formatAmount(value)} pp ${code}`
              : `${formatAmount(value)} ${categoryLabel(code).toLowerCase()}`,
          ];
    const shooting = ['FG%', 'FT%']
      .map((code) => ({ code, value: row(code, 'buffer_down') }))
      .filter((item) => item.value !== null)
      .sort((a, b) => a.value! - b.value!)[0];
    return {
      chase: [...show('STL', row('STL', 'gap_up')), ...show('BLK', row('BLK', 'gap_up'))],
      defend: [
        ...show('AST', row('AST', 'buffer_down')),
        ...(shooting ? show(shooting.code, shooting.value) : []),
      ],
    };
  });
}
