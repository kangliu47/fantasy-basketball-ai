"""Serve compiled Angular with in-memory synthetic saved reads on a separate Mac port."""

import argparse
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import cast
from urllib.parse import parse_qs, urlsplit

import uvicorn
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from starlette.types import Receive, Scope, Send

from fantasy_ai.application.models import LeagueSelection, SessionCredentials
from fantasy_ai.application.season.data_sync import DataSyncService
from fantasy_ai.application.season.injuries import InjuryService
from fantasy_ai.application.season.injury_ports import InjuryHistory, InjuryReader, InjuryRepository
from fantasy_ai.application.season.ports import (
    CaptureHistory,
    SavedSeason,
    SeasonReader,
    SeasonRepository,
)
from fantasy_ai.application.season.service import SeasonService
from fantasy_ai.interfaces.http.api import create_api
from tests.fakes import fake_service
from tests.season.decision_fixture import SELECTION, Mode, fixture

MODES: tuple[Mode, ...] = ("current", "single", "partial", "stale", "empty", "close-lead")


@dataclass(frozen=True)
class PreviewRepository:
    season: SavedSeason
    injuries: InjuryHistory

    def load(self, selection: LeagueSelection, *, history: CaptureHistory = "all") -> SavedSeason:
        assert selection == SELECTION
        return self.season

    def history(self, season: int) -> InjuryHistory:
        assert season == SELECTION.season
        return self.injuries


class UnavailableProvider:
    def read(self, *_: object, **__: object) -> None:
        raise AssertionError("No provider reads in the synthetic preview")


def preview_service(now: datetime, mode: Mode) -> SeasonService:
    saved, injuries = fixture(now, mode)
    repository = PreviewRepository(saved, injuries)
    workspace = fake_service()
    workspace.selection = SELECTION
    workspace.connection = "disconnected" if mode == "stale" else "connected"

    def forbidden() -> SessionCredentials | None:
        raise AssertionError("No credential access in the synthetic preview")

    workspace.credentials.load = forbidden  # type: ignore[method-assign]
    seasons = cast(SeasonRepository, repository)

    class NoProjections:
        def read(self, season: int) -> None:
            return None

    service = SeasonService(
        seasons, cast(SeasonReader, UnavailableProvider()), NoProjections(), workspace
    )
    DataSyncService(service)
    service.injuries = InjuryService(
        cast(InjuryRepository, repository),
        cast(InjuryReader, UnavailableProvider()),
        seasons,
        service,
    )
    return service


class Preview:
    def __init__(self, frontend: Path):
        self.frontend = frontend
        self.index = (frontend / "index.html").read_text()
        self.apps: dict[Mode, FastAPI] = {}
        self.started: datetime | None = None

    def application(self, mode: Mode) -> FastAPI:
        now = datetime.now(UTC)
        if self.started is None or now - self.started > timedelta(minutes=15):
            self.apps.clear()
            self.started = now
        if mode not in self.apps:
            service = preview_service(self.started, mode)
            self.apps[mode] = create_api(service.workspace, self.frontend, season_service=service)
        return self.apps[mode]

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        request = Request(scope, receive)
        if request.method not in {"GET", "HEAD"}:
            await JSONResponse({"message": "Synthetic preview supports saved reads."}, 405)(
                scope, receive, send
            )
            return
        if request.url.path == "/":
            notice = (
                '<aside style="padding:4px 12px;background:#e9f2e8;font-size:12px">'
                "Synthetic preview · "
            )
            notice += " · ".join(f'<a href="/?mode={mode}">{mode.title()}</a>' for mode in MODES)
            await HTMLResponse(
                self.index.replace("<app-root>", notice + "</aside><app-root>"),
                headers={"Referrer-Policy": "same-origin", "Cache-Control": "no-store"},
            )(scope, receive, send)
            return
        mode_name = parse_qs(urlsplit(request.headers.get("referer", "")).query).get(
            "mode", ["current"]
        )[0]
        mode: Mode = next((item for item in MODES if item == mode_name), "current")
        await self.application(mode)(scope, receive, send)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8813)
    parser.add_argument(
        "--frontend", type=Path, default=Path("frontend/dist/fantasy-workspace/browser")
    )
    args = parser.parse_args()
    uvicorn.run(
        Preview(args.frontend), host="127.0.0.1", port=args.port, lifespan="off", access_log=False
    )


if __name__ == "__main__":
    main()
