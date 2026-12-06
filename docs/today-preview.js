'use strict';

const page = document.querySelector('#page');
const queryInput = document.querySelector('#query');
const dataDialog = document.querySelector('#data-dialog');
const moreDialog = document.querySelector('#more-dialog');
const date = 'Sunday, Dec 6, 2026';
const windowLabel = 'Nov 29–Dec 5, 2026 · per played game';
const players = {
  naz: { name: 'Naz Avery', owner: 'My roster', position: 'PF/C' },
  jordan: { name: 'Jordan Reed', owner: 'My roster', position: 'PG' },
  devon: { name: 'Devon Lane', owner: 'My roster', position: 'SF' },
  micah: { name: 'Micah Bell', owner: 'Harbor Owls', position: 'PG/SG' },
  eli: { name: 'Eli Mercer', owner: 'On waivers in saved check', position: 'SG/SF' },
};
const findings = {
  ready: { checked: 'Dec 6, 9:14 a.m. ET', note: 'Partial player-pool coverage', clearance: '<time datetime="2026-12-07T03:00:00-05:00">Mon, Dec 7, 3:00 a.m. ET</time>' },
  quiet: { checked: 'Dec 6, 9:14 a.m. ET', note: 'Partial player-pool coverage', clearance: '<time datetime="2026-12-08T03:00:00-05:00">Tue, Dec 8, 3:00 a.m. ET</time>' },
  partial: { checked: 'Dec 6, 9:14 a.m. ET', note: 'Waiver and game evidence incomplete' },
  stale: { checked: 'Dec 5, 11:50 p.m. ET', note: 'Stale ownership · partial pool' },
  offline: { checked: 'Dec 5, 11:50 p.m. ET', note: 'Offline · check failed · partial pool' },
  empty: { note: 'No saved league evidence' },
};
const sampleStandings = [
  ['Steals', '83', '89', '77'],
  ['Blocks', '48', '51', '42'],
  ['Assists', '302', '315', '298'],
  ['Field goal %', '47.0%', '47.5%', '46.7%'],
  ['Free throw %', '81.4%', '81.8%', '80.3%'],
  ['Three-pointers', '96', '104', '109'],
  ['Points', '1,324', '1,389', '1,302'],
  ['Rebounds', '451', '418', '468'],
];
const tradeLines = [
  ['Assists', '1.8', '5.0', '+3.2', '−3.2'],
  ['Blocks', '1.2', '0.3', '−0.9', '+0.9'],
  ['Steals', '0.6', '1.1', '+0.5', '−0.5'],
  ['FG makes / attempts', '5.2 / 10.0', '4.8 / 11.0', '−0.4 / +1.0', '+0.4 / −1.0'],
  ['FT makes / attempts', '1.9 / 2.5', '2.5 / 2.9', '+0.6 / +0.4', '−0.6 / −0.4'],
  ['Three-pointers', '2.0', '1.4', '−0.6', '+0.6'],
  ['Points', '14.3', '13.5', '−0.8', '+0.8'],
  ['Rebounds', '7.0', '3.8', '−3.2', '+3.2'],
];
const waiverLines = [
  ['Steals', '0.4', '1.8', '+1.4'],
  ['Blocks', '0.2', '0.7', '+0.5'],
  ['Assists', '4.8', '3.1', '−1.7'],
  ['FG makes / attempts', '4.4 / 9.0', '4.6 / 11.0', '+0.2 / +2.0'],
  ['FT makes / attempts', '2.2 / 2.4', '1.9 / 2.3', '−0.3 / −0.1'],
  ['Three-pointers', '1.4', '1.6', '+0.2'],
  ['Points', '12.4', '12.7', '+0.3'],
  ['Rebounds', '2.5', '4.4', '+1.9'],
];
const backLabels = {
  today: 'Today', roster: 'My roster', waivers: 'Waivers', waiver: 'waiver review',
  compare: 'Compare moves', search: 'search', naz: 'Naz Avery', jordan: 'Jordan Reed',
  devon: 'Devon Lane', micah: 'Micah Bell', standings: 'League standings',
};
let state = 'ready';
let comparison;
let previousHash = '';

