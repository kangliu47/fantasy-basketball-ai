const get = (id) => document.getElementById(id);

const players = {
  ellis: {"name": "Morgan Ellis", "positions": "SF / PF", "status": "On waivers", "market": "Trend unavailable"},
  reed: {"name": "Casey Reed", "positions": "PG / SG", "status": "Free agent", "market": "Trend unavailable"},
  wells: {"name": "Drew Wells", "positions": "SF / PF", "status": "Free agent", "market": "Trend unavailable"},
  bell: {"name": "Micah Bell", "positions": "SF / PF", "status": "Free agent", "market": "Trend unavailable"},
  moss: {"name": "Riley Moss", "positions": "PG / SG", "status": "Active"},
  stone: {"name": "Devon Stone", "positions": "PF / C", "status": "Active"},
  lane: {"name": "Avery Lane", "positions": "SF / PF", "status": "Out"},
  naz: {"name": "Naz Reid (synthetic)", "positions": "PF / C", "status": "Active"},
  taylor: { name: 'Lee Taylor', positions: 'SF / PF', status: 'Free agent', market: 'Trend unavailable' },
  guard: {"name": "Synthetic guard", "positions": "PG / SG", "status": "Active"},
};
const roster = ['moss', 'stone', 'lane', 'naz', 'guard'];
const views = {
  today: 'Today', roster: 'My roster', waivers: 'Waivers', shortlist: 'Waiver alternatives',
  trade: 'Compare a trade', compare: 'Compare moves', standings: 'League standings',
  player: 'Player evidence', search: 'Player search', connection: 'Data & connection',
};
const nearbyTeams = [
  {"name": "Synthetic Club 6", "points": 96.0, "ranks": [1.0, 1.0, 1.0, 1.0, 1.0, 1.0], "values": [88.0, 102.0, 390.0, 552.0, "83.06%", "50.61%"]},
  {"name": "Synthetic Club 5", "points": 88.0, "ranks": [2.0, 2.0, 2.0, 2.0, 2.0, 2.0], "values": [85.0, 100.0, 375.0, 535.0, "82.51%", "50.21%"]},
  {"name": "Synthetic Club 4", "points": 80.0, "ranks": [3.0, 3.0, 3.0, 3.0, 3.0, 3.0], "values": [82.0, 98.0, 360.0, 518.0, "81.96%", "49.81%"]},
  {"name": "Synthetic Club 3", "points": 72.0, "ranks": [4.0, 4.0, 4.0, 4.0, 4.0, 4.0], "values": [79.0, 96.0, 345.0, 501.0, "81.41%", "49.41%"]},
  {"name": "Synthetic Club 2", "points": 64.0, "ranks": [5.0, 5.0, 5.0, 5.0, 5.0, 5.0], "values": [76.0, 94.0, 330.0, 484.0, "80.86%", "49.01%"]},
  {"name": "Synthetic Club 1", "points": 56.0, "ranks": [6.0, 6.0, 6.0, 6.0, 6.0, 6.0], "values": [73.0, 92.0, 315.0, 467.0, "80.31%", "48.61%"]},
  {"name": "Synthetic River City", "points": 48.0, "ranks": [7.0, 7.0, 7.0, 7.0, 7.0, 7.0], "values": [70.0, 90.0, 300.0, 450.0, "79.76%", "48.21%"], "mine": true},
  {"name": "Synthetic Club 7", "points": 40.0, "ranks": [8.0, 8.0, 8.0, 8.0, 8.0, 8.0], "values": [63.0, 80.0, 298.0, 435.0, "79.51%", "47.91%"]},
  {"name": "Synthetic Club 8", "points": 32.0, "ranks": [9.0, 9.0, 9.0, 9.0, 9.0, 9.0], "values": [56.0, 70.0, 296.0, 420.0, "79.26%", "47.61%"]},
  {"name": "Synthetic Club 9", "points": 24.0, "ranks": [10.0, 10.0, 10.0, 10.0, 10.0, 10.0], "values": [49.0, 60.0, 294.0, 405.0, "79.01%", "47.31%"]},
  {"name": "Synthetic Club 10", "points": 16.0, "ranks": [11.0, 11.0, 11.0, 11.0, 11.0, 11.0], "values": [42.0, 50.0, 292.0, 390.0, "78.76%", "47.01%"]},
  {"name": "Synthetic Club 11", "points": 8.0, "ranks": [12.0, 12.0, 12.0, 12.0, 12.0, 12.0], "values": [35.0, 40.0, 290.0, 375.0, "78.51%", "46.71%"]},
];
const stats = ['BLK', 'STL', 'AST', 'REB', 'FT%', 'FG%'];
const trend = [
  { date: '2026-12-05', label: 'Dec 5', points: 41.5 },
  { date: '2026-12-06', label: 'Dec 6', points: null },
  { date: '2026-12-07', label: 'Dec 7', points: 42.5 },
  { date: '2026-12-08', label: 'Dec 8', points: 48 },
];
const categoryGaps = [
  { code: 'STL', name: 'Steals', chase: 2, lead: 10 },
  { code: 'BLK', name: 'Blocks', chase: 3, lead: 7 },
  { code: 'AST', name: 'Assists', chase: 15, lead: 2, atRisk: true },
];
const holdReason = 'Ellis for Moss · +4.2 BLK, −2.4 AST. Three starts each · 2-assist lead at risk.';
const state = { view: 'today', parent: 'today', landscapeOrigin: 'today', lens: 'overall', order: 'trending', category: 'BLK', approach: 'Balanced', focus: new Set(), key: 'ellis', expanded: false };
const pressed = (selector, key, value) => {
  document.querySelectorAll(selector).forEach((item) => item.setAttribute('aria-pressed', String(item.dataset[key] === value)));
};
const selectValue = (id, value) => { get(id).value = value; };

