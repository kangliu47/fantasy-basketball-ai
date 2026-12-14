const views = Array.from(document.querySelectorAll('[data-view]'))
const navLinks = Array.from(document.querySelectorAll('nav a'))
const stateControl = document.querySelector('#review-state')
const retry = document.querySelector('#retry-preview')

const decisions = {
  hold: {
    title: 'Hold on waivers',
    reason: 'A player is out. The saved check found no worthwhile add/drop.',
    evidence: 'Ellis Monroe was reported out. His PF/C eligibility is saved. Today’s lineup slot, player lock and usable starts are unverified.',
    move: 'The checked pairs did not improve the overall fit against Keep in this example.',
  },
  pair: {
    title: 'Review Avery Cole for Jordan Vale',
    reason: 'Cole helps the steals chase. Dropping Vale costs threes.',
    evidence: 'Add Avery Cole, a saved free agent. Drop candidate Jordan Vale passed the saved review. Ellis Monroe’s injury prompted the check.',
    move: 'Keep until you verify lineup room and usable starts. Eligibility and injury designation do not establish either.',
  },
  stale: {
    title: 'Recheck before making a move',
    reason: 'The saved player pool is stale. A swap verdict is unavailable.',
    evidence: 'The standings still show the last saved gaps. Current free agents, ownership and waiver timing need a new check.',
    move: 'Check Data & connection on the Mac before reviewing swaps.',
  },
}

const unavailable = {
  empty: {
    title: 'Waiting for a saved league check',
    note: 'Open Data & connection on the Mac and save a league check to see gaps and roster decisions.',
  },
  error: {
    title: 'Saved league data couldn’t load',
    note: 'Retry the saved read when the Mac app is available.',
  },
}

function selectView(moveFocus) {
  const requested = location.hash.slice(1)
  if (requested === 'main') return
  const current = views.find(view => view.dataset.view === requested) || views[0]
  for (const view of views) view.hidden = view !== current
  for (const link of navLinks) {
    if (link.hash === '#' + current.dataset.view) link.setAttribute('aria-current', 'page')
    else link.removeAttribute('aria-current')
  }
  if (moveFocus) {
    current.querySelector('h1').focus({ preventScroll: true })
    window.scrollTo(0, 0)
  }
}

function selectEvidence() {
  const evidence = stateControl.value
  const missing = unavailable[evidence]
  const decision = decisions[evidence]
  for (const element of document.querySelectorAll('[data-missing]')) element.hidden = !missing
  for (const element of document.querySelectorAll('[data-saved]')) element.hidden = !!missing
  document.querySelector('.decision-list').hidden = !!missing
  retry.hidden = evidence !== 'error'
  if (missing) {
    document.querySelector('[data-status]').textContent = missing.title
    for (const note of document.querySelectorAll('[data-state-note]')) note.textContent = missing.note
  }
  if (decision) {
    document.querySelector('[data-verdict]').textContent = decision.title
    document.querySelector('[data-reason]').textContent = decision.reason
    document.querySelector('[data-evidence]').textContent = decision.evidence
    document.querySelector('[data-move]').textContent = decision.move
  }
}

window.addEventListener('hashchange', () => selectView(true))
stateControl.addEventListener('change', selectEvidence)
retry.addEventListener('click', () => {
  stateControl.value = 'hold'
  selectEvidence()
  document.querySelector('.primary').focus()
})
selectView(false)
selectEvidence()
