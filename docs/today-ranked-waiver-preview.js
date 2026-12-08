/* All teams, observations, rates and rankings in this HTML preview are synthetic. */
const categories = {
  PTS: { label: 'Points', gap: 38, lead: 24 },
  REB: { label: 'Rebounds', gap: 17, lead: 15 },
  AST: { label: 'Assists', gap: 15, lead: 5 },
  STL: { label: 'Steals', gap: 2, lead: 10 },
  BLK: { label: 'Blocks', gap: 3, lead: 7 },
  '3PM': { label: 'Threes', gap: 12, lead: 8 },
  'FG%': { label: 'Field goal %', gap: 0.40, lead: 0.30, credited: [810, 1680] },
  'FT%': { label: 'Free throw %', gap: 0.55, lead: 0.20, credited: [327, 410] },
};

function player(id, name, positions, rates, changes = {}) {
  return { id, name, positions, rates, games: 4, ...changes };
}

// PTS, REB, AST, STL, BLK, 3PM, FGM, FGA, FTM, FTA per played game.
const roster = [
  player('moss', 'Riley Moss', 'PG/SG', [9, 3, 2.4, .6, .2, 1.2, 3.1, 7, 1.8, 2], { note: 'Bench guard in this example.' }),
  player('stone', 'Devon Stone', 'PF/C', [12, 8, 1.5, .5, 2.3, .3, 4.7, 8, 2.3, 3], { note: 'Provides 2.3 blocks per played game in this sample.' }),
  player('lane', 'Avery Lane', 'SF/PF', [12, 4, 1.4, .7, .85, 1.6, 4.1, 9, 2.2, 3.1]),
];

const pool = [
  player('ellis', 'Morgan Ellis', 'SF/PF', [11, 5, 1.6, 1.7, 1.6, 1, 4, 8.5, 2, 2.6], { waiver: true }),
  player('reed', 'Casey Reed', 'PG/SG', [12, 3, 4.7, .9, .2, 1.4, 4.2, 8.4, 2.2, 2.4]),
  player('bell', 'Micah Bell', 'SF/PF', [17, 6, 2.7, 1.1, .9, 2, 6.2, 12, 2.6, 3]),
  player('kim', 'Taylor Kim', 'SG/SF', [13, 4, 2.5, 1.5, .4, 1.9, 4.7, 10, 1.7, 2]),
  player('clark', 'Robin Clark', 'PF/C', [10, 7, 1.4, .8, 1.5, .6, 4, 7.3, 1.4, 2.2]),
  player('shah', 'Cameron Shah', 'PG', [14, 2, 3.9, .7, .1, 2.2, 5.1, 11, 1.6, 1.8]),
  player('park', 'Jamie Park', 'SF/PF', [10, 5, 1.8, 1.4, 1.1, .9, 3.7, 8, 1.7, 2.1]),
  player('wells', 'Drew Wells', 'SF/PF', [12, 4, 2.6, 1, .8, 1.4, 4.3, 9.1, 2, 2.4],
    { games: 2, waiver: true, role: { before: 15, beforeGames: 4, after: 26 } }),
  player('fox', 'Parker Fox', 'SG/SF', [11, 4, 1.7, .8, .5, 1.5, 4, 9, 1.5, 2],
    { games: 3, role: { before: 18, beforeGames: 4, after: 24 } }),
  player('rivera', 'Reese Rivera', 'PG/SG', [10, 3, 3.2, .8, .2, 1.1, 3.7, 8, 1.5, 1.8]),
  player('davis', 'Blake Davis', 'C', [8, 7, .8, .4, 1.2, .1, 3.3, 6, 1.3, 2.1]),
];

const lenses = {
  overall: {
    label: 'Overall upgrade',
    description: 'Balance gaps you could close against leads you could lose.',
    weights: { positive: {}, negative: {} },
  },
  stocks: {
    label: 'Steals & blocks',
    description: 'Favor steals and blocks from SF/PF-eligible pickups. ESPN still needs to confirm that the slot has room.',
    weights: { positive: { STL: 8, BLK: 8 }, negative: { STL: 8, BLK: 8, AST: 2 } },
  },
  protect: {
    label: 'Assists & shooting',
    description: 'Protect the narrow assists and shooting leads. Weight losses in those categories twice as heavily as gains.',
    weights: {
      positive: { AST: 5, 'FG%': 3, 'FT%': 3 },
      negative: { AST: 10, 'FG%': 6, 'FT%': 6 },
    },
  },
  role: {
    label: 'Injury openings',
    description: 'Watch players whose minutes rose after a teammate injury. Review the small sample before assuming the role will stick.',
    weights: { positive: {}, negative: {} },
  },
};

