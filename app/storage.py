"""Persistence and local file management for the sound board."""

from __future__ import annotations

import json
import shutil
import uuid
from pathlib import Path

from .settings import BOARDS_DIR, CONFIG_PATH, PROJECT_ROOT, ensure_directories


def default_config() -> dict:
    return {
        "board_name": "My Sound Board",
        "background_color": "#1f1f1f",
        "background_image": None,
        "sounds": [],
    }


def load_config() -> dict:
    ensure_directories()
    if not CONFIG_PATH.exists():
        config = default_config()
        save_config(config)
        return config

    try:
        data = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            raise ValueError("Config must be a JSON object")
        data.setdefault("board_name", "My Sound Board")
        data.setdefault("background_color", "#1f1f1f")
        data.setdefault("background_image", None)
        data.setdefault("sounds", [])
        return data
    except Exception:
        config = default_config()
        save_config(config)
        return config


def save_config(config: dict) -> None:
    ensure_directories()
    CONFIG_PATH.write_text(json.dumps(config, indent=2), encoding="utf-8")


def create_sound_item(name: str, button_label: str, file_path: str) -> dict:
    return {
        "id": f"sound_{uuid.uuid4().hex[:8]}",
        "name": name,
        "button_label": button_label,
        "file_path": file_path,
        "button_color": "#3a7bd5",
        "image_path": None,
        "volume": 1.0,
    }


def copy_into(source_path: str | Path, target_dir: str | Path) -> str:
    src = Path(source_path)
    dst_dir = Path(target_dir)
    dst_dir.mkdir(parents=True, exist_ok=True)
    ext = src.suffix.lower()
    dst = dst_dir / f"{uuid.uuid4().hex}{ext}"
    shutil.copy2(src, dst)
    return str(dst.resolve())


def to_project_relative(path_str: str | None) -> str | None:
    if not path_str:
        return None
    path = Path(path_str)
    try:
        return str(path.resolve().relative_to(PROJECT_ROOT.resolve()))
    except Exception:
        return str(path)


def to_absolute(path_str: str | None) -> str | None:
    if not path_str:
        return None
    path = Path(path_str)
    if path.is_absolute():
        return str(path)
    return str((PROJECT_ROOT / path).resolve())


def save_named_board(config: dict, board_name: str) -> tuple[bool, str | None, str | None]:
    ensure_directories()
    safe_name = "".join(ch for ch in board_name.strip() if ch.isalnum() or ch in ("-", "_", " ")).strip()
    if not safe_name:
        return False, None, "Board name cannot be empty."
    filename = safe_name.replace(" ", "_") + ".json"
    target = BOARDS_DIR / filename
    try:
        target.write_text(json.dumps(config, indent=2), encoding="utf-8")
        return True, str(target), None
    except Exception as exc:
        return False, None, f"Unable to save board config: {exc}"


def list_named_boards() -> list[str]:
    ensure_directories()
    return sorted([p.stem for p in BOARDS_DIR.glob("*.json")])


def load_named_board(board_name: str) -> tuple[bool, dict | None, str | None]:
    ensure_directories()
    safe_name = board_name.strip().replace(" ", "_")
    if not safe_name:
        return False, None, "Invalid board name"
    path = BOARDS_DIR / f"{safe_name}.json"
    if not path.exists():
        return False, None, "Board config not found"
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            return False, None, "Board config is invalid"
        data.setdefault("board_name", board_name)
        data.setdefault("background_color", "#1f1f1f")
        data.setdefault("background_image", None)
        data.setdefault("sounds", [])
        return True, data, None
    except Exception as exc:
        return False, None, f"Unable to load board config: {exc}"
