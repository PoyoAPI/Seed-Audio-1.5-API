# Production Verification Notes (December 1, 2026)

Three live requests were run against `https://api.poyo.ai/api/generate/submit` on December 1, 2026 to verify request shapes, output files, wall-clock latency, and actual credit charges.

| Model ID | Task ID | Input | Wall Time | Actual Credits | USD ($0.005/credit) | Returned Files |
| --- | --- | --- | --- | --- | --- | --- |
| `seed-audio-1.5-video-translation` | `8EDCUI23DL2R5QK5` | 12.04s EN MP4 → `target_language: "ja"`, `dialogue_enhancement: "medium"` | 55.0s | 36.0 | $0.18 | 12.12s dubbed MP4, 12.03s dubbed MP3, `subtitles` (JA SRT), `source_subtitles` (EN SRT) |
| `seed-audio-1.5` | `0UE7HJQUU96FJZTI` | ~10s Tokyo jazz cafe scene prompt (`mp3`, `44100` Hz) | 30.0s | 5.1 | $0.0255 | 10.00s MP3 (182 KB) |
| `seed-audio-1.5-stem-separation` | `GVKDER79L13CCWQ0` | 10.77s mixed MP3, default 3-stem split | 41.8s | 5.4 | $0.027 | 3 × 10.80s MP3s (`speaker`, `sfx`, `bgm`) |

**Total across all three runs:** 46.5 credits ($0.2325).