const defaultStarts = 3;
const textNumber = new Intl.NumberFormat('en-US', { maximumFractionDigits: 2 });
const plain = value => textNumber.format(value);
const signed = value => {
  const rounded = Math.round(value * 100) / 100;
  if (rounded === 0) return '0';
  return rounded < 0 ? '−' + plain(Math.abs(rounded)) : '+' + plain(rounded);
};
const content = document.querySelector('#content');
const stateSelect = document.querySelector('#preview-state');
const byId = (rows, id) => rows.find(row => row.id === id);
let view = 'today';
let lens = 'overall';
let pair = null;
let from = 'alternatives';
let addStarts = defaultStarts;
let dropStarts = defaultStarts;
let lastPair = null;
let returnLens = null;
let backToTodayButton = null;

function compare(add, drop, addedStarts = defaultStarts, droppedStarts = defaultStarts) {
  return Object.entries(categories).map(([code, category], index) => {
    const [makes, attempts] = category.credited ?? [];
    if (category.credited) {
      const makeIndex = code === 'FG%' ? 6 : 8;
      const rate = (p, starts) => 100 * (makes + p.rates[makeIndex] * starts) /
        (attempts + p.rates[makeIndex + 1] * starts);
      const keep = rate(drop, droppedStarts);
      const alternative = rate(add, addedStarts);
      return { code, ...category, keep, alternative, delta: alternative - keep };
    }
    const keep = drop.rates[index] * droppedStarts;
    const alternative = add.rates[index] * addedStarts;
    return { code, ...category, keep, alternative, delta: alternative - keep };
  });
}

function pressure(row) {
  const distance = row.delta >= 0 ? row.gap : row.lead;
  return Math.min(1, Math.abs(row.delta) / distance);
}

function score(rows, key) {
  const weights = lenses[key].weights;
  return rows.reduce((total, row) => {
    const weight = (row.delta >= 0 ? weights.positive[row.code] : weights.negative[row.code]) ?? 1;
    return total + Math.sign(row.delta) * pressure(row) * weight;
  }, 0);
}

function ranked(key) {
  const eligible = pool.filter(add => {
    if (key === 'stocks') return /SF|PF/.test(add.positions);
    if (key === 'role') return Boolean(add.role);
    return true;
  });
  return eligible.map(add => {
    const drops = roster.map(drop => {
      const rows = compare(add, drop);
      return { add, drop, rows, score: score(rows, key) };
    }).sort((a, b) => b.score - a.score || a.drop.name.localeCompare(b.drop.name));
    return drops[0];
  }).sort((a, b) => {
    if (key === 'role') {
      const change = p => p.role.after - p.role.before;
      const byMinutes = change(b.add) - change(a.add);
      if (byMinutes !== 0) return byMinutes;
    }
    return b.score - a.score || a.add.name.localeCompare(b.add.name);
  }).slice(0, 10);
}

function showChange(row) {
  return row.code.endsWith('%') ? signed(row.delta) + ' pp ' + row.code :
    signed(row.delta) + ' ' + row.label.toLowerCase();
}

function highlights(rows, key, gain) {
  const weights = gain ? lenses[key].weights.positive : lenses[key].weights.negative;
  return rows.filter(row => gain ? row.delta > .005 : row.delta < -.005)
    .sort((a, b) => pressure(b) * (weights[b.code] ?? 1) - pressure(a) * (weights[a.code] ?? 1))
    .slice(0, 2).map(showChange).join(' · ') || 'None in this scenario';
}

function button(label, action, options = {}) {
  return `<button type="button" class="showcase-button ${options.tone ?? ''}" data-go="${action}">${label}</button>`;
}

function heading(text) {
  return `<h1 class="showcase-title" tabindex="-1">${text}</h1>`;
}

function emptyState(state) {
  const reason = state === 'empty'
    ? 'Standings, category gaps and waiver options are unavailable until the first league check.'
    : state === 'stale'
      ? 'The last saved pool leaves ownership and timing unverified.'
      : 'The recent games sample is incomplete. Check data before comparing swaps.';
  return `<section class="showcase-card"><h2>No verified waiver ranking</h2><p>${reason}</p>
    ${button('Check data &amp; connection', 'data', { tone: 'primary' })}</section>`;
}

