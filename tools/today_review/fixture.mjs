// All people, teams, stats and timestamps in this fixture are invented.
const hour = 3_600_000;
const leagueId = 12345;
const season = 2027;
const teamId = "demo-home";
const opponentId = "demo-opponent";
const guardId = "demo-guard";
const forwardId = "demo-forward";
const idle = { kind: "idle", status: "idle", message: "" };
const categories = ["PTS", "REB", "AST", "STL", "BLK", "3PM", "FG%", "FT%"].map(
  (code) => ({
    code,
    weight: 1,
    supported: true,
    higher_is_better: true,
    numerator: { "FG%": "FGM", "FT%": "FTM" }[code] ?? null,
    denominator: { "FG%": "FGA", "FT%": "FTA" }[code] ?? null,
  }),
);
const forwardStats = {
  PTS: 11,
  REB: 5,
  AST: 3,
  STL: 1,
  BLK: 0.8,
  "3PM": 1,
  FGM: 4,
  FGA: 8,
  FTM: 2,
  FTA: 2.4,
};
const guardStats = { ...forwardStats, PTS: 10.5, STL: 2.4 };
const homeTotals = {
  PTS: 1324,
  REB: 451,
  AST: 302,
  STL: 83,
  BLK: 48,
  "3PM": 96,
  FGM: 470,
  FGA: 1000,
  FTM: 223,
  FTA: 274,
};
const opponentTotals = {
  ...homeTotals,
  PTS: 1314,
  REB: 460,
  AST: 298,
  STL: 89,
  BLK: 54,
  "3PM": 93,
  FGM: 469,
  FTM: 225,
};
const teams = [
  {
    id: teamId,
    name: "Harbor Five",
    values: homeTotals,
    category_points: {},
    roster: [forwardId],
    faab_remaining: null,
  },
  {
    id: opponentId,
    name: "Summit Five",
    values: opponentTotals,
    category_points: {},
    roster: ["demo-center"],
    faab_remaining: null,
  },
];
const standings = categories.map(({ code, numerator, denominator }) => {
  const value = numerator
    ? homeTotals[numerator] / homeTotals[denominator]
    : homeTotals[code];
  const rival = numerator
    ? opponentTotals[numerator] / opponentTotals[denominator]
    : opponentTotals[code];
  const gap = rival - value;
  return {
    category: code,
    value,
    rank: gap > 0 ? 2 : 1,
    points: gap > 0 ? 1 : 2,
    gap_up: gap > 0 ? gap : null,
    buffer_down: gap < 0 ? -gap : null,
    reconciled: null,
  };
});

