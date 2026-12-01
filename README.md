# Seed Audio 1.5 API: cURL, Python, and Node.js Examples

[![Seed Audio 1.5 on PoYo](https://img.shields.io/badge/Try%20on%20PoYo-seed--audio--1.5-84cc16)](https://poyo.ai/models/seed-audio-1-5?utm_source=github&utm_medium=social&utm_campaign=seed-audio-1-5-launch) [![API docs](https://img.shields.io/badge/API-docs-22d3ee)](https://docs.poyo.ai/api-manual/music-series/seed-audio-1-5?utm_source=github&utm_medium=social&utm_campaign=seed-audio-1-5-launch) [![Check](https://github.com/PoyoAPI/Seed-Audio-1.5-API/actions/workflows/check.yml/badge.svg)](https://github.com/PoyoAPI/Seed-Audio-1.5-API/actions/workflows/check.yml)

Runnable examples for **Seed Audio 1.5**, ByteDance Seed's audio creation model, through PoYo's async REST API. Four model IDs cover one unified audio pipeline:

- **`seed-audio-1.5`**: Generate spoken dialogue with ambience, sound effects, and background music from one prompt (plus up to 6 reference voice clips or 1 reference image).
- **`seed-audio-1.5-video-dubbing`**: Re-voice a 4–360 second video from its complete script in time with on-screen speakers, with up to 6 reference voices.
- **`seed-audio-1.5-video-translation`**: Translate and dub a 4–360 second Chinese or English video into 30 languages, returning the dubbed video, dubbed audio track, and target + source SRT subtitles.
- **`seed-audio-1.5-stem-separation`**: Split a 2–360 second WAV or MP3 mix into vocals (`speaker`), sound effects (`sfx`), and background music (`bgm`), or custom tracks via prompt.

**Answer:** To use the Seed Audio 1.5 API, send a server-side request to `POST https://api.poyo.ai/api/generate/submit` with one of the four model IDs above and your PoYo API key, then poll `GET https://api.poyo.ai/api/generate/status/{task_id}` and download the returned files from `data.files`. Runs with Python 3.9+ (stdlib only), Node.js 22+, or cURL.

Last verified against the PoYo API reference, model catalog, and live production endpoints on **December 1, 2026**.

## Pricing

1 credit = $0.005. Confirm current prices on the [Seed Audio 1.5 model page](https://poyo.ai/models/seed-audio-1-5?utm_source=github&utm_medium=social&utm_campaign=seed-audio-1-5-launch).

| Model ID | Capability | Billing Unit | Credits | USD |
| --- | --- | --- | --- | --- |
| `seed-audio-1.5` | Audio generation (dialogue + SFX + music) | per billed second | 0.5 | $0.0025 |
| `seed-audio-1.5-video-dubbing` | Video dubbing / re-voicing | per billed second | 2 | $0.01 |
| `seed-audio-1.5-video-translation` | Video translation (30 languages + SRT) | per billed second | 3 | $0.015 |
| `seed-audio-1.5-stem-separation` | Stem separation (all returned tracks combined) | per audio minute | 10 | $0.05 |

## Quickstart

1. Create an API key in the [PoYo dashboard](https://poyo.ai/dashboard/api-key?utm_source=github&utm_medium=social&utm_campaign=seed-audio-1-5-launch).
2. Copy `.env.example` to `.env` and set `POYO_API_KEY`.
3. Run any of the four payload files:

```dotenv
POYO_API_KEY=YOUR_POYO_API_KEY_HERE
POYO_BASE_URL=https://api.poyo.ai
```

### Python

```bash
python python/generate.py
python python/generate.py payloads/seed-audio-1.5-video-translation.json
python python/generate.py payloads/seed-audio-1.5-video-dubbing.json
python python/generate.py payloads/seed-audio-1.5-stem-separation.json
```

### Node.js

```bash
node node/index.mjs
node node/index.mjs payloads/seed-audio-1.5-video-translation.json
```

### cURL

```bash
curl -X POST "https://api.poyo.ai/api/generate/submit" \
  -H "Authorization: Bearer $POYO_API_KEY" \
  -H "Content-Type: application/json" \
  -d @payloads/seed-audio-1.5-scene-audio.json
```

All four cURL snippets and status polling are in [curl/generate.md](curl/generate.md).

## Example Payloads

| File | Model ID | Description |
| --- | --- | --- |
| [`seed-audio-1.5-scene-audio.json`](payloads/seed-audio-1.5-scene-audio.json) | `seed-audio-1.5` | ~10s spoken scene with rain, espresso SFX, and lo-fi piano |
| [`seed-audio-1.5-video-translation.json`](payloads/seed-audio-1.5-video-translation.json) | `seed-audio-1.5-video-translation` | 12s EN video translated and dubbed to Japanese (`ja`) with SRTs |
| [`seed-audio-1.5-video-dubbing.json`](payloads/seed-audio-1.5-video-dubbing.json) | `seed-audio-1.5-video-dubbing` | 12s presenter video re-voiced from a script |
| [`seed-audio-1.5-stem-separation.json`](payloads/seed-audio-1.5-stem-separation.json) | `seed-audio-1.5-stem-separation` | 10.8s mixed audio split into `speaker`, `sfx`, and `bgm` |

Production run results from December 1, 2026 (46.5 credits / $0.2325 across 3 live calls) are in [docs/production-notes.md](docs/production-notes.md).

## Documentation

- [Audio Generation Docs](https://docs.poyo.ai/api-manual/music-series/seed-audio-1-5?utm_source=github&utm_medium=social&utm_campaign=seed-audio-1-5-launch)
- [Video Dubbing Docs](https://docs.poyo.ai/api-manual/music-series/seed-audio-1-5-video-dubbing?utm_source=github&utm_medium=social&utm_campaign=seed-audio-1-5-launch)
- [Video Translation Docs](https://docs.poyo.ai/api-manual/music-series/seed-audio-1-5-video-translation?utm_source=github&utm_medium=social&utm_campaign=seed-audio-1-5-launch)
- [Stem Separation Docs](https://docs.poyo.ai/api-manual/music-series/seed-audio-1-5-stem-separation?utm_source=github&utm_medium=social&utm_campaign=seed-audio-1-5-launch)
