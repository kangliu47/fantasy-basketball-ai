import {
  Component,
  afterNextRender,
  computed,
  ElementRef,
  inject,
  Injector,
  input,
  model,
  output,
  signal,
  viewChild,
  viewChildren,
} from '@angular/core';
import { rxResource } from '@angular/core/rxjs-interop';
import { FormsModule } from '@angular/forms';
import { MatButtonModule } from '@angular/material/button';
import { categoryLabel, formatBranch, formatEffect } from './decision-display';
import { SeasonApi } from './season-api';
import {
  DecisionResult,
  MoveContext,
  MoveLens,
  MoveRequest,
  RankedSwap,
} from './season-moves.models';
import { SeasonView } from './season.models';
import { easternTime } from './season-today-evidence';

@Component({
  selector: 'app-season-decision-workspace',
  imports: [FormsModule, MatButtonModule],
  templateUrl: './season-decision-workspace.html',
  styleUrl: './season-decision-workspace.scss',
})
export class SeasonDecisionWorkspace {
  readonly view = input.required<SeasonView>();
  readonly context = input.required<MoveContext>();
  readonly decisions = input.required<DecisionResult | null>();
  readonly loading = input(false);
  readonly current = input(false);
  readonly lens = model<MoveLens>('overall');
  readonly showData = output<void>();
  readonly showToday = output<void>();
  readonly showResearch = output<void>();

  private readonly api = inject(SeasonApi);
  private readonly injector = inject(Injector);
  private readonly title = viewChild<ElementRef<HTMLElement>>('panelTitle');
  private readonly swapButtons = viewChildren<ElementRef<HTMLButtonElement>>('swapButton');

  readonly lenses: { key: MoveLens; label: string; reason: string }[] = [
    {
      key: 'overall',
      label: 'Overall upgrade',
      reason: 'Balance gaps you could close against leads you could lose.',
    },
    {
      key: 'stocks',
      label: 'Steals & blocks',
      reason:
        'Favor steals and blocks from SF/PF-eligible pickups. Available slot capacity is unverified.',
    },
    {
      key: 'protect',
      label: 'Assists & shooting',
      reason: 'Give assists and shooting more weight, especially when a swap threatens a lead.',
    },
    {
      key: 'injury',
      label: 'Injury openings',
      reason:
        'Monitor sourced rotation openings. The order favors observed minutes gains, and future roles remain unverified.',
    },
  ];
  readonly easternTime = easternTime;
  readonly formatEffect = formatEffect;
  readonly formatBranch = formatBranch;
  readonly categoryLabel = categoryLabel;
  readonly starts = [0, 1, 2, 3, 4, 5, 6, 7];
  readonly reason = computed(() => this.lenses.find((item) => item.key === this.lens())?.reason);
  readonly options = computed(() =>
    this.current() ? (this.decisions()?.shortlists[this.lens()] ?? []) : [],
  );
  readonly section = signal<'shortlist' | 'swap' | 'trade'>('shortlist');
  readonly pair = signal<RankedSwap | null>(null);
  readonly dropId = signal('');
  readonly receiveId = signal('');
  readonly added = signal(3);
  readonly removed = signal(3);
  readonly sendTraded = signal(3);
  readonly receiveKept = signal(3);
  readonly players = computed(() => this.view().capture?.players ?? []);
  readonly roster = computed(() =>
    this.players().filter(
      (p) => p.availability === 'rostered' && p.team_id === this.context().team_id,
    ),
  );
  readonly otherRoster = computed(() =>
    this.players().filter(
      (p) =>
        p.availability === 'rostered' && p.team_id !== null && p.team_id !== this.context().team_id,
    ),
  );
  readonly dropReviews = computed(() =>
    this.roster().flatMap((player) => {
      const review = this.decisions()?.drop_reviews?.[player.id];
      return review ? [{ player, review }] : [];
    }),
  );
  readonly dropName = computed(() => this.roster().find((p) => p.id === this.dropId())?.name ?? '');
  readonly submitted = signal<MoveRequest | null>(null);
  readonly result = rxResource({
    params: () => {
      const request = this.submitted();
      return request?.context.signature === this.context().signature ? request : undefined;
    },
    stream: ({ params }) => this.api.compareMove(params),
  });

  openSwap(pair: RankedSwap) {
    this.pair.set(pair);
    this.dropId.set(pair.drop_id);
    this.added.set(this.decisions()?.added_starts ?? 3);
    this.removed.set(this.decisions()?.dropped_starts ?? 3);
    this.section.set('swap');
    this.compare();
    this.focusTitle();
  }

  openTrade() {
    this.dropId.set('');
    this.receiveId.set('');
    this.submitted.set(null);
    this.added.set(3);
    this.removed.set(3);
    this.sendTraded.set(3);
    this.receiveKept.set(3);
    this.section.set('trade');
    this.focusTitle();
  }

  back() {
    this.submitted.set(null);
    const selected = this.section() === 'swap' ? this.pair()?.add_id : undefined;
    this.section.set('shortlist');
    if (!selected) {
      this.focusTitle();
      return;
    }
    afterNextRender(
      () => {
        const trigger = this.swapButtons().find(
          (button) => button.nativeElement.dataset['addId'] === selected,
        );
        (trigger ?? this.title())?.nativeElement.focus();
      },
      { injector: this.injector },
    );
  }

  compare() {
    const context = this.context();
    const swap = this.pair();
    const drop = this.dropId();
    if (!drop) return;
    if (this.section() === 'swap' && swap) {
      this.submitted.set({
        context,
        basis: 'recent',
        days: 7,
        lens: this.lens(),
        add_drop: {
          add: swap.add_id,
          drop,
          added_starts: this.added(),
          dropped_starts: this.removed(),
        },
      });
    } else if (this.section() === 'trade' && this.receiveId()) {
      this.submitted.set({
        context,
        basis: 'recent',
        days: 7,
        trade: {
          send: [
            { player: drop, starts_if_kept: this.removed(), starts_if_traded: this.sendTraded() },
          ],
          receive: [
            {
              player: this.receiveId(),
              starts_if_kept: this.receiveKept(),
              starts_if_traded: this.added(),
            },
          ],
        },
      });
    }
  }

  clearResult() {
    this.submitted.set(null);
  }

  private focusTitle() {
    afterNextRender(
      () => {
        this.title()?.nativeElement.focus();
        this.title()?.nativeElement.scrollIntoView?.({ block: 'nearest' });
      },
      { injector: this.injector },
    );
  }
}