function activeFinding() { return findings[state]; }
function hasData() { return state !== 'empty'; }
function hasFreshEvidence() { return state === 'ready' || state === 'quiet'; }
function currentPath() {
  const path = location.hash.slice(1).split('/');
  return path.length <= 5 && path.every(part => Object.hasOwn(backLabels, part))
    ? path.join('/') : 'today';
}
function link(path, label, className = 'showcase-button') {
  return `<a class="${className}" href="#${path}">${label}</a>`;
}
function dataButton(label) {
  return `<button class="showcase-button" type="button" data-dialog="data">${label}</button>`;
}
function backLink(path) {
  return link(path, `← Back to ${backLabels[path.split('/')[0]]}`, 'back');
}
function title(name, description = '', back = '') {
  const { checked, note } = activeFinding();
  return `<header class="page-title">
    ${back ? backLink(back) : ''}
    <h1 class="showcase-title" id="view-heading" tabindex="-1">${name}</h1>
    ${description ? `<p>${description}</p>` : ''}
    <p class="status-line">${checked ? `League saved ${checked} · ` : ''}${note}</p>
  </header>`;
}
function rows(entries, className = '') {
  return `<dl class="row-list ${className}">${entries.map(([name, value]) => `
    <div class="data-row"><dt>${name}</dt><dd>${value}</dd></div>`).join('')}</dl>`;
}
function table(caption, columns, entries) {
  return `<div class="scroll" role="region" aria-label="${caption}" tabindex="0"><table>
    <caption class="meta">${caption}</caption>
    <thead><tr>${columns.map(column => `<th scope="col">${column}</th>`).join('')}</tr></thead>
    <tbody>${entries.map(([key, ...values]) => `<tr><th scope="row">${key}</th>${values.map(value => `<td>${value}</td>`).join('')}</tr>`).join('')}</tbody>
  </table></div>`;
}
function noData() {
  return `<section class="showcase-card"><h2>No league evidence yet</h2>
    <p>Save your league and complete a first sync in the local app to see ownership, deadlines and standings.</p>
    ${dataButton('Data &amp; connection')}</section>`;
}
function statusNotice() {
  if (state === 'stale' || state === 'offline') {
    const heading = state === 'offline' ? 'League check failed.' : 'Saved ownership needs a recheck.';
    return `<div class="showcase-banner" role="status"><p><strong>${heading}</strong> Recheck league data before preparing a claim or trade. Saved standings remain visible.</p>${dataButton('Check data status')}</div>`;
  }
  return '';
}
function lineup() {
  return `<div class="support">
    <p><strong>Today’s lineup</strong> · Starting, bench and IR slots unavailable.</p>
    <p class="meta"><strong>Games-cap pace</strong> · Awaiting credited games and verified caps by slot.</p>
  </div>`;
}
function today() {
  const introduction = title('Today', `${date}${hasData() ? ' · Lakeview Comets' : ''}`);
  if (!hasData()) return introduction + noData();
  const { clearance } = activeFinding();
  let action;
  if (state === 'ready') {
    action = `<h2 class="action-title">Review Eli Mercer for steals</h2>
      <p>Nolan Park was reported out Dec 4. Mercer averaged 27.5 minutes in the next two games, up from 14.8 in the prior four.</p>
      <p>Six steals to tie the team ahead. Swapping out Jordan Reed could cost assists.</p>
      <div class="actions">${link('waiver/today', 'Review waiver', 'showcase-button primary')}</div>`;
  } else if (state === 'quiet') {
    action = `<h2 class="action-title">Nothing urgent in checked sources</h2>
      <p>No new pickup or roster status change surfaced. The checked waiver event is scheduled for Tuesday.</p>`;
  } else {
    const partial = state === 'partial';
    action = `<h2 class="action-title">${partial ? 'Waiver evidence is incomplete' : 'Review saved evidence'}</h2>
      <p>${partial ? 'The deadline and recent player sample are unavailable. The saved category standings are still usable.' : 'Today’s waiver and lineup timing need a fresh check.'}</p>
      ${partial ? `<div class="actions">${link('waiver/today', 'Review what is known')}</div>` : ''}`;
  }
  return `${introduction}${statusNotice()}
    <section class="showcase-card action-card" aria-label="Next action">
      <div class="deadline line"><strong>${clearance ? 'Next waiver processing in saved pool' : 'Next deadline unavailable'}</strong>
        <span>${clearance || 'Waiver timing unverified'}</span></div>
      ${action}
    </section>
    <section class="roster-check" aria-labelledby="roster-today">
      <h2 id="roster-today">Roster check</h2>
      ${state === 'ready' ? `<p>${link('devon/today', 'Devon Lane', 'inline-player')} · Questionable at the league check</p>` : ''}
      ${lineup()}
    </section>
    <section class="showcase-card category-card" aria-labelledby="category-title">
      <div class="line"><h2 id="category-title">Category gaps &amp; leads</h2>${link('standings/today', 'League standings', 'text-button')}</div>
      ${rows([
        ['Steals', '<span class="gain">6 to tie</span> the team ahead'],
        ['Blocks', '<span class="gain">3 to tie</span> the team ahead'],
        ['Assists', '<span class="risk">Lead of 4</span> over the team below'],
        ['Field goal %', '<span class="risk">Lead of 0.3 percentage points</span> over the team below'],
      ], 'category-list')}
      <p class="meta">Credited totals at the saved check. Opponent totals can change.</p>
    </section>`;
}
function waiver(back) {
  const heading = title('Eli Mercer', hasData() ? 'SG/SF · Waiver review' : '', back || 'waivers');
  if (!hasData()) return heading + noData();
  const { clearance } = activeFinding();
  const availability = clearance ? `On waivers at the saved check. Processing <strong>${clearance}</strong>.`
    : 'Current claim status and processing time are unverified.';
  return `${heading}${statusNotice()}
    <article class="showcase-card">
      <h2>Why look at Mercer?</h2>
      ${hasFreshEvidence() ? `<p>Nolan Park was reported out Dec 4 at 3:30 p.m. ET. Mercer averaged <strong>27.5 minutes</strong> in two games Dec 4–5, compared with 14.8 in four games Nov 25–Dec 2.</p>
        <p class="meta">The minutes are observed. Continued playing time is a role hypothesis based on two games.</p>`
        : '<p>The recent role and minutes sample needs verification.</p>'}
      ${rows([
        ['Availability', availability],
        ['Claim constraints', 'Processing time is a league event. Review acquisition limits and the actual claim cutoff in ESPN.'],
        ['What our league paid', hasFreshEvidence()
          ? 'Theo Wells · Dec 2, 3:00 a.m. ET · $7 won, $5 and $3 lost. One completed synthetic example.'
          : 'Completed claims and losing offers are unavailable for this check.'],
      ])}
      <div class="subsection">
        <h3>${hasFreshEvidence() ? 'One swap to compare' : 'Swap review needs more evidence'}</h3>
        ${hasFreshEvidence() ? `<p><strong>Add Eli Mercer, drop Jordan Reed</strong> as an option to compare.</p>
          <p>Steals are six from a tie. In the same seven-day sample the swap adds <strong>1.4 steals</strong> and gives up <strong>1.7 assists</strong> per played game. Mercer made 4.6 of 11 field goal attempts versus Reed’s 4.4 of 9.</p>`
          : '<p>Compare only once the incoming and outgoing rates line up on one basis and league availability has been rechecked.</p>'}
        <p class="meta">Bid guidance withheld. Comparable completed claims and current acquisition constraints are needed.</p>
        <div class="actions">${link(`compare/${currentPath()}`, 'Compare with keeping Reed', hasFreshEvidence() ? 'showcase-button primary' : 'showcase-button')}</div>
      </div>
      <details class="subsection"><summary>Waiver evidence &amp; rules</summary>
        <p>${hasFreshEvidence() ? 'The synthetic league shows $37 remaining and a $1 minimum bid. One example cannot establish a market price. The reported absence and minutes describe what has already happened.' : 'Current FAAB, recent play and transaction coverage require a fresh check.'}</p>
      </details>
    </article>`;
}
function waivers() {
  return title('Waivers') + (hasData() ? `${statusNotice()}
    <section class="showcase-card">
      <div class="line"><h2>Trending</h2><a href="my-season-preview.html">Open full Trending preview</a></div>
      <p class="meta">ESPN roster-share change over about seven days · player-pool coverage is partial.</p>
      <div class="list-row">${link('waiver/waivers', 'Eli Mercer', 'text-button')}
      <span>${hasFreshEvidence() ? '+8.1 percentage points · On waivers at check' : 'Trend and ownership need recheck'}</span></div>
      <details class="subsection"><summary>More waiver research</summary>
        <ul><li><a href="my-season-preview.html">Team fit, All targets and Ranking options</a></li>
        <li><a href="injury-opportunities-preview.html">Injury opportunities</a></li></ul>
      </details>
    </section>` : noData());
}
function playerRow(id, origin) {
  const player = players[id];
  const path = id === 'eli' ? 'waiver' : id;
  return `<div class="list-row">${link(`${path}/${origin}`, player.name, 'text-button')}
    <span>${player.position} · ${id === 'eli' && !hasFreshEvidence() ? 'Current availability unverified' : player.owner}</span></div>`;
}
function roster() {
  return title('My roster', hasData() ? 'Lakeview Comets · Saved roster membership' : '') + (hasData() ? `${statusNotice()}
    <section class="showcase-card"><h2>Players in this example</h2>
      ${['naz', 'jordan', 'devon'].map(id => playerRow(id, 'roster')).join('')}
      ${lineup()}
      <details class="subsection"><summary>Review roster fit</summary>
        <p>In the earlier season workflow preview, open <strong>Waiver targets</strong> and look for <strong>Review your roster</strong>.</p>
        <a href="season-workflow-preview.html">Open roster research preview</a>
      </details>
    </section>` : noData());
}
function player(id, back) {
  const data = players[id];
  const heading = title(data.name, hasData() ? `${data.position} · ${data.owner} at the saved check` : '', back || 'search');
  if (!hasData()) return heading + noData();
  const blurbs = {
    naz: 'His recent sample includes 1.2 blocks and 1.8 assists per played game. Keeping him preserves the blocks contribution in the comparison.',
    jordan: 'Reed averaged 4.8 assists and 0.4 steals per played game in the recent sample.',
    devon: 'Dec 6, 8:40 a.m. ET · The saved team update lists Lane as questionable with an ankle issue. Check the pregame update for participation. Lineup assignment is unavailable.',
    micah: 'Bell averaged 5.0 assists and 0.3 blocks per played game in the recent sample.',
  };
  return `${heading}${statusNotice()}
    <section class="showcase-card"><h2>${id === 'naz' ? 'Keep or compare?' : 'Saved player evidence'}</h2>
      <p>${hasFreshEvidence() ? blurbs[id] : 'Current rates and participation need verification.'}</p>
      <p><strong>League Player Rater</strong> · Unavailable from saved league evidence.</p>
      ${id === 'naz' ? `${hasFreshEvidence() ? `<p class="meta">${windowLabel}</p>` : ''}<div class="actions">${link(`compare/${currentPath()}`, 'Compare a move for Naz', 'showcase-button primary')}</div>` : ''}
    </section>`;
}
function search() {
  const query = queryInput.value.trim().toLowerCase();
  const results = Object.keys(players).filter(id => players[id].name.toLowerCase().includes(query));
  return title('Player search') + (hasData() ? `<section class="showcase-card"><h2>${query ? 'Matches in the saved sample' : 'Search by player name'}</h2>
    ${query ? results.map(id => playerRow(id, 'search')).join('') || '<p>No saved players match. Try another name. The saved sample is partial.</p>' : '<p>Try Naz, Mercer or another player name in the search field above.</p>'}</section>` : noData());
}
function standings(back) {
  return title('League standings', hasData() ? 'Credited category totals · Three teams in this example' : '', back || 'today') + (hasData()
    ? `<section class="showcase-card">${table('Current category totals', ['Category', 'Lakeview Comets (my team)', 'Harbor Owls', 'Summit Sparks'], sampleStandings)}
        <p class="meta support">FG% and FT% use credited makes and attempts. The totals describe the saved check.</p></section>` : noData());
}
function makeComparison(back) {
  const origin = back.split('/')[0];
  if (origin === 'waiver') return { mode: 'waiver', outgoing: 'jordan', incoming: 'eli' };
  return { mode: 'trade', outgoing: origin === 'naz' ? 'naz' : '', incoming: '' };
}
function option(value, label, selected) {
  return `<option value="${value}"${selected ? ' selected' : ''}>${label}</option>`;
}
function playerOptions(ids, selected, prompt) {
  return option('', prompt, !selected) + ids.map(id => option(id, players[id].name, id === selected)).join('');
}
function compare(back) {
  const heading = title('Compare moves', '', back);
  if (!hasData()) return heading + noData();
  const { mode, outgoing, incoming } = comparison;
  const trade = mode === 'trade';
  return `${heading}${statusNotice()}
    <section class="showcase-card" aria-labelledby="propose-title">
      <div class="line">
        <h2 id="propose-title">Keep vs proposed swap</h2>
        <label>Move type <select id="move-type">
          ${option('trade', 'Trade', trade)}${option('waiver', 'Waiver swap', !trade)}
        </select></label>
      </div>
      <p class="meta">Compare one incoming and one outgoing played game using the same dated sample.</p>
      <p class="result-baseline"><strong>Keep roster</strong> · Current roster is the baseline (zero change).</p>
      <div class="picker">
        <label>My player going out
          <select id="outgoing">${playerOptions(['naz', 'jordan', 'devon'], outgoing, 'Choose my player')}</select>
        </label>
        <label id="incoming-label"><span>${trade ? 'Harbor Owls player coming in' : 'Waiver player coming in'}</span>
          <select id="incoming">${playerOptions(trade ? ['micah'] : ['eli'], incoming, 'Choose incoming player')}</select>
        </label>
      </div>
      <div id="comparison-result" class="results" aria-live="polite">${comparisonResult()}</div>
      ${advanced()}
    </section>`;
}
function comparisonResult() {
  const { mode, outgoing, incoming } = comparison;
  if (!outgoing || !incoming) return '<p>Select both players to see a proposed swap.</p>';
  if (!hasFreshEvidence()) {
    return '<h3>Swap comparison unavailable</h3><p>Recheck ownership and collect comparable recent games for both players. Category results and bid guidance are withheld.</p><p class="meta">League Player Rater · Unavailable from saved league evidence.</p>';
  }
  if (mode === 'trade' && outgoing === 'naz') {
    return `<h3>Proposed swap · Naz Avery for Micah Bell</h3>
      <p class="meta">Observed sample · ${windowLabel} · five games for Avery, four for Bell.</p>
      <p><strong>League Player Rater</strong> · Unavailable for either player. Team fit below uses saved category context.</p>
      <div class="split">
        <article class="showcase-card">
          <h3>My team gets Bell</h3>
          <p><strong>Team fit</strong> · Adds 3.2 assists per played game to a category with a four-assist lead.</p>
          <p><strong>Cost</strong> · Gives up 0.9 blocks per game while three blocks from a tie above. Bell made 4.8 of 11 field goal attempts versus Avery’s 5.2 of 10.</p>
        </article>
        <article class="showcase-card">
          <h3>Harbor Owls get Avery</h3>
          <p><strong>Team fit</strong> · Adds 0.9 blocks per played game with a three-block lead to protect.</p>
          <p><strong>Cost</strong> · Gives up 3.2 assists per game from a 13-assist lead. Avery made 1.9 of 2.5 free throw attempts versus Bell’s 2.5 of 2.9.</p>
        </article>
      </div>
      <p class="meta support">To judge a trade, verify both teams’ usable starts, cap pace, roster eligibility and the actual trade terms.</p>
      <details class="subsection"><summary>Full player stat lines</summary>
      ${table(windowLabel, ['Category', 'Avery', 'Bell', 'My change', 'Harbor change'], tradeLines)}</details>`;
  }
  if (mode === 'waiver' && outgoing === 'jordan') {
    return `<h3>Proposed swap · Add Mercer, drop Reed</h3>
      <p class="meta">Observed sample · ${windowLabel} · four games for Mercer, four for Reed.</p>
      <p><strong>League Player Rater</strong> · Unavailable for either player.</p>
      <p><strong>Team fit</strong> · +1.4 steals and +0.5 blocks per played game. Six steals and three blocks to tie the next team at the saved totals.</p>
      <p><strong>Cost</strong> · −1.7 assists per played game with a four-assist lead to protect. Mercer made 4.6 of 11 field goal attempts versus Reed’s 4.4 of 9.</p>
      <p class="meta support">Verify claim eligibility, credited starts and roster slots before acting in ESPN. Bid guidance withheld.</p>
      <details class="subsection"><summary>Full player stat lines</summary>
      ${table(windowLabel, ['Category', 'Reed', 'Mercer', 'My change'], waiverLines)}</details>`;
  }
  return '<h3>Comparable rates unavailable for this pair</h3><p>The preview provides one waiver pair and one trade pair. League Player Rater is unavailable.</p>';
}
function advanced() {
  return `<details class="subsection"><summary>Advanced options</summary>
    <p>Sample window · ${windowLabel}. Additional actuals windows, saved projections and manual credited-start scenarios are part of the existing waiver research workflow.</p>
    <p>League-specific Player Rater and automatic trade or lineup projections require verified inputs. Acquisition rules are available with the waiver evidence.</p>
    <p><a href="season-workflow-preview.html">Open existing scenario and constraints preview</a></p>
  </details>`;
}
function routes() {
  return {
    today, roster, waivers, compare, standings, waiver, search,
    naz: back => player('naz', back), jordan: back => player('jordan', back),
    devon: back => player('devon', back), micah: back => player('micah', back),
  };
}
function render(moveFocus = false) {
  const path = currentPath();
  const [view, ...suffix] = path.split('/');
  const back = suffix.join('/');
  if (view === 'compare' && path !== previousHash) comparison = makeComparison(back);
  const primary = { waiver: 'waivers', standings: 'today' };
  const selected = primary[view] || (Object.hasOwn(players, view) ? suffix[0] : view);
  for (const anchor of document.querySelectorAll('[data-tab]')) {
    if (anchor.dataset.tab === selected) anchor.setAttribute('aria-current', 'page');
    else anchor.removeAttribute('aria-current');
  }
  page.innerHTML = routes()[view](back);
  previousHash = path;
  const heading = document.querySelector('#view-heading');
  document.title = `${heading.textContent} · Fantasy Basketball`;
  if (moveFocus) {
    heading.focus({ preventScroll: true });
    window.scrollTo(0, 0);
  }
}
function showSources() {
  const { checked, note } = activeFinding();
  document.querySelector('#source-details').innerHTML = `<p><strong>${note}</strong></p>
    <p>${checked ? `Last saved league check · ${checked}.` : 'First sync and team selection happen in the local app.'}</p>
    <p class="meta">The preview switches between synthetic examples. In the local app, use Data &amp; connection to recheck or reconnect to ESPN.</p>`;
}
function openData() {
  showSources();
  dataDialog.showModal();
}

