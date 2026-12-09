const get = (id) => document.getElementById(id);

const players = {
  ellis: { name: 'Morgan Ellis', positions: 'SF / PF', status: 'On waivers', market: '+2.4 pp', fit: '+4.2 BLK · −2.1 AST' },
  reed: { name: 'Jordan Reed', positions: 'PG / SG', status: 'Free agent', market: '+1.7 pp', fit: '+3.6 AST · −0.8 REB' },
  wells: { name: 'Cameron Wells', positions: 'SF', status: 'Free agent', market: '+1.1 pp', fit: '+2.4 STL · −0.6 BLK' },
  lane: { name: 'Harper Lane', positions: 'SG / SF', status: 'Free agent', market: '+0.9 pp', fit: '+1.5 STL · −1.0 AST' },
  moss: { name: 'Riley Moss', positions: 'PF / C', status: 'Active' },
  stone: { name: 'Devon Stone', positions: 'SF / PF', status: 'Out' },
  rivera: { name: 'Casey Rivera', positions: 'PG / SG', status: 'Day-to-day' },
  quinn: { name: 'Jordan Quinn', positions: 'SG / SF', status: 'Active' },
  rogers: { name: 'Reese Rogers', positions: 'C', status: 'Active' },
};
const roster = ['moss', 'stone', 'rivera', 'quinn', 'rogers'];
const views = {
  today: 'Today', roster: 'My roster', waivers: 'Waivers', shortlist: 'Waiver alternatives',
  trade: 'Compare a trade', compare: 'Compare moves', standings: 'League standings',
  player: 'Player evidence', search: 'Player search', connection: 'Data & connection',
};
const nearbyTeams = [
  { name: 'River City', points: 65, ranks: [3, 4, 2, 5, 7, 4], values: [165, 415, 771, 1492, '80.3%', '48.8%'] },
  { name: 'East Court', points: 60, ranks: [5, 7, 3, 2, 4, 7], values: [148, 400, 742, 1581, '82.1%', '47.6%'] },
  { name: 'North Loop Owls', points: 58.5, ranks: [6, 8, 4, 3, 5, 9], values: [147, 397, 731, 1508, '81.2%', '47.1%'], mine: true },
  { name: 'Uptown', points: 54, ranks: [7, 9, 5, 4, 9, 11], values: [144, 387, 729, 1502, '77.8%', '46.5%'] },
  { name: 'Southside', points: 51.5, ranks: [10, 6, 9, 8, 3, 6], values: [136, 412, 690, 1386, '82.7%', '47.9%'] },
];
const stats = ['BLK', 'STL', 'AST', 'REB', 'FT%', 'FG%'];
const lensOrder = { overall: ['ellis', 'reed', 'wells'], defense: ['ellis', 'wells'], assists: ['reed', 'ellis'], injury: ['wells'] };
const state = { view: 'today', parent: 'today', landscapeOrigin: 'today', lens: 'overall', order: 'trending', category: 'BLK', approach: 'Balanced', focus: new Set(), key: 'ellis', expanded: false };
const pressed = (selector, key, value) => {
  document.querySelectorAll(selector).forEach((item) => item.setAttribute('aria-pressed', String(item.dataset[key] === value)));
};
const selectValue = (id, value) => { get(id).value = value; };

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
  const parent = { shortlist: 'today', trade: 'shortlist', standings: state.landscapeOrigin, player: state.parent, compare: state.parent === 'shortlist' ? 'shortlist' : null }[view];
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
  get('today-action').textContent = mode === 'stale' ? 'Recheck league data before acting' : 'Consider Ellis for Moss';
  get('today-outlook').textContent = mode === 'stale'
    ? 'Ranked swap suggestions need current ownership evidence.'
    : '+4.2 blocks versus Keep. Cost −2.1 assists. Verify usable starts and claim timing before acting.';
  const todayAction = get('today').querySelector('.primary');
  todayAction.textContent = mode === 'stale' ? 'Data & connection' : 'Review ranked waiver swaps';
  todayAction.dataset.view = mode === 'stale' ? 'connection' : 'shortlist';
  get('evidence').hidden = mode === 'empty' || mode === 'error';
  get('evidence').textContent = 'North Loop League · Dec 8, 7:40 PM ET · ' + (mode === 'stale' ? 'Saved evidence is stale' : 'Saved offline · Partial player pool');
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
  const keys = fit ? ['ellis', 'wells', 'reed', 'lane'] : ['ellis', 'reed', 'wells', 'lane'];
  const matching = keys.filter((key) => players[key].name.toLowerCase().includes(entered));
  get('show-targets').hidden = matching.length <= 3;
  get('show-targets').textContent = state.expanded ? 'Show shortlist' : 'All targets';
  get('waiver-players').innerHTML = matching.slice(0, state.expanded ? 4 : 3).map((key) => {
    const player = players[key];
    return '<li><div><button class="quiet" data-player="' + key + '">' + player.name + '</button><p class="meta">' +
      player.positions + ' · ' + player.status + '</p></div><div class="effects">' +
      (fit ? player.fit : player.market) + '</div></li>';
  }).join('') || '<li>No saved players match.</li>';
}