function drawTrend(canvas) {
  const { width, height } = canvas.getBoundingClientRect();
  if (!width || !height) return;
  const scale = window.devicePixelRatio || 1;
  canvas.width = Math.round(width * scale);
  canvas.height = Math.round(height * scale);
  const ctx = canvas.getContext('2d');
  ctx.scale(scale, scale);
  const theme = getComputedStyle(canvas);
  const ink = theme.getPropertyValue('--showcase-green-strong');
  const grid = theme.getPropertyValue('--showcase-line');
  const values = trend.flatMap(({ points }) => points === null ? [] : [points]);
  const low = Math.floor(Math.min(...values) / 5) * 5;
  const high = Math.max(low + 5, Math.ceil(Math.max(...values) / 5) * 5);
  const gutter = 28;
  const top = 12;
  const bottom = height - 9;
  const step = (width - gutter) / trend.length;
  const xAt = (index) => gutter + (index + 0.5) * step;
  const yAt = (points) => bottom - (points - low) / (high - low) * (bottom - top);

  ctx.font = '13px ' + theme.getPropertyValue('--showcase-font');
  ctx.textBaseline = 'middle';
  ctx.fillStyle = theme.getPropertyValue('--text-muted');
  ctx.strokeStyle = grid;
  ctx.lineWidth = 1;
  for (let value = low; value <= high; value += 5) {
    const y = yAt(value);
    ctx.fillText(value, 1, y);
    ctx.beginPath();
    ctx.moveTo(gutter, y);
    ctx.lineTo(width, y);
    ctx.stroke();
  }

  ctx.strokeStyle = theme.getPropertyValue('--control-line');
  ctx.setLineDash([3, 4]);
  trend.forEach(({ points }, index) => {
    if (points !== null) return;
    ctx.beginPath();
    ctx.moveTo(xAt(index), top);
    ctx.lineTo(xAt(index), bottom);
    ctx.stroke();
  });

  ctx.setLineDash([]);
  ctx.strokeStyle = ink;
  ctx.fillStyle = ink;
  ctx.lineWidth = 2.5;
  ctx.beginPath();
  trend.forEach(({ points }, index) => {
    if (points === null) return;
    if (index === 0 || trend[index - 1].points === null) ctx.moveTo(xAt(index), yAt(points));
    else ctx.lineTo(xAt(index), yAt(points));
  });
  ctx.stroke();

  trend.forEach(({ points }, index) => {
    if (points === null) return;
    ctx.beginPath();
    ctx.arc(xAt(index), yAt(points), 4, 0, Math.PI * 2);
    ctx.fill();
  });
}

