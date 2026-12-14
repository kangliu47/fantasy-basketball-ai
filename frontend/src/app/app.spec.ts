import { TestBed, ComponentFixture } from '@angular/core/testing';
import { provideHttpClient } from '@angular/common/http';
import { provideHttpClientTesting, HttpTestingController } from '@angular/common/http/testing';
import { By } from '@angular/platform-browser';
import { App } from './app';
import { DraftWorkspace } from './draft/draft-workspace';
import { AuctionOpportunities } from './draft/auction-opportunities';
import { sampleDraft } from './draft/draft.fixture';
import { LeagueSetup } from './league-setup/league-setup';
import { WorkspaceState } from './core/workspace.models';

const empty: WorkspaceState = {
  selection: null,
  connection: 'disconnected',
  operation: { kind: 'idle', status: 'idle', message: 'Ready when you are.' },
  last_sync: null,
  league: null,
};

describe('League workspace', () => {
  let fixture: ComponentFixture<App>;
  let http: HttpTestingController;
  const button = (label: string) =>
    Array.from(
      fixture.nativeElement.querySelectorAll('button') as NodeListOf<HTMLButtonElement>,
    ).find((element) => element.textContent?.includes(label))!;

  const settle = async () => {
    await Promise.resolve();
    fixture.detectChanges();
    for (const request of http.match('/api/sync'))
      request.flush({
        selection: fixture.componentInstance.store.state()?.selection
          ? { league_id: 12345, season: 2027 }
          : null,
        connection: fixture.componentInstance.store.state()?.connection,
        status: 'idle',
        run_id: null,
        started_at: null,
        finished_at: null,
        message: '',
        sources: [],
        league_capture_id: null,
        research_snapshot_id: null,
        projection_captured_at: null,
        workspace_captured_at: null,
      });
    await fixture.whenStable();
    fixture.detectChanges();
  };

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [App],
      providers: [provideHttpClient(), provideHttpClientTesting()],
    }).compileComponents();
    http = TestBed.inject(HttpTestingController);
    fixture = TestBed.createComponent(App);
    fixture.componentInstance.section.set('connection');
    fixture.detectChanges();
    http.expectOne('/api/state').flush(empty);
    await settle();
  });
  afterEach(() => {
    fixture.destroy();
    http.match('/api/draft/live/status'); // Child polling is cancelled when the view closes.
    http.match('/api/draft/opportunities');
    http.verify({ ignoreCancelled: true });
  });

  it('guides an unconfigured user without inventing league data', () => {
    expect(fixture.nativeElement.querySelector('h1').textContent).toContain(
      'Build a shortlist you can use.',
    );
    expect(button('Data & connection')).toBeTruthy();
    expect(fixture.nativeElement.textContent).toContain('Save your league details');
  });

  it('opens the Mac-only phone workspace from More for a configured league', async () => {
    expect(fixture.nativeElement.querySelector('a[data-phone-workspace]')).toBeNull();
    void fixture.componentInstance.store.load();
    http.expectOne('/api/state').flush({ ...empty, selection: { league_id: 12345, season: 2027 } });
    await settle();
    const menu = fixture.nativeElement.querySelector('details.more-menu') as HTMLDetailsElement;
    menu.open = true;
    const phone = menu.querySelector<HTMLAnchorElement>('a[data-phone-workspace]');
    expect(phone?.textContent?.trim()).toBe('Phone view');
    expect(phone?.getAttribute('href')).toBe('http://127.0.0.1:8798/');
    expect(phone?.getAttribute('data-phone-workspace')).toBe('1');
    expect(phone?.target).toBe('_blank');
    expect(phone?.relList.contains('noreferrer')).toBe(true);
  });

  it('validates and saves league details through the HTTP interface', async () => {
    const setup = fixture.debugElement.query(By.directive(LeagueSetup))
      .componentInstance as LeagueSetup;
    setup.form.setValue({ league_id: 12345, season: 2026 });
    fixture.detectChanges();
    const form = fixture.nativeElement.querySelector('form') as HTMLFormElement;
    form.dispatchEvent(new Event('submit', { bubbles: true, cancelable: true }));
    const request = http.expectOne('/api/settings');
    expect(request.request.method).toBe('PUT');
    expect(request.request.headers.get('X-Fantasy-Client')).toBe('local-ui');
    expect(request.request.body).toEqual({ league_id: 12345, season: 2026 });
    request.flush({ ...empty, selection: { league_id: 12345, season: 2026 } });
    await settle();
    expect(button('Data & connection')).toBeTruthy();
  });

  it('shows login progress and supports cancellation', async () => {
    void fixture.componentInstance.store.load();
    const configured = { ...empty, selection: { league_id: 12345, season: 2026 } };
    http.expectOne('/api/state').flush(configured);
    await settle();
    void fixture.componentInstance.sync.start();
    http.expectOne('/api/auth/connect').flush({
      ...configured,
      operation: {
        kind: 'login',
        status: 'running',
        message: 'Finish signing in in the ESPN window.',
      },
    });
    await settle();
    expect(button('Cancel sign-in')).toBeTruthy();
    expect(button('Data & connection')).toBeTruthy();
    button('Cancel sign-in').click();
    http.expectOne('/api/auth/cancel').flush({
      ...configured,
      operation: { kind: 'login', status: 'cancelled', message: 'Sign-in cancelled.' },
    });
    await settle();
    expect(fixture.nativeElement.textContent).toContain('Sign-in cancelled');
    expect(button('Data & connection')).toBeTruthy();
  });

  it('opens the analytics profile instead of mounting roster and archive tools', async () => {
    void fixture.componentInstance.store.load();
    http.expectOne('/api/state').flush({
      ...empty,
      selection: { league_id: 12345, season: 2026 },
      connection: 'connected',
      last_sync: '2026-09-03T12:00:00Z',
      league: {
        name: 'Synthetic League',
        season: 2026,
        scoring_format: 'ROTO',
        category_count: 8,
        team_count: 1,
        rostered_player_count: 1,
        teams: [
          {
            id: 'team:1',
            name: 'Example North',
            abbreviation: 'NTH',
            roster: [{ id: 'player:1', name: 'Example Player' }],
          },
        ],
      },
    });
    fixture.componentInstance.section.set('profile');
    await settle();
    http
      .expectOne('/api/archive/managers')
      .flush({ managers: [], assignments: [], my_manager_id: null });
    http
      .expectOne('/api/archive/catalog')
      .flush({ candidates: [], imported_seasons: [], job: null });
    await settle();
    http.expectNone('/api/archive/category-allocation');
    await settle();
    expect(fixture.nativeElement.querySelector('h1').textContent.trim()).toBe('Synthetic League');
    expect(button('Data & connection')).toBeTruthy();
    expect(fixture.nativeElement.textContent).toContain('My profile');
    expect(fixture.nativeElement.textContent).toContain('one reviewed manager link');
    expect(fixture.nativeElement.textContent).not.toContain('Example Player');
    expect(fixture.nativeElement.textContent).not.toContain('Data coverage & imports');
  });

  it('keeps the draft board and unsaved notes while opening supporting history', async () => {
    void fixture.componentInstance.store.load();
    http.expectOne('/api/state').flush({ ...empty, selection: { league_id: 12345, season: 2026 } });
    fixture.componentInstance.openDraft('prepare');
    await settle();
    http.expectOne('/api/draft').flush(sampleDraft());
    await settle();
    http.expectNone('/api/archive/managers');
    const draft = fixture.debugElement.query(By.directive(DraftWorkspace))
      .componentInstance as DraftWorkspace;
    draft.targetForm.controls.note.setValue('Keep my unfinished draft reason');
    draft.targetForm.markAsDirty();
    button('History').click();
    await settle();
    http
      .expectOne('/api/archive/managers')
      .flush({ managers: [], assignments: [], my_manager_id: null });
    http
      .expectOne('/api/archive/catalog')
      .flush({ candidates: [], imported_seasons: [], job: null });
    await settle();
    button('Draft').click();
    await settle();
    expect(fixture.debugElement.query(By.directive(DraftWorkspace)).componentInstance).toBe(draft);
    expect(draft.targetForm.controls.note.value).toBe('Keep my unfinished draft reason');
    http.expectNone('/api/draft');
  });

  it('separates live-season entry without loading history and preserves unfinished draft notes', async () => {
    void fixture.componentInstance.store.load();
    http.expectOne('/api/state').flush({ ...empty, selection: { league_id: 12345, season: 2026 } });
    fixture.componentInstance.openDraft('prepare');
    await settle();
    http.expectOne('/api/draft').flush(sampleDraft());
    await settle();
    const draft = fixture.debugElement.query(By.directive(DraftWorkspace))
      .componentInstance as DraftWorkspace;
    draft.targetForm.controls.note.setValue('Still comparing two draft targets');
    draft.targetForm.markAsDirty();
    (fixture.nativeElement.querySelector('.brand-home') as HTMLButtonElement).click();
    await settle();
    expect(fixture.nativeElement.querySelector('h1').textContent).toContain('Today');
    expect(fixture.nativeElement.querySelector('app-draft-workspace').hidden).toBe(true);
    http
      .expectOne((request) => request.url === '/api/season')
      .flush({
        season: 2027,
        league_id: 12345,
        connection: 'disconnected',
        operation: { kind: 'idle', status: 'idle', message: '' },
        capture: null,
        preferences: { revision: 0, team_id: null, automatic_daily: true },
        standings: [],
        trend: [],
        missed_dates: [],
        watches: [],
        watch_revision: 0,
        projection_captured_at: null,
        signature: '',
        forecast_message: '',
      });
    await settle();
    expect(fixture.nativeElement.textContent).toContain('No saved live-season observation yet');
    expect(
      fixture.nativeElement.querySelector('nav[aria-label="Daily decisions"] [aria-current="page"]')
        .textContent,
    ).toContain('Today');
    http.expectNone('/api/archive/managers');
    http.expectNone('/api/archive/catalog');
    button('Draft').click();
    await settle();
    expect(fixture.debugElement.query(By.directive(DraftWorkspace)).componentInstance).toBe(draft);
    expect(draft.targetForm.controls.note.value).toBe('Still comparing two draft targets');
    expect(draft.targetForm.dirty).toBe(true);
    http.expectNone('/api/draft');
  });

  it('remembers the auction subtab through global connection and workspace navigation', async () => {
    void fixture.componentInstance.store.load();
    http.expectOne('/api/state').flush({ ...empty, selection: { league_id: 12345, season: 2026 } });
    fixture.componentInstance.openDraft('auction');
    await settle();
    await new Promise((resolve) => setTimeout(resolve, 10));
    http
      .expectOne('/api/draft/opportunities')
      .flush({ status: 'needs_setup', message: 'Synthetic setup', signature: '', rows: [] });
    await settle();
    const overview = fixture.debugElement.query(
      By.directive(AuctionOpportunities),
    ).componentInstance;
    fixture.componentInstance.openConnection();
    await settle();
    expect(fixture.componentInstance.activeWorkspace()).toBe('draft');
    expect(
      fixture.nativeElement.querySelector('app-auction-opportunities').parentElement.hidden,
    ).toBe(false);
    fixture.componentInstance.sync.close();
    await settle();
    expect(fixture.componentInstance.activeSection()).toBe('auction');
    expect(
      fixture.nativeElement.querySelector('nav[aria-label="Auction prep"] [aria-current="page"]')
        .textContent,
    ).toContain('Auction companion');
    (fixture.nativeElement.querySelector('.brand-home') as HTMLButtonElement).click();
    await settle();
    button('Draft').click();
    await settle();
    expect(fixture.componentInstance.activeSection()).toBe('auction');
    expect(fixture.debugElement.query(By.directive(AuctionOpportunities)).componentInstance).toBe(
      overview,
    );
    http.expectNone('/api/draft');
  });

  it('shows a recoverable API failure', async () => {
    void fixture.componentInstance.store.load();
    http
      .expectOne('/api/state')
      .flush(
        { message: 'Unlock Keychain and try again.' },
        { status: 400, statusText: 'Bad Request' },
      );
    await settle();
    expect(fixture.nativeElement.querySelector('[role="alert"]').textContent).toContain(
      'Unlock Keychain',
    );
    expect(button('Retry')).toBeTruthy();
  });
});
