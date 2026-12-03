# -*- coding: utf-8 -*-
"""Run the LinguaGo server: python -m langlearn.run [--port 8090]."""

from __future__ import annotations

import argparse
import os

import uvicorn


def main() -> None:
    parser = argparse.ArgumentParser(description="LinguaGo language learning platform")
    parser.add_argument("--host", default=os.getenv("LANGLEARN_HOST", "0.0.0.0"))
    parser.add_argument("--port", type=int, default=int(os.getenv("LANGLEARN_PORT", "8090")))
    parser.add_argument("--reload", action="store_true")
    args = parser.parse_args()
    uvicorn.run("langlearn.app:app", host=args.host, port=args.port, reload=args.reload)


if __name__ == "__main__":
    main()