function renderTodayCharts() {
  document.querySelector('.trend-days').innerHTML = trend.map(({ date, label, points }) =>
    '<li><time datetime="' + date + '">' + label + '</time>' +
    (points === null ? '<span class="missing">Missing</span>' : '<span class="visually-hidden">' + points + ' roto points</span>') +
    '</li>').join('');
  const max = 15;
  const bar = (side, value) => '<span class="gap-side ' + side + '" aria-hidden="true"><i class="gap-bar" style="--length:' + (100 * value / max) + '%"></i></span>';
  document.querySelector('.gap-rows').innerHTML = categoryGaps.map(({ code, name, chase, lead, atRisk }) =>
    '<li' + (atRisk ? ' class="at-risk"' : '') + '><abbr title="' + name + '">' + code +
    '</abbr><span class="gap-amount"><span class="visually-hidden">To tie above: </span>' + chase +
    '</span><span class="gap-track">' + bar('chase', chase) + bar('lead', lead) +
    '</span><span class="gap-amount lead-amount"><span class="visually-hidden">Lead below: </span>' +
    lead + (atRisk ? '<span class="visually-hidden">, at risk in the checked swap</span>' : '') + '</span></li>').join('');
  document.querySelectorAll('.gap-scale span').forEach((tick, index) => {
    tick.style.setProperty('--position', 100 * index / 6 + '%');
  });
  const canvas = get('roto-trend');
  new ResizeObserver(() => drawTrend(canvas)).observe(canvas);
}

function chooseView(view, { focus = true } = {}) {
  state.view = view;
  for (const key of Object.keys(views)) get(key).hidden = key !== view;
  get('more').open = false;
  const current = ['shortlist', 'trade'].includes(view) ? 'waivers'
    : view === 'standings' ? state.landscapeOrigin : view === 'player' ? state.parent : view;
  document.querySelectorAll('nav [data-view]').forEach((button) => {
    if (button.dataset.view === current) button.setAttribute('aria-current', 'page');
    else button.removeAttribute('aria-current');
  });
  const back = get('back');
  const parent = { shortlist: 'today', trade: 'shortlist', standings: state.landscapeOrigin, player: state.parent, compare: state.parent === 'player' ? 'player' : null }[view];
  back.hidden = !parent;
  back.dataset.view = parent || '';
  back.textContent = parent ? '← Back to ' + (parent === 'shortlist' ? 'ranked swaps' : views[parent]) : '';
  get('page-title').textContent = view === 'player' ? players[state.key].name : views[view];
  if (view === 'shortlist') renderShortlist();
  if (view === 'waivers') renderWaivers();
  if (view === 'standings') renderStandings();
  renderEvidence();
  if (focus) {
    window.scrollTo(0, 0);
    get('page-title').focus({ preventScroll: true });
  }
}

