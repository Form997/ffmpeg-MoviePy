# Project manifest format (v1)

A project is a UTF-8 JSON object. Paths are relative to the manifest file.

| Field | Required | Meaning |
|---|---:|---|
| version | yes | Must be integer `1` |
| title | yes | Non-empty project title |
| preset | no | `vertical`, `landscape`, or `square` |
| fps | no | Integer frame rate from 1 to 240, default 30 |
| scenes | yes | Ordered non-empty list of scenes |
| audio | no | Optional background audio object with `src` |

Each scene requires `type` (`image` or `video`), `src`, and positive `duration` in seconds. The asset must exist when validating a manifest from disk. Optional audio currently supports one source track.

The v1 renderer concatenates scenes sequentially, scales and pads to the selected output size, and encodes H.264/AAC-compatible MP4 output. It does not yet implement per-scene transitions, subtitles, voice/music ducking, or animated characters.

Scenes must span at least one frame. The FFmpeg backend extends short video clips with their last frame and short audio with silence. A failed FFmpeg render leaves any previous output in place. Both backends require a separate MP4 destination.
