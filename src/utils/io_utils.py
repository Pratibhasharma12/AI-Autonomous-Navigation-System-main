"""Utility helpers for file system outputs."""

from __future__ import annotations

import json
from pathlib import Path

from config import OUTPUT_DIR, SCREENSHOT_DIR, VIDEO_DIR


def ensure_output_dirs() -> None:
    OUTPUT_DIR.mkdir(exist_ok=True)
    SCREENSHOT_DIR.mkdir(exist_ok=True)
    VIDEO_DIR.mkdir(exist_ok=True)


def save_json(path: Path, payload: dict) -> None:
    with path.open("w", encoding="utf-8") as file:
        json.dump(payload, file, indent=2)

