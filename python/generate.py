"""Seed Audio 1.5 API example for PoYo (Python 3.9+, standard library only).

Usage:
    python python/generate.py                       # default: payloads/seed-audio-1.5-scene-audio.json
    python python/generate.py payloads/<file>.json

Supports all four Seed Audio 1.5 model IDs:
- seed-audio-1.5 (scene audio generation)
- seed-audio-1.5-video-dubbing (video re-voicing)
- seed-audio-1.5-video-translation (30-language video translation + SRT)
- seed-audio-1.5-stem-separation (stem separation)

When the task finishes, every file in `files` (MP4, MP3, WAV, OGG, PCM, SRT) is saved to output/.
"""
from __future__ import annotations

import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_PAYLOAD = ROOT / "payloads" / "seed-audio-1.5-scene-audio.json"
OUTPUT_DIR = ROOT / "output"
USER_AGENT = "poyo-seed-audio-1-5-api-example/1.0"
KNOWN_EXTENSIONS = (".mp4", ".mov", ".mp3", ".wav", ".pcm", ".ogg", ".opus", ".srt")
FORMAT_EXTENSIONS = {"mp3": ".mp3", "wav": ".wav", "pcm": ".pcm", "ogg_opus": ".ogg", "ogg": ".ogg", "opus": ".opus"}


def load_env() -> None:
    for env_path in (Path.cwd() / ".env", ROOT / ".env"):
        if not env_path.exists():
            continue
        for line in env_path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip())


load_env()
API_KEY = os.environ.get("POYO_API_KEY", "")
BASE_URL = os.environ.get("POYO_BASE_URL", "https://api.poyo.ai").rstrip("/")
if not API_KEY or API_KEY == "YOUR_POYO_API_KEY_HERE":
    sys.exit("Set POYO_API_KEY in your environment or repo-root .env file.")

HEADERS = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json",
    "User-Agent": USER_AGENT,
}


def request_json(path: str, payload: dict | None = None) -> dict:
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    request = urllib.request.Request(f"{BASE_URL}{path}", data=data, headers=HEADERS, method="POST" if data else "GET")
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            status, text = response.status, response.read().decode("utf-8")
    except urllib.error.HTTPError as error:
        status, text = error.code, error.read().decode("utf-8", "replace")
    try:
        body = json.loads(text) if text else {}
    except ValueError:
        body = {"raw": text}
    api_code = body.get("code") if isinstance(body, dict) else None
    if status >= 400 or (isinstance(api_code, int) and api_code not in (0, 200)):
        raise RuntimeError(f"PoYo request failed: {json.dumps({'http_status': status, 'api_code': api_code, 'body': body}, indent=2)}")
    return body


def file_extension(item: dict, requested_format: str) -> str:
    suffix = Path(urllib.parse.urlparse(item["file_url"]).path).suffix.lower()
    if suffix in KNOWN_EXTENSIONS:
        return suffix
    if item.get("file_type") == "video":
        return ".mp4"
    file_format = str(item.get("format") or "").lower()
    if file_format in FORMAT_EXTENSIONS:
        return FORMAT_EXTENSIONS[file_format]
    return FORMAT_EXTENSIONS.get(requested_format, ".mp3")


def download_files(task_id: str, files: list, requested_format: str) -> None:
    items = [item for item in files if isinstance(item, dict) and item.get("file_url")]
    if not items:
        raise RuntimeError(f"Task {task_id} finished without output files: {json.dumps(files)}")
    OUTPUT_DIR.mkdir(exist_ok=True)
    for index, item in enumerate(items, 1):
        label = item.get("track_type") or item.get("name") or item.get("file_type") or str(index)
        safe_label = "".join(c if c.isalnum() or c in "-_" else "_" for c in str(label))
        target = OUTPUT_DIR / f"{task_id}-{index}-{safe_label}{file_extension(item, requested_format)}"
        # Generated files are public URLs; do not send the API key to the file host.
        request = urllib.request.Request(item["file_url"], headers={"User-Agent": USER_AGENT})
        with urllib.request.urlopen(request, timeout=120) as response:
            target.write_bytes(response.read())
        print(f"saved {target.relative_to(ROOT)} ({target.stat().st_size:,} bytes)")


payload_path = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_PAYLOAD
payload = json.loads(payload_path.read_text(encoding="utf-8"))
if os.environ.get("POYO_CALLBACK_URL"):
    payload["callback_url"] = os.environ["POYO_CALLBACK_URL"]
requested_format = str((payload.get("input") or {}).get("output_format") or "mp3")

submitted = request_json("/api/generate/submit", payload)
task_id = (submitted.get("data") or {}).get("task_id")
if not task_id:
    raise RuntimeError(f"Missing data.task_id: {submitted}")
print(f"submitted {payload['model']} task: {task_id}")

for attempt in range(1, 121):
    result = request_json(f"/api/generate/status/{task_id}")
    status = (result.get("data") or {}).get("status")
    print(f"poll {attempt}: {status or 'unknown'}")
    if status in ("finished", "failed"):
        print(json.dumps(result, indent=2, ensure_ascii=False))
        if status == "finished":
            download_files(task_id, (result.get("data") or {}).get("files") or [], requested_format)
        sys.exit(0 if status == "finished" else 1)
    time.sleep(5)
raise TimeoutError(f"Timed out waiting for task {task_id}")