function today() {
  const state = stateSelect.value;
  if (state === 'empty') return heading('Today') + emptyState(state);
  return heading('Today') + `
    <p class="meta">River City · standings saved ${state === 'stale' ? 'Dec 5' : 'Dec 7'}</p>
    <section class="showcase-card team-summary" aria-labelledby="team-summary">
      <div class="line"><h2 id="team-summary">What changed</h2>${button('League standings', 'standings', { tone: 'link-button' })}</div>
      ${state === 'stale'
        ? '<p class="position"><strong>#10 of 12 · 44 roto pts</strong></p><p>Today’s change is unavailable.</p>'
        : '<p class="position"><strong>#8 of 12 · 48 roto pts</strong></p><p><strong>+4 roto pts since Dec 5</strong> <span class="meta">· Dec 6 missing</span></p><p class="attribution"><strong>Steals +2 · Blocks +1 · Assists +1</strong> <span class="meta">roto pts</span></p>'}
      <dl class="gaps">
        <div><dt>Chase</dt><dd>2 steals · 3 blocks to tie</dd></div>
        <div><dt>Defend</dt><dd>5 assists · 0.20 pp FT% lead</dd></div>
      </dl>
    </section>
    ${state !== 'ready' ? emptyState(state) : `
    <section class="showcase-card next" aria-labelledby="next">
      <h2 id="next">Hold until you verify SF/PF starts</h2>
      <p>Bell for Moss could add steals and blocks with no modeled category loss at 3 starts each. Confirm there’s room at SF/PF.</p>
      ${button('Review ranked waiver swaps', 'alternatives', { tone: 'primary' })}
      <p class="meta timing">Next saved waiver processing · Wed, Dec 9, 11 AM EST. Claim cutoff unverified.</p>
    </section>`}`;
}

function decisionThreshold(option) {
  const { add, drop, rows } = option;
  if (lens === 'role') return `After a starter injury, ${add.role.before} min/game in ${add.role.beforeGames} games rose to ${add.role.after} in ${add.games}. Recheck if the starter returns.`;
  if (add.id === 'ellis' && drop.id === 'moss') {
    const minBlocks = Math.ceil(drop.rates[4] * defaultStarts / add.rates[4]);
    return `Ellis needs at least ${minBlocks} credited start to improve blocks versus Moss’s 3. Check waiver clearance and the SF/PF slot.`;
  }
  const gapRow = rows.filter(row => ['STL', 'BLK', 'AST'].includes(row.code) && row.delta >= row.gap)
    .sort((a, b) => b.delta / b.gap - a.delta / a.gap)[0];
  if (gapRow && add.waiver) return `Could cover the saved ${gapRow.label.toLowerCase()} gap if the player clears in time and opponents’ totals stay put.`;
  if (gapRow) return `Could cover the saved ${gapRow.label.toLowerCase()} gap if opponents’ totals stay put. Recheck after sync.`;
  if (add.waiver) return 'Check the ESPN cutoff and whether the player clears before the assumed starts.';
  return `Recheck if ${drop.name.split(' ').at(-1)} has more usable starts than ${add.name.split(' ').at(-1)}.`;
}

