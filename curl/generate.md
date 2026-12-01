# Seed Audio 1.5 API — cURL Examples

Set `POYO_API_KEY` in your shell first:

```bash
export POYO_API_KEY="YOUR_POYO_API_KEY_HERE"
```

## 1. Scene Audio Generation (`seed-audio-1.5`)

```bash
curl -X POST "https://api.poyo.ai/api/generate/submit" \
  -H "Authorization: Bearer $POYO_API_KEY" \
  -H "Content-Type: application/json" \
  -d @payloads/seed-audio-1.5-scene-audio.json
```

## 2. Video Translation into 30 Languages (`seed-audio-1.5-video-translation`)

```bash
curl -X POST "https://api.poyo.ai/api/generate/submit" \
  -H "Authorization: Bearer $POYO_API_KEY" \
  -H "Content-Type: application/json" \
  -d @payloads/seed-audio-1.5-video-translation.json
```

## 3. Video Re-voicing / Dubbing (`seed-audio-1.5-video-dubbing`)

```bash
curl -X POST "https://api.poyo.ai/api/generate/submit" \
  -H "Authorization: Bearer $POYO_API_KEY" \
  -H "Content-Type: application/json" \
  -d @payloads/seed-audio-1.5-video-dubbing.json
```

## 4. Stem Separation (`seed-audio-1.5-stem-separation`)

```bash
curl -X POST "https://api.poyo.ai/api/generate/submit" \
  -H "Authorization: Bearer $POYO_API_KEY" \
  -H "Content-Type: application/json" \
  -d @payloads/seed-audio-1.5-stem-separation.json
```

## Poll Task Status

```bash
curl -X GET "https://api.poyo.ai/api/generate/status/<TASK_ID>" \
  -H "Authorization: Bearer $POYO_API_KEY"
```

When `data.status` is `"finished"`, download every URL in `data.files` (without sending your `Authorization` header to the CDN host).
