# -*- coding: utf-8 -*-
"""Application factory for LinguaGo."""

from __future__ import annotations

import os
import secrets
from pathlib import Path
from typing import Optional

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .api import build_router
from .db import Database
from .services import seed_demo

FRONTEND_DIR = Path(__file__).resolve().parent / "frontend"
DEFAULT_DB = Path(__file__).resolve().parent / "data" / "langlearn.db"


def _token_secret(db: Database) -> str:
    secret = db.get_meta("token_secret")
    if secret:
        return secret
    secret = secrets.token_hex(32)
    db.set_meta("token_secret", secret)
    return secret


def create_app(db_path: Optional[str] = None, with_demo: bool = False) -> FastAPI:
    db = Database(db_path)
    secret = _token_secret(db)
    if with_demo:
        seed_demo(db)

    app = FastAPI(
        title="LinguaGo API",
        description="多语种沉浸式学习平台：分级课程、互动模块、进度追踪、个性化推荐、社区与成就。",
        version="1.0.0",
    )
    app.state.db = db
    app.state.secret = secret

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=False,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(build_router())

    if FRONTEND_DIR.exists():
        app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")

        @app.get("/", include_in_schema=False)
        def index():
            return FileResponse(FRONTEND_DIR / "index.html")

    @app.get("/api/health", tags=["Health"])
    def health():
        return {"status": "ok", "service": "lingugo"}

    return app


app = create_app(
    db_path=os.getenv("LANGLEARN_DB") or str(DEFAULT_DB),
    with_demo=os.getenv("LANGLEARN_SEED_DEMO", "true").lower() in ("1", "true", "yes"),
)