function renderEvidence() {
  const mode = get('demo-state').value;
  const feedback = get('feedback');
  const message = {
    stale: 'Recheck league data before acting. Roster ownership and usable starts may have changed.',
    empty: 'No saved live-season observation yet. Save league evidence to see ranks, roster and pickup comparisons.',
    error: 'Could not read saved live-season evidence.',
  }[mode];
  const showView = mode === 'ready' || (mode === 'stale' && ['today', 'roster', 'standings', 'player'].includes(state.view)) || state.view === 'connection';
  get(state.view).hidden = !showView;
  get('today-action').textContent = mode === 'stale' ? 'Recheck league data before acting' : 'Hold on the checked swaps';
  get('today-outlook').textContent = mode === 'stale'
    ? 'Ranked swap suggestions need current ownership evidence.'
    : holdReason;
  const todayAction = get('today').querySelector('.primary');
  todayAction.textContent = mode === 'stale' ? 'Data & connection' : 'Review ranked waiver swaps';
  todayAction.dataset.view = mode === 'stale' ? 'connection' : 'shortlist';
  get('evidence').hidden = mode === 'empty' || mode === 'error';
  get('evidence').textContent = 'Synthetic River City · League saved Dec 8 · ' + (mode === 'stale' ? 'Saved evidence is stale' : 'Complete player pool');
  feedback.hidden = showView;
  feedback.className = 'showcase-card narrow';
  feedback.replaceChildren();
  if (!showView) {
    const description = document.createElement('p');
    description.setAttribute('role', mode === 'error' ? 'alert' : 'status');
    description.textContent = message;
    const action = document.createElement('button');
    action.className = 'showcase-button primary';
    action.textContent = mode === 'error' ? 'Retry' : 'Data & connection';
    action.addEventListener('click', () => {
      if (mode === 'error') {
        selectValue('demo-state', 'ready');
        chooseView(state.view);
      } else chooseView('connection');
    });
    feedback.append(description, action);
  }
}

function renderWaivers() {
  const fit = state.order === 'fit';
  pressed('[data-order]', 'order', state.order);
  const focus = [...state.focus].join(' + ');
  get('waiver-method').textContent = fit
    ? state.approach + ' · Last ' + get('actuals').value + ' days of ESPN actuals' + (focus ? ' · Focus ' + focus : '')
    : 'ESPN roster-share change over seven days · percentage points';
  const entered = get('waiver-filter').value.trim().toLowerCase();
  const keys = fit ? ['bell', 'ellis', 'taylor', 'reed'] : ['ellis', 'reed', 'wells', 'bell'];
  const matching = keys.filter((key) => players[key].name.toLowerCase().includes(entered));
  get('show-targets').hidden = matching.length <= 3;
  get('show-targets').textContent = state.expanded ? 'Show shortlist' : 'All targets';
  const fitNotes = { bell: 'Supports PTS + REB', ellis: 'Supports PTS + BLK', taylor: 'Supports PTS + REB', reed: 'Review category fit' };
  get('waiver-players').innerHTML = matching.slice(0, state.expanded ? 4 : 3).map((key) => {
    const player = players[key];
    return '<li><div><button class="quiet" data-player="' + key + '">' + player.name + '</button><p class="meta">' +
      player.positions + ' · ' + player.status + '</p></div><div class="effects">' +
      (fit ? fitNotes[key] : player.market) + '</div></li>';
  }).join('') || '<li>No saved players match.</li>';
}

function renderShortlist() {
  pressed('[data-lens]', 'lens', state.lens);
  get('ranked-players').innerHTML = '<li><h2>No screened swap clears this lens</h2>' +
    '<p class="meta">Keep the current roster under the default starts. Use Compare moves to test an exact pair.</p></li>';
}

function renderStandings() {
  get('standings-rows').innerHTML = nearbyTeams.map(({ name, points, ranks, mine }) =>
    '<tr' + (mine ? ' class="mine"' : '') + '><th scope="row">' + name + (mine ? ' · You' : '') + '</th><td>' +
    points + '</td>' + ranks.map((rank) => '<td class="' + (rank <= 4 ? 'high' : rank >= 9 ? 'low' : '') +
      '">#' + rank + '</td>').join('') + '</tr>').join('');
  pressed('[data-stat]', 'stat', state.category);
  get('values-title').textContent = state.category + ' · current league values';
  const index = stats.indexOf(state.category);
  get('values-list').innerHTML = nearbyTeams.map(({ name, values }) =>
    '<div><dt>' + name + '</dt><dd>' + values[index] + '</dd></div>').join('');
}

function openPlayer(key) {
  state.parent = state.view;
  state.key = key;
  const player = players[key];
  get('player-meta').textContent = player.positions + ' · ' + player.status;
  chooseView('player');
}

function openPair(key) {
  selectValue('pickup', roster.includes(key) ? '' : players[key].name);
  selectValue('drop', roster.includes(key) ? players[key].name : '');
  selectValue('pair-horizon', 'game');
  selectValue('pickup-starts', '3');
  selectValue('keep-starts', '3');
  updatePair();
  chooseView('compare');
}