document.querySelector('#data-button').addEventListener('click', openData);
dataDialog.addEventListener('close', () => {
  if (document.activeElement === document.body) document.querySelector('#data-button').focus();
});
document.querySelector('#more-button').addEventListener('click', () => moreDialog.showModal());
document.querySelector('.skip').addEventListener('click', event => {
  event.preventDefault();
  document.querySelector('#view-heading').focus();
});
document.querySelector('#preview-state').addEventListener('change', event => {
  state = event.target.value;
  showSources();
  render();
});
page.addEventListener('click', event => {
  if (event.target.closest('[data-dialog="data"]')) openData();
});
page.addEventListener('change', event => {
  const { id, value } = event.target;
  if (id === 'move-type') {
    comparison.mode = value;
    comparison.incoming = '';
    const field = document.querySelector('#incoming-label span');
    const select = document.querySelector('#incoming');
    field.textContent = value === 'trade' ? 'Harbor Owls player coming in' : 'Waiver player coming in';
    select.innerHTML = playerOptions(value === 'trade' ? ['micah'] : ['eli'], '', 'Choose incoming player');
  } else if (id === 'outgoing' || id === 'incoming') {
    comparison[id] = value;
  } else {
    return;
  }
  document.querySelector('#comparison-result').innerHTML = comparisonResult();
});
document.querySelector('#player-search').addEventListener('submit', event => {
  event.preventDefault();
  if (location.hash === '#search') render(true);
  else location.hash = 'search';
});
window.addEventListener('hashchange', () => render(true));
render();
