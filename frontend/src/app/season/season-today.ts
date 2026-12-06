import { Component, computed, input, output } from '@angular/core';
import { MatButtonModule } from '@angular/material/button';
import { SeasonPlayer, SeasonView } from './season.models';
import {
  easternDate,
  easternTime,
  isAvailable,
  matchingBrief,
  nextWaiver,
  reviewablePickups,
  rosterException,
  rosterStatusKnown,
  statusLabel,
  TodayBriefResult,
} from './season-today-evidence';

const dailyCategories = [
  { code: 'STL', label: 'Steals', lead: false },
  { code: 'BLK', label: 'Blocks', lead: false },
  { code: 'AST', label: 'Assists', lead: true },
  { code: 'FG%', label: 'Field goal %', lead: true },
];
const number = new Intl.NumberFormat('en-US', { maximumFractionDigits: 2 });

@Component({
  selector: 'app-season-today',
  imports: [MatButtonModule],
  templateUrl: './season-today.html',
  styleUrl: './season-today.scss',
})
export class SeasonToday {
  readonly view = input.required<SeasonView>();
  readonly roster = input.required<SeasonPlayer[]>();
  readonly memberCount = input.required<number>();
  readonly teamName = input.required<string>();
  readonly poolCurrent = input.required<boolean>();
  readonly rosterCurrent = input.required<boolean>();
  readonly failed = input.required<boolean>();
  readonly checking = input.required<boolean>();
  readonly brief = input<TodayBriefResult | null>(null);
  readonly now = input.required<number>();
  readonly espnUrl = input.required<string>();
  readonly reviewPlayer = output<string>();
  readonly showRoster = output<void>();
  readonly showWaivers = output<void>();
  readonly showStandings = output<void>();
  readonly showData = output<void>();
  readonly easternTime = easternTime;
  readonly statusLabel = statusLabel;
  readonly dateLabel = computed(() => easternDate(this.now()));
  readonly capture = computed(() => this.view().capture!);
  readonly exceptions = computed(() => this.roster().filter(rosterException));
  readonly statusComplete = computed(
    () =>
      this.memberCount() > 0 &&
      this.memberCount() === this.roster().length &&
      this.roster().every(rosterStatusKnown),
  );
  readonly matchingBrief = computed(() =>
    this.poolCurrent() ? matchingBrief(this.view(), this.brief()) : null,
  );
  readonly pickup = computed(
    () => reviewablePickups(this.capture(), this.matchingBrief(), this.now())[0] ?? null,
  );
  readonly scheduled = computed(() =>
    this.poolCurrent() ? nextWaiver(this.capture(), this.now()) : null,
  );
  readonly quiet = computed(() => {
    const brief = this.matchingBrief();
    return (
      brief?.availability_status === 'checked' &&
      brief.game_status === 'checked' &&
      this.rosterCurrent() &&
      this.capture().pool_complete &&
      !this.capture().players.some(
        (player) =>
          isAvailable(player) &&
          player.availability === 'waiver' &&
          !Number.isFinite(Date.parse(player.waiver_clear_at ?? '')),
      ) &&
      !brief.pickups.length &&
      this.statusComplete() &&
      !this.exceptions().length
    );
  });
  readonly gaps = computed(() =>
    dailyCategories.flatMap(({ code, label, lead }) => {
      const standing = this.view().standings.find((item) => item.category === code);
      if (!standing) return [];
      const preferred = lead ? standing.buffer_down : standing.gap_up;
      const gap = preferred ?? (lead ? standing.gap_up : standing.buffer_down);
      const showLead = preferred === null ? !lead : lead;
      const ratio = code.includes('%');
      if (gap === null || !Number.isFinite(gap)) return [{ label, text: 'Gap unavailable' }];
      const value = ratio ? gap * 100 : gap;
      const amount = value > 0 && value < 0.01 ? '<0.01' : number.format(value);
      const formatted = ratio ? `${amount} percentage points` : amount;
      return [
        {
          label,
          text: showLead
            ? `Lead of ${formatted} over the team below`
            : `${formatted} to tie the team ahead`,
        },
      ];
    }),
  );
}