function updatePair() {
  get('pair-starts').hidden = get('pair-horizon').value === 'game';
  get('pair-submit').disabled = !get('pair-form').checkValidity();
  get('pair-result').hidden = true;
}

function updateTrade() {
  const starts = ['send-traded', 'send-kept', 'receive-traded', 'receive-kept'].map((id) => get(id).value);
  get('trade-assumptions').textContent = starts.every((start) => start === starts[0])
    ? '· ' + starts[0] + ' per player on each branch'
    : '· Send ' + starts[0] + ' move / ' + starts[1] + ' keep · Receive ' + starts[2] + ' move / ' + starts[3] + ' keep';
  get('trade-submit').disabled = !get('trade-form').checkValidity();
  get('trade-result').hidden = true;
}

function showResult(id) {
  get(id).hidden = false;
  get(id).focus();
}

function closeSearch() {
  get('player-search').classList.remove('expanded');
  get('search-toggle').setAttribute('aria-expanded', 'false');
}

document.addEventListener('click', (event) => {
  const button = event.target.closest('button');
  if (!button) return;
  const { view, order, lens, stat, player, approach, focus, external } = button.dataset;
  if (view) {
    if (view === 'standings') state.landscapeOrigin = state.view;
    if (view === 'compare' && button.closest('nav')) {
      state.parent = 'today';
      get('pair-form').reset();
      updatePair();
    }
    chooseView(view);
  } else if (order) {
    state.order = order;
    renderWaivers();
  } else if (lens) {
    state.lens = lens;
    renderShortlist();
  } else if (stat) {
    state.category = stat;
    renderStandings();
    get('standing-values').open = true;
    get('values-title').focus();
  } else if (approach) {
    state.approach = approach;
    pressed('[data-approach]', 'approach', approach);
  } else if (focus) {
    if (state.focus.has(focus)) state.focus.delete(focus);
    else state.focus.add(focus);
    document.querySelectorAll('[data-focus]').forEach((control) => {
      control.setAttribute('aria-pressed', String(state.focus.has(control.dataset.focus)));
    });
    renderWaivers();
  } else if (player) openPlayer(player);
  else if (external) {
    get('more').open = false;
    get('demo-message').hidden = false;
    get('demo-message').textContent = external + ' opens its existing workspace in the app.';
    get('demo-message').scrollIntoView({ block: 'nearest' });
  }
});

get('more').addEventListener('keydown', (event) => {
  if (event.key === 'Escape') {
    get('more').open = false;
    get('more').querySelector('summary').focus();
  }
});
get('search-toggle').addEventListener('click', () => {
  const expanded = get('player-search').classList.toggle('expanded');
  get('search-toggle').setAttribute('aria-expanded', String(expanded));
  if (expanded) get('player-query').focus();
});
get('player-query').addEventListener('keydown', (event) => {
  if (event.key === 'Escape' && get('player-search').classList.contains('expanded')) {
    closeSearch();
    get('search-toggle').focus();
  }
});
get('player-search').addEventListener('submit', (event) => {
  event.preventDefault();
  const query = get('player-query').value.trim();
  if (!query) return;
  get('search-heading').textContent = 'Saved matches for ' + query;
  get('search-results').innerHTML = Object.entries(players)
    .filter(([, player]) => player.name.toLowerCase().includes(query.toLowerCase()))
    .map(([key, player]) => '<li><button class="quiet" data-player="' + key + '">' + player.name + '</button></li>')
    .join('') || '<li>No saved players match.</li>';
  closeSearch();
  chooseView('search');
});
get('rank-focused').addEventListener('click', () => {
  state.order = 'fit';
  chooseView('waivers');
});
get('player-compare').addEventListener('click', () => openPair(state.key));
get('show-targets').addEventListener('click', () => {
  state.expanded = !state.expanded;
  renderWaivers();
});
get('waiver-filter').addEventListener('input', renderWaivers);
get('actuals').addEventListener('change', renderWaivers);
get('demo-state').addEventListener('change', renderEvidence);