function alternatives() {
  if (stateSelect.value !== 'ready') {
    return button('← Back to Today', 'today', { tone: 'link-button' }) + heading('Waiver alternatives') +
      emptyState(stateSelect.value);
  }
  const rows = ranked(lens);
  return `
    ${button('← Back to Today', 'today', { tone: 'link-button' })}${heading('Waiver alternatives')}
    <div class="lenses" role="group" aria-label="Rank by decision">
      ${Object.entries(lenses).map(([key, option]) => `<button class="showcase-button" type="button" data-lens="${key}" aria-pressed="${key === lens}">${option.label}</button>`).join('')}
    </div>
    <p class="lens-reason">${lenses[lens].description}</p>
    <p class="meta"><strong>Versus keep, next 7 days.</strong> Hold if you can’t verify the starts or accept the cost.</p>
    <p class="meta count">${rows.length} alternative${rows.length === 1 ? '' : 's'} · pool saved Dec 7</p>
    <ol class="shortlist">
      ${rows.map(option => `
      <li class="showcase-card swap">
        <h2>Add ${option.add.name}</h2>
        <p><strong>Consider dropping ${option.drop.name}</strong></p>
        <p class="meta">${option.add.positions} · ${option.add.waiver ? 'On waivers' : 'Free agent'} · ${option.add.games}-game sample</p>
        <dl class="effects">
          <div><dt>Gain</dt><dd>${highlights(option.rows, lens, true)}</dd></div>
          <div><dt>Give up</dt><dd>${highlights(option.rows, lens, false)}</dd></div>
          <div><dt>Starts</dt><dd>Assume 3 pickup / 3 keep · unverified</dd></div>
        </dl>
        <p class="condition">${decisionThreshold(option)}</p>
        <button class="showcase-button pair-button" type="button" data-pair="${option.add.id}:${option.drop.id}" aria-label="Compare ${option.add.name} for ${option.drop.name}">Compare this swap →</button>
      </li>`).join('')}
    </ol>
    <details class="method"><summary>How these example swaps are ordered</summary>
      <p>In this mock each pickup is tested against each of the three eligible synthetic roster drops. Each list shows the best pair per pickup for that lens. A category’s gain is divided by the gap ahead and its loss by the lead below, each capped at 1. The overall list uses equal category weights, and the category lenses emphasize their named priorities. Injury openings sort by observed minutes gained first. The orders use saved category and role evidence.</p>
      <p>The real app compares a named pair once its inputs are supplied. A top-10 ranking and choice of drop would need an approved ranking method and explicit starts. Shooting uses the credited makes and attempts in both branches.</p>
    </details>`;
}

function selectLabel(label, name, value) {
  return `<label>${label}<select id="${name}">${Array.from({ length: 8 }, (_, number) =>
    `<option value="${number}" ${number === value ? 'selected' : ''}>${number}</option>`).join('')}</select></label>`;
}

function numberInBranch(row, amount) {
  return row.code.endsWith('%') ? plain(amount) + '%' : plain(amount);
}

function comparison() {
  if (!pair) return heading('Compare') + `<section class="showcase-card"><p>Choose a waiver swap to open the exact pickup and drop.</p>${button('Review ranked waiver swaps', 'alternatives', { tone: 'primary' })}</section>`;
  const add = byId(pool, pair.add);
  const drop = byId(roster, pair.drop);
  const rows = compare(add, drop, addStarts, dropStarts);
  const value = score(rows, lens);
  let verdict = 'No advantage over keeping ' + drop.name;
  if (value < 0) verdict = 'Keep ' + drop.name + ' under these assumptions';
  if (value > 0) verdict = lens === 'role' ? 'Monitor the role before swapping' : 'Could improve fit under these assumptions';
  const blocks = rows.find(row => row.code === 'BLK');
  const blockCost = blocks.delta < -.005 && lens === 'stocks'
    ? ` Keep ${drop.name} if protecting blocks matters most.` : '';
  const sameAddExample = add.id === 'ellis'
    ? `<p class="blocks-call"><strong>Blocks versus keep</strong> · ${showChange(blocks)} over 7 days.${blockCost}</p>`
    : '';
  return `
    ${button('← Back to alternatives', from, { tone: 'link-button' })}
    ${heading('Compare add/drop')}
    <section class="showcase-card">
      <h2>Add ${add.name} · drop ${drop.name}</h2>
      <p class="verdict"><strong>${verdict}.</strong> ${add.waiver ? 'Check clearance and cutoff in ESPN.' : 'Recheck ownership and lineup slots in ESPN.'}</p>
      ${sameAddExample}
      <dl class="effects">
        <div><dt>Gain</dt><dd>${highlights(rows, lens, true)}</dd></div>
        <div><dt>Give up</dt><dd>${highlights(rows, lens, false)}</dd></div>
      </dl>
      <p class="meta">Next 7 days · ${addStarts} pickup / ${dropStarts} keep starts assumed · usable starts unverified</p>
      <div class="compare-controls">
        <label>Try a different drop
          <select id="drop-player">${roster.map(candidate => `<option value="${candidate.id}" ${candidate.id === drop.id ? 'selected' : ''}>${candidate.name}</option>`).join('')}</select>
        </label>
        ${selectLabel('Pickup starts', 'add-starts', addStarts)}
        ${selectLabel('Keep starts', 'drop-starts', dropStarts)}
      </div>
      ${drop.note ? `<p class="meta">${drop.name} · ${drop.note}</p>` : ''}
      <details class="category-detail"><summary>All category changes versus keep</summary>
        <p class="meta">Counting rows show the affected starts only. Shooting includes already credited volume in both branches. The comparison leaves out other future contributions.</p>
        <table>
          <thead><tr><th scope="col">Category</th><th scope="col">Keep</th><th scope="col">Swap</th><th scope="col">Change</th></tr></thead>
          <tbody>${rows.map(row => `<tr>
            <th scope="row">${row.code}</th><td>${numberInBranch(row, row.keep)}</td>
            <td>${numberInBranch(row, row.alternative)}</td>
            <td>${signed(row.delta)}${row.code.endsWith('%') ? ' pp' : ''}</td>
          </tr>`).join('')}</tbody>
        </table>
      </details>
    </section>`;
}

