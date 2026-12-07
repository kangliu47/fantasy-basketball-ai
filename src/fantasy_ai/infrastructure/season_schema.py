"""Live-season observations, research evidence and dated morning briefs."""

SEASON_SCHEMA = """
CREATE TABLE IF NOT EXISTS season_observations (
    observation_id VARCHAR PRIMARY KEY, league_id BIGINT NOT NULL,
    season INTEGER NOT NULL, captured_at TIMESTAMPTZ NOT NULL, document VARCHAR NOT NULL
);
CREATE TABLE IF NOT EXISTS season_preferences (
    league_id BIGINT NOT NULL, season INTEGER NOT NULL, revision INTEGER NOT NULL,
    document VARCHAR NOT NULL, PRIMARY KEY (league_id, season, revision)
);
CREATE TABLE IF NOT EXISTS season_watches (
    league_id BIGINT NOT NULL, season INTEGER NOT NULL, revision INTEGER NOT NULL,
    document VARCHAR NOT NULL, PRIMARY KEY (league_id, season, revision)
);
CREATE TABLE IF NOT EXISTS season_attempts (
    attempt_id VARCHAR PRIMARY KEY, league_id BIGINT NOT NULL, season INTEGER NOT NULL,
    attempted_at TIMESTAMPTZ NOT NULL, status VARCHAR NOT NULL
);
CREATE TABLE IF NOT EXISTS season_morning_briefs (
    league_id BIGINT NOT NULL, season INTEGER NOT NULL, team_id VARCHAR NOT NULL,
    brief_date DATE NOT NULL, document VARCHAR NOT NULL,
    PRIMARY KEY (league_id, season, team_id, brief_date)
);
CREATE TABLE IF NOT EXISTS injury_observations (
    observation_id VARCHAR PRIMARY KEY, season INTEGER NOT NULL,
    captured_at TIMESTAMPTZ NOT NULL, document VARCHAR NOT NULL
);
CREATE TABLE IF NOT EXISTS injury_reviews (
    league_id BIGINT NOT NULL, season INTEGER NOT NULL, team_id VARCHAR NOT NULL,
    revision INTEGER NOT NULL, document VARCHAR NOT NULL,
    PRIMARY KEY (league_id, season, team_id, revision)
);
"""

# Additive, lazily installed extension. Version 11 readers can still use the original tables.
DAILY_STANDINGS_SCHEMA = """
CREATE TABLE IF NOT EXISTS season_daily_state (
    league_id BIGINT NOT NULL, season INTEGER NOT NULL,
    first_date DATE NOT NULL, last_attempt_at TIMESTAMPTZ,
    PRIMARY KEY (league_id, season)
);
CREATE TABLE IF NOT EXISTS season_daily_standings (
    league_id BIGINT NOT NULL, season INTEGER NOT NULL,
    snapshot_date DATE NOT NULL, document VARCHAR NOT NULL,
    PRIMARY KEY (league_id, season, snapshot_date)
);
"""