export function responseFor(path, query, mode, asOf) {
  const at = new Date(
    asOf - (mode === "stale" ? 2 * hour : 5_000),
  ).toISOString();
  const earlier = new Date(asOf - 7 * 24 * hour).toISOString();
  const processing = new Date(asOf + 10 * hour).toISOString();
  const leagueName = "Synthetic Roto League";
  const selection = { league_id: leagueId, season };
  const connection = mode === "stale" ? "disconnected" : "connected";
  const signature = `demo-${mode}-${asOf}`;
  const players = [
    {
      id: guardId,
      name: "Jordan Vale",
      team_id: null,
      status: "ACTIVE",
      availability: "waiver",
      waiver_clear_at: processing,
      positions: ["SG"],
      per_game: guardStats,
    },
    {
      id: forwardId,
      name: "Cameron Reed",
      team_id: teamId,
      status: "IR",
      availability: "rostered",
      waiver_clear_at: null,
      positions: ["SF", "PF"],
      per_game: forwardStats,
    },
    {
      id: "demo-center",
      name: "Taylor North",
      team_id: opponentId,
      status: "ACTIVE",
      availability: "rostered",
      waiver_clear_at: null,
      positions: ["C"],
      per_game: forwardStats,
    },
  ];
  const capture =
    mode === "empty"
      ? null
      : {
          ...selection,
          id: "demo-capture",
          league_name: leagueName,
          captured_at: at,
          pool_captured_at: at,
          recent_captured_at: at,
          scoring_period: 75,
          scoring_format: "ROTO",
          categories,
          teams,
          players,
          pool_complete: false,
          messages: [],
          recent_error: null,
          pool_error: null,
          waiver: {
            faab: null,
            budget: null,
            minimum_bid: null,
            acquisition_limit: null,
            waiver_hours: null,
            lineup_lock: null,
          },
        };
  const evidence = {
    version: "synthetic",
    basis: query.get("basis") || "recent",
    days: Number(query.get("days")) || 7,
    source_captured_at: at,
    recent_captured_at: at,
    actual_start: earlier.slice(0, 10),
    actual_end: at.slice(0, 10),
    message: "Synthetic stats",
    players: players.map((player) => ({
      player_id: player.id,
      games: 4,
      minutes: 23,
      actual_per_game: player.per_game,
    })),
  };
  const coordinates = categories.map(({ code }) => {
    const delta = { STL: 1.4, PTS: -0.5 }[code] ?? 0;
    return {
      category: code,
      delta,
      delta_makes: 0,
      delta_attempts: 0,
      normalized: delta / 10,
      weighted: delta / 10,
    };
  });
  const target = {
    player_id: guardId,
    rank: 1,
    score: 0.09,
    coordinates,
    added: guardStats,
    messages: [],
  };
  const strategy = query.get("strategy");
  const focus = query.getAll("focus");

  switch (path) {
    case "/api/state":
      return {
        selection,
        connection,
        operation: idle,
        last_sync: capture ? at : null,
        league: null,
      };
    case "/api/sync":
      return {
        selection,
        connection,
        status: "idle",
        sources: [],
        league_capture_id: capture?.id ?? null,
        message: "",
      };
    case "/api/season":
      return {
        ...selection,
        connection,
        operation: idle,
        capture,
        preferences: { revision: 0, team_id: teamId, automatic_daily: false },
        standings: capture ? standings : [],
        trend: [],
        missed_dates: [],
        watches: [],
        watch_revision: 0,
        projection_captured_at: null,
        signature,
        forecast_message: "Future ranks unavailable.",
        league_positions: [],
        league_values: capture
          ? { [teamId]: homeTotals, [opponentId]: opponentTotals }
          : {},
      };
    case "/api/season/agent/morning-brief":
      return {
        availability_current: Boolean(capture && mode === "ready"),
        brief:
          capture && mode === "ready"
            ? {
                ...selection,
                observation_id: capture.id,
                team_id: teamId,
                availability_at: at,
                availability_status: "partial",
                game_status: "checked",
                fit_start: evidence.actual_start,
                fit_end: evidence.actual_end,
                pickups: [
                  {
                    player_id: guardId,
                    signal: "new_reason_to_look",
                    next_step: "check_at_clearance",
                    availability: "waiver",
                    current_at: at,
                    waiver_clear_at: processing,
                    games_in_fit_sample: 4,
                    helpful: { category: "STL" },
                    harmful: { category: "PTS" },
                    news: {
                      headline:
                        "Illustrative role change after a starter was ruled out",
                      attribution: "Synthetic report",
                      published_at: at,
                    },
                    role: {
                      before_minutes: 14.8,
                      before_games: 4,
                      after_minutes: 27.5,
                      after_games: 2,
                      report_at: at,
                    },
                  },
                ],
              }
            : null,
      };
    case "/api/season/opportunities/trends":
      return {
        league_signature: signature,
        availability_fresh: mode === "ready",
        opportunities: [],
        played_player_ids: [guardId],
        injury_lead_ids: [],
        market_week: {
          [guardId]: {
            current: 12,
            previous: 4,
            delta_pp: 8,
            previous_at: earlier,
            current_at: at,
          },
        },
      };
    case "/api/season/player-fits":
      return {
        signature,
        captured_at: at,
        projection_captured_at: null,
        pool_complete: false,
        messages: [],
        evidence,
        overview: {
          strategy,
          focus_categories: focus,
          version: "synthetic",
          priorities: [],
          available: [target],
          roster: [{ ...target, player_id: forwardId }],
        },
      };
    case "/api/season/research":
      return {
        signature,
        basis: evidence.basis,
        days: evidence.days,
        category: query.get("category"),
        players: [],
        start: null,
        end: null,
        captured_at: at,
        message: "Synthetic evidence",
      };
    case "/api/season/recommendations":
      if (query.get("horizon") !== "per_game") return undefined;
      return {
        signature,
        evidence,
        pool_complete: false,
        messages: [],
        captured_at: at,
        projection_captured_at: null,
        fit: {
          version: "synthetic",
          drop_id: query.get("drop_id"),
          strategy,
          focus_categories: focus,
          horizon: query.get("horizon"),
          added_starts: 1,
          removed_starts: 1,
          priorities: [],
          players: [target],
          removed: forwardStats,
        },
      };
    case "/api/season/player-news":
      return { saved: null, operation: idle, connection };
    default:
      return undefined;
  }
}