document.querySelectorAll('[data-start]').forEach((select) => {
  for (let count = 0; count <= 7; count++) select.add(new Option(count, count, count === 3, count === 3));
});
get('pair-form').addEventListener('change', updatePair);
get('pair-form').addEventListener('submit', (event) => {
  event.preventDefault();
  const pickup = get('pickup').value;
  const drop = get('drop').value;
  const weekly = get('pair-horizon').value === 'week';
  const pickupStarts = weekly ? Number(get('pickup-starts').value) : 1;
  const keepStarts = weekly ? Number(get('keep-starts').value) : 1;
  const addRates = { 'Morgan Ellis': [1.6, 1.6], 'Casey Reed': [.2, 1.6], 'Drew Wells': [.8, 1.6], 'Micah Bell': [.9, 1.6] };
  const keepRates = { 'Riley Moss': [.2, 2.4], 'Devon Stone': [2.3, 1.5], 'Avery Lane': [.85, 1.4], 'Naz Reid (synthetic)': [2, 4], 'Synthetic guard': [1, 8] };
  const added = addRates[pickup];
  const kept = keepRates[drop];
  const change = added.map((rate, index) => (rate * pickupStarts - kept[index] * keepStarts).toFixed(1));
  const signed = (number) => Number(number) > 0 ? '+' + number : number;
  const threatensAst = weekly && Number(change[1]) <= -categoryGaps.find(({ code }) => code === 'AST').lead;
  get('pair-verdict').textContent = threatensAst ? 'Hold · assists lead at risk'
    : Number(change[0]) > 0 ? 'Gain blocks under these assumptions' : 'Hold under these assumptions';
  get('pair-effects').textContent = pickup + ' for ' + drop + ' · ' + signed(change[0]) + ' BLK · ' + signed(change[1]) + ' AST ' + (weekly ? 'over seven days' : 'per played game');
  get('pair-details').textContent = 'BLK ' + signed(change[0]) + ' · AST ' + signed(change[1]) + (threatensAst ? ' · This reaches the team below in assists.' : '. Other categories are outside this synthetic example.');
  showResult('pair-result');
});
get('trade-form').addEventListener('change', updateTrade);
get('trade-form').addEventListener('submit', (event) => {
  event.preventDefault();
  const sent = get('trade-send').value;
  const received = get('trade-receive').value;
  get('trade-summary').textContent = sent + ' for ' + received + ' · labeled example of both team results.';
  const defaultExample = sent === 'Naz Reid (synthetic)' && received === 'OG Anunoby (synthetic)' &&
    [...get('trade-form').querySelectorAll('[data-start]')].every((select) => select.value === '3');
  const sides = defaultExample
    ? [["Synthetic River City", "+2.4 STL · −3 AST", "−0.09 pp FG% · +0.20 pp FT% · −3 PTS · −3 AST · −9 REB · −0.3 3PM · +2.4 STL · −3 BLK"], ["Synthetic Club 1", "−2.4 STL · +3 AST", "+0.02 pp FG% · −0.01 pp FT% · +3 PTS · +3 AST · +9 REB · +0.3 3PM · −2.4 STL · +3 BLK"]]
    : [['Synthetic River City', 'Synthetic result unavailable for this selection.', ''], ['Synthetic Club 1', 'Synthetic result unavailable for this selection.', '']];
  get('trade-teams').innerHTML = sides.map(([team, signal, exact]) => '<div><h3>' + team + '</h3><p class="effects">' + signal + '</p>' +
    (exact ? '<details><summary>All category changes</summary><p>' + exact + '</p></details>' : '') + '</div>').join('');
  showResult('trade-result');
});
get('roster-rows').innerHTML = roster.map((key) => {
  const player = players[key];
  return '<tr><th scope="row"><button class="quiet" data-player="' + key + '">' + player.name +
    '</button></th><td>' + player.positions + '</td><td' +
    (player.status === 'Active' ? '' : ' class="status-risk"') + '>' + player.status + '</td></tr>';
}).join('');
renderTodayCharts();
chooseView('today', { focus: false });