function support() {
  if (view === 'standings') {
    return button('← Back to Today', 'today', { tone: 'link-button' }) + heading('League standings') +
      `<section class="showcase-card"><h2>Saved observations</h2>
      <p>Dec 5 · #10 · 44 roto pts</p>
      ${stateSelect.value === 'stale' ? '<p>Later scored observations unavailable.</p>' :
        '<p>Dec 6 · Missing observation</p><p>Dec 7 · #8 · 48 roto pts</p><p>Four roto points gained since Dec 5, with 2 from steals, 1 from blocks and 1 from assists.</p>'}
      <p class="meta">Category gaps are measured at the last saved check.</p></section>`;
  }
  const text = view === 'roster'
    ? 'Saved membership and position eligibility are available. Starting, bench and IR slots, remaining games and pace need an ESPN check.'
    : 'In the Mac app this opens the dates and coverage of saved standings, roster, player pool and recent production. The preview uses local synthetic data.';
  return button('← Back to Today', 'today', { tone: 'link-button' }) +
    heading(view === 'roster' ? 'My roster' : 'Data & connection') +
    `<section class="showcase-card"><p>${text}</p></section>`;
}

function render(focus) {
  if (view === 'today') content.innerHTML = today();
  else if (view === 'alternatives') content.innerHTML = alternatives();
  else if (view === 'compare') content.innerHTML = comparison();
  else content.innerHTML = support();
  document.querySelectorAll('nav button[data-go]').forEach(control => {
    if (control.dataset.go === view) control.setAttribute('aria-current', 'page');
    else control.removeAttribute('aria-current');
  });
  if (focus) {
    const element = [...content.querySelectorAll('button')].find(control =>
      (focus.pair && control.dataset.pair === focus.pair) ||
      (focus.lens && control.dataset.lens === focus.lens) ||
      (focus.action && control.dataset.go === focus.action)) ??
      (focus.id && document.getElementById(focus.id)) ??
      content.querySelector('h1');
    if (focus.heading) window.scrollTo(0, 0);
    element.focus({ preventScroll: Boolean(focus.heading) });
  }
}

document.addEventListener('click', event => {
  const control = event.target.closest('button');
  if (!control) return;
  const { go, lens: key, pair: picked } = control.dataset;
  if (key) {
    lens = key;
    render({ lens });
  } else if (picked) {
    const [add, drop] = picked.split(':');
    pair = { add, drop };
    from = view;
    lastPair = picked;
    returnLens = lens;
    addStarts = dropStarts = defaultStarts;
    view = 'compare';
    render({ heading: true });
  } else if (go) {
    const previous = view;
    if (go === 'compare' && control.closest('nav')) pair = null;
    if (previous === 'today' && control.closest('main')) backToTodayButton = go;
    view = go;
    if (previous === 'compare' && go === from && lastPair && pair) {
      lens = returnLens;
      render({ pair: lastPair });
    } else if (go === 'today' && previous !== 'today' && backToTodayButton) {
      render({ action: backToTodayButton, heading: true });
    } else {
      render({ heading: true });
    }
  }
});

content.addEventListener('change', event => {
  const { id, value } = event.target;
  if (id === 'drop-player') pair = { ...pair, drop: value };
  else if (id === 'add-starts') addStarts = Number(value);
  else if (id === 'drop-starts') dropStarts = Number(value);
  else return;
  const expanded = content.querySelector('.category-detail').open;
  render({ id });
  if (expanded) content.querySelector('.category-detail').open = true;
});

stateSelect.addEventListener('change', () => {
  view = 'today';
  pair = null;
  lens = 'overall';
  render({ heading: true });
});
render();