function renderShortlist() {
  pressed('[data-lens]', 'lens', state.lens);
  get('ranked-players').innerHTML = lensOrder[state.lens].map((key) => {
    const player = players[key];
    return '<li><h2>' + player.name + ' for Riley Moss</h2><p class="meta">' + player.positions + ' · ' +
      player.status + '</p><p class="effects"><strong>' + player.fit + '</strong> versus Keep</p>' +
      '<p class="meta">Hold while usable starts or eligibility are unverified.</p>' +
      '<button class="showcase-button" data-pair="' + key + '">Compare this swap</button></li>';
  }).join('');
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

function openPair(key, fromShortlist) {
  state.parent = fromShortlist ? 'shortlist' : state.parent;
  selectValue('pickup', roster.includes(key) ? '' : players[key].name);
  selectValue('drop', roster.includes(key) ? players[key].name : fromShortlist ? players.moss.name : '');
  selectValue('pair-horizon', fromShortlist ? 'week' : 'game');
  selectValue('pickup-starts', '3');
  selectValue('keep-starts', '3');
  updatePair();
  chooseView('compare');
  if (fromShortlist) get('pair-form').requestSubmit();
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
  const { view, order, lens, stat, player, pair, approach, focus, external } = button.dataset;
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
  else if (pair) openPair(pair, true);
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
get('player-compare').addEventListener('click', () => openPair(state.key, false));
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
  const addRates = { 'Morgan Ellis': [1.6, .9], 'Jordan Reed': [1, 2.8], 'Cameron Wells': [.9, 1.4] };
  const keepRates = { 'Riley Moss': [.2, 1.6], 'Devon Stone': [2.3, 2] };
  const added = addRates[pickup] || [1.2, 1.3];
  const kept = keepRates[drop] || [.5, 1.7];
  const change = added.map((rate, index) => (rate * pickupStarts - kept[index] * keepStarts).toFixed(1));
  const signed = (number) => Number(number) > 0 ? '+' + number : number;
  get('pair-verdict').textContent = Number(change[0]) > 0 ? 'Gain blocks under these assumptions' : 'Hold under these assumptions';
  get('pair-effects').textContent = pickup + ' for ' + drop + ' · ' + signed(change[0]) + ' BLK · ' + signed(change[1]) + ' AST ' + (weekly ? 'over seven days' : 'per played game');
  get('pair-details').textContent = 'BLK ' + signed(change[0]) + ' · AST ' + signed(change[1]) + '. Other categories are outside this synthetic example.';
  showResult('pair-result');
});
get('trade-form').addEventListener('change', updateTrade);
get('trade-form').addEventListener('submit', (event) => {
  event.preventDefault();
  const sent = get('trade-send').value;
  const received = get('trade-receive').value;
  get('trade-summary').textContent = sent + ' for ' + received + ' · labeled example of both team results.';
  const defaultExample = sent === 'Riley Moss' && received === 'Avery Park' &&
    [...get('trade-form').querySelectorAll('[data-start]')].every((select) => select.value === '3');
  const sides = defaultExample
    ? [['North Loop Owls', '+2.7 STL · −3.3 AST', 'Steals +2.7 · Assists −3.3'], ['East Court', '+3.3 AST · −2.7 STL', 'Assists +3.3 · Steals −2.7']]
    : [['North Loop Owls', 'Synthetic result unavailable for this selection.', ''], ['East Court', 'Synthetic result unavailable for this selection.', '']];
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
chooseView('today', { focus: false });
