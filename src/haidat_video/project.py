"""Project manifest loading and validation."""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

PRESETS = {
    "vertical": (1080, 1920),
    "landscape": (1920, 1080),
    "square": (1080, 1080),
}


class ProjectError(ValueError):
    """Raised when a project manifest is invalid."""


def load_project(path: str | Path) -> dict[str, Any]:
    source = Path(path).expanduser().resolve()
    try:
        data = json.loads(source.read_text(encoding="utf-8"))
    except UnicodeDecodeError as exc:
        raise ProjectError("Project must be UTF-8.") from exc
    except OSError as exc:
        raise ProjectError(f"Cannot read project file: {source}") from exc
    except json.JSONDecodeError as exc:
        raise ProjectError(f"Invalid JSON at line {exc.lineno}: {exc.msg}") from exc
    validate_project(data, source.parent)
    data["_project_dir"] = str(source.parent)
    return data


def validate_project(data: Any, project_dir: Path | None = None) -> None:
    if not isinstance(data, dict):
        raise ProjectError("Project root must be a JSON object.")
    if type(data.get("version")) is not int or data["version"] != 1:
        raise ProjectError("Project version must be 1.")
    if not isinstance(data.get("title"), str) or not data["title"].strip():
        raise ProjectError("Project title is required.")
    preset = data.get("preset", "landscape")
    fps = data.get("fps", 30)
    if type(fps) is not int or not 1 <= fps <= 240:
        raise ProjectError("fps must be an integer between 1 and 240.")
    if not isinstance(preset, str) or preset not in PRESETS:
        raise ProjectError(f"Unknown preset: {preset}")
    scenes = data.get("scenes")
    if not isinstance(scenes, list) or not scenes:
        raise ProjectError("At least one scene is required.")
    for index, scene in enumerate(scenes):
        if not isinstance(scene, dict):
            raise ProjectError(f"Scene {index} must be an object.")
        kind = scene.get("type")
        if kind not in ("image", "video"):
            raise ProjectError(f"Scene {index} type must be image or video.")
        asset = scene.get("src")
        if not isinstance(asset, str) or not asset.strip() or "\0" in asset:
            raise ProjectError(f"Scene {index} requires src.")
        duration = scene.get("duration")
        if (type(duration) not in (int, float) or not 0 < duration <= 1e9
                or not math.isfinite(duration) or duration * fps < 1):
            raise ProjectError(f"Scene {index} duration must cover at least one frame and be finite (up to 1e9 seconds).")
        if project_dir is not None and not (project_dir / asset).is_file():
            raise ProjectError(f"Scene {index} asset does not exist: {asset}")
    audio = data.get("audio")
    if audio is not None:
        if (not isinstance(audio, dict) or not isinstance(audio.get("src"), str)
                or not audio["src"].strip() or "\0" in audio["src"]):
            raise ProjectError("audio must be an object containing src.")
        if project_dir is not None and not (project_dir / audio["src"]).is_file():
            raise ProjectError(f"Audio asset does not exist: {audio['src']}")
