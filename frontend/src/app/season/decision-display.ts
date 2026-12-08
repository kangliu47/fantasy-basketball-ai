import { MoveCategory } from './season-moves.models';

const number = new Intl.NumberFormat('en-US', { maximumFractionDigits: 2 });

const labels: Record<string, string> = {
  PTS: 'Points',
  REB: 'Rebounds',
  AST: 'Assists',
  STL: 'Steals',
  BLK: 'Blocks',
  '3PM': 'Threes',
};

const dateLabel = new Intl.DateTimeFormat('en-US', {
  timeZone: 'UTC',
  month: 'short',
  day: 'numeric',
});

export function categoryLabel(code: string): string {
  return labels[code] ?? code;
}

export function shortDate(date: string): string {
  return dateLabel.format(Date.parse(date));
}

export function formatAmount(value: number): string {
  if (value !== 0 && Math.abs(value) < 0.01) return '<0.01';
  return number.format(value);
}

export function formatSigned(value: number): string {
  return value === 0 ? '0' : (value > 0 ? '+' : '−') + formatAmount(Math.abs(value));
}

export function formatEffect(row: MoveCategory): string {
  if (row.delta === null) return 'Unavailable';
  return row.delta_unit === 'percentage_points'
    ? `${formatSigned(row.delta)} pp ${row.category}`
    : `${formatSigned(row.delta)} ${categoryLabel(row.category).toLowerCase()}`;
}

export function formatBranch(row: MoveCategory, value: number | null): string {
  if (value === null) return 'Unavailable';
  return row.delta_unit === 'percentage_points'
    ? `${formatAmount(value * 100)}%`
    : formatAmount(value);
}
