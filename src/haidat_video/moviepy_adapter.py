"""Optional MoviePy adapter for workflows that need Python clip composition.

The FFmpeg renderer remains the preferred low-memory path. MoviePy composition
loads/decodes clips through its own readers and can use substantially more RAM.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

from .renderer import validate_destination


def render_with_moviepy(
    plan: dict[str, Any],
    project_dir: str | Path,
    output: str | Path,
) -> Path:
    try:
        from moviepy import (
            AudioFileClip,
            ColorClip,
            CompositeVideoClip,
            ImageClip,
            VideoFileClip,
            concatenate_videoclips,
        )
    except ImportError as exc:
        raise RuntimeError(
            'MoviePy is optional. Install it with: pip install -e ".[moviepy]"'
        ) from exc

    root = Path(project_dir)
    output_path = validate_destination(plan, project_dir, output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    clips = []
    readers = []
    audio_clip = None
    final_clip = None
    try:
        for scene in plan["scenes"]:
            source = (root / scene["src"]).resolve()
            duration = float(scene["duration"])
            if scene["type"] == "image":
                clip = ImageClip(str(source)).with_duration(duration)
            else:
                reader = VideoFileClip(str(source), audio=False)
                readers.append(reader)
                clip = reader.subclipped(0, min(duration, reader.duration))
            scale = min(plan["width"] / clip.w, plan["height"] / clip.h)
            clip = clip.resized(scale)
            background = ColorClip(
                size=(plan["width"], plan["height"]),
                color=(0, 0, 0),
                duration=duration,
            )
            clip = CompositeVideoClip(
                [background, clip.with_position("center")],
                size=(plan["width"], plan["height"]),
            )
            clips.append(clip)

        final_clip = concatenate_videoclips(clips, method="compose")
        if plan.get("audio"):
            audio_path = (root / plan["audio"]["src"]).resolve()
            reader = AudioFileClip(str(audio_path))
            readers.append(reader)
            audio_clip = reader.subclipped(0, min(reader.duration, plan["duration"]))
            final_clip = final_clip.with_audio(audio_clip)
        final_clip.write_videofile(
            str(output_path),
            fps=plan["fps"],
            codec="libx264",
            audio_codec="aac",
            preset="veryfast",
            logger=None,
        )
        return output_path
    finally:
        if final_clip is not None:
            final_clip.close()
        if audio_clip is not None:
            audio_clip.close()
        for clip in clips:
            clip.close()
        for reader in readers:
            reader.close()
