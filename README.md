# HAI ĐẤT VIDEO ENGINE

**Version:** 0.1.0  
**Project start:** 2026-12-06  
**Status:** Foundation release — architecture and core pipeline scaffold.

HAI ĐẤT VIDEO ENGINE is a modular video-production toolkit built around **FFmpeg** (media execution/encoding) and **MoviePy** (Python timeline orchestration). It is designed to grow toward three workflows:

1. Automated videos from still images, narration, music and captions.
2. Character-animation projects (with an external animation provider; not falsely represented as native FFmpeg capability).
3. A CapCut-like editing workspace built incrementally on the same render engine.

## Design principles

- **One render core:** validated project manifest → timeline plan → FFmpeg render.
- **MoviePy is optional:** used for Python-side composition when useful; FFmpeg remains the dependable media backend.
- **Low-resource first:** probe media, validate dimensions, avoid loading full-resolution assets into memory unnecessarily, and expose output presets.
- **Honest capabilities:** still-image pan/zoom is not character animation. AI animation requires a separately integrated model/provider.
- **Safe execution:** no shell-string interpolation; subprocess arguments are passed as arrays; paths and project inputs are validated.
- **Testable:** core planning and validation work without FFmpeg installed; integration tests are capability-gated.

## Current foundation

- Project manifest validation (JSON).
- Timeline planning for image/video/audio/caption assets.
- FFmpeg command construction with safe argument boundaries.
- Optional MoviePy adapter selectable with `--engine moviepy`; FFmpeg remains the low-memory default.
- Render presets: vertical 1080×1920, landscape 1920×1080 and square 1080×1080.
- CLI commands: `doctor`, `validate`, `plan`, `render`.
- Unit tests and GitHub Actions CI.

## Quick start

Requires Python 3.10+ and FFmpeg available on PATH.

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
source .venv/bin/activate
python -m pip install -e ".[dev]"
haidat-video doctor
haidat-video validate examples/first-video.json
haidat-video plan examples/first-video.json
haidat-video render examples/first-video.json --output output/first-video.mp4
# Optional MoviePy engine (install .[moviepy] first)
haidat-video render examples/first-video.json --engine moviepy --output output/moviepy.mp4
```

MoviePy is an optional extra:

```bash
python -m pip install -e ".[moviepy]"
```

## Project manifest

See [examples/first-video.json](examples/first-video.json) and [docs/PROJECT_FORMAT.md](docs/PROJECT_FORMAT.md).

## Repository map

- `src/haidat_video/` — application package and CLI.
- `examples/` — runnable starter project.
- `docs/` — architecture and project format.
- `tests/` — automated tests.
- `.github/workflows/ci.yml` — continuous integration.

## Roadmap

- **0.1:** validated manifest, timeline planner, FFmpeg renderer, CLI, tests.
- **0.2:** audio mixing, subtitles, transitions, per-scene motion controls.
- **0.3:** desktop editing interface and asset management.
- **0.4:** Android bridge and shared project format.
- **0.5:** optional AI character animation adapter with explicit provider/model contracts.

## License

MIT — see [LICENSE](LICENSE).
