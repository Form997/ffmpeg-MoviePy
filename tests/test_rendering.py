import json
import shutil
import subprocess
import wave

import pytest

from haidat_video.project import ProjectError, validate_project
from haidat_video.renderer import RenderError, render, validate_destination


@pytest.mark.parametrize(
    "field,value",
    [
        ("fps", False),
        ("fps", 0),
        ("fps", 1.1),
        ("fps", "25"),
        ("fps", 241),
        ("version", True),
        ("preset", []),
        ("audio", {"src": " "}),
    ],
)
def test_invalid_settings(field, value):
    scene = {"type": "video", "src": "in.mp4", "duration": 1}
    data = {"version": 1, "title": "test", "scenes": [scene]}
    data[field] = value
    with pytest.raises(ProjectError):
        validate_project(data)


@pytest.mark.parametrize("duration", [float("nan"), float("inf"), 0.001, True])
def test_invalid_duration(duration):
    scene = {"type": "image", "src": "x.png", "duration": duration}
    with pytest.raises(ProjectError):
        validate_project({"version": 1, "title": "test", "scenes": [scene]})


def plan():
    return {
        "width": 160,
        "height": 90,
        "duration": 1,
        "fps": 24,
        "scenes": [{"type": "video", "src": "in.mp4", "duration": 1}],
        "audio": {"src": "short.wav"},
    }


def test_reject_output_over_source(tmp_path):
    with pytest.raises(RenderError):
        validate_destination(plan(), tmp_path, tmp_path / "in.mp4")


@pytest.mark.skipif(
    not shutil.which("ffmpeg") or not shutil.which("ffprobe"),
    reason="Local FFmpeg and ffprobe are required",
)
def test_short_sound_and_clip_do_not_cut_the_timeline(tmp_path):
    subprocess.run(
        [
            "ffmpeg",
            "-loglevel",
            "error",
            "-f",
            "lavfi",
            "-i",
            "color=green:s=160x90:r=24:d=0.5",
            str(tmp_path / "in.mp4"),
        ],
        check=True,
    )
    with wave.open(str(tmp_path / "short.wav"), "wb") as silence:
        silence.setparams((1, 2, 8000, 0, "NONE", "NONE"))
        silence.writeframes(bytes(4000))
    path = render(plan(), tmp_path, tmp_path / "video.mp4")
    info = json.loads(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(path)]
        )
    )
    streams = {s["codec_type"]: s for s in info["streams"]}
    assert int(streams["video"]["nb_frames"]) == 24
    assert abs(float(streams["audio"]["duration"]) - 1) < 0.05
    previous = path.read_bytes()
    (tmp_path / "in.mp4").unlink()
    with pytest.raises(RenderError):
        render(plan(), tmp_path, path)
    assert path.read_bytes() == previous
