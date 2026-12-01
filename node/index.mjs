import { existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { extname, relative, resolve } from "node:path";
import { fileURLToPath } from "node:url";

for (const envPath of [resolve(process.cwd(), ".env"), resolve(process.cwd(), "../.env")]) {
  if (!existsSync(envPath)) continue;
  for (const line of readFileSync(envPath, "utf8").split(/\r?\n/)) {
    const trimmed = line.trim();
    if (!trimmed || trimmed.startsWith("#")) continue;
    const index = trimmed.indexOf("=");
    if (index < 0) continue;
    const key = trimmed.slice(0, index).trim();
    const value = trimmed.slice(index + 1).trim();
    if (!process.env[key]) process.env[key] = value;
  }
}

const apiKey = process.env.POYO_API_KEY;
const baseUrl = (process.env.POYO_BASE_URL || "https://api.poyo.ai").replace(/\/+$/, "");
if (!apiKey || apiKey === "YOUR_POYO_API_KEY_HERE") {
  console.error("Set POYO_API_KEY in your environment or repo-root .env file.");
  process.exit(1);
}

async function requestJson(path, options) {
  const response = await fetch(`${baseUrl}${path}`, options);
  const text = await response.text();
  let body = {};
  if (text) {
    try { body = JSON.parse(text); } catch { body = { raw: text }; }
  }
  const apiCode = Number(body?.code);
  const hasApiError = Number.isFinite(apiCode) && apiCode !== 0 && apiCode !== 200;
  if (!response.ok || hasApiError) {
    throw new Error(`PoYo request failed: ${JSON.stringify({ http_status: response.status, api_code: body?.code, body }, null, 2)}`);
  }
  return body;
}

const KNOWN_EXTENSIONS = [".mp4", ".mov", ".mp3", ".wav", ".pcm", ".ogg", ".opus", ".srt"];
const FORMAT_EXTENSIONS = { mp3: ".mp3", wav: ".wav", pcm: ".pcm", ogg_opus: ".ogg", ogg: ".ogg", opus: ".opus" };

function fileExtension(item, requestedFormat) {
  const suffix = extname(new URL(item.file_url).pathname).toLowerCase();
  if (KNOWN_EXTENSIONS.includes(suffix)) return suffix;
  if (item.file_type === "video") return ".mp4";
  const fileFormat = String(item.format || "").toLowerCase();
  if (FORMAT_EXTENSIONS[fileFormat]) return FORMAT_EXTENSIONS[fileFormat];
  return FORMAT_EXTENSIONS[requestedFormat] || ".mp3";
}

async function downloadFiles(taskId, files, requestedFormat) {
  const items = files.filter((item) => item?.file_url);
  if (items.length === 0) throw new Error(`Task ${taskId} finished without output files: ${JSON.stringify(files)}`);
  const outputDir = resolve(repoRoot, "output");
  mkdirSync(outputDir, { recursive: true });
  for (const [index, item] of items.entries()) {
    const label = String(item.track_type || item.name || item.file_type || index + 1).replace(/[^a-zA-Z0-9_-]/g, "_");
    const target = resolve(outputDir, `${taskId}-${index + 1}-${label}${fileExtension(item, requestedFormat)}`);
    // Generated files are public URLs; do not send the API key to the file host.
    const response = await fetch(item.file_url);
    if (!response.ok) throw new Error(`Download failed with HTTP ${response.status}: ${item.file_url}`);
    const bytes = Buffer.from(await response.arrayBuffer());
    writeFileSync(target, bytes);
    console.log(`saved ${relative(repoRoot, target)} (${bytes.length.toLocaleString("en-US")} bytes)`);
  }
}

// Pass a payload file, e.g. `node node/index.mjs payloads/seed-audio-1.5-video-translation.json`.
// Defaults to payloads/seed-audio-1.5-scene-audio.json.
const repoRoot = fileURLToPath(new URL("..", import.meta.url));
const payloadPath = process.argv[2]
  ? resolve(process.cwd(), process.argv[2])
  : resolve(repoRoot, "payloads/seed-audio-1.5-scene-audio.json");
const payload = JSON.parse(readFileSync(payloadPath, "utf8"));
const requestedFormat = String(payload.input?.output_format || "mp3");

if (process.env.POYO_CALLBACK_URL) payload.callback_url = process.env.POYO_CALLBACK_URL;

const submitted = await requestJson("/api/generate/submit", {
  method: "POST",
  headers: { Authorization: `Bearer ${apiKey}`, "Content-Type": "application/json" },
  body: JSON.stringify(payload),
});
const taskId = submitted.data?.task_id;
if (!taskId) throw new Error(`Missing data.task_id: ${JSON.stringify(submitted)}`);
console.log(`submitted ${payload.model} task: ${taskId}`);

for (let attempt = 1; attempt <= 120; attempt += 1) {
  const result = await requestJson(`/api/generate/status/${taskId}`, {
    headers: { Authorization: `Bearer ${apiKey}` },
  });
  const status = result.data?.status;
  console.log(`poll ${attempt}: ${status || "unknown"}`);
  if (status === "finished" || status === "failed") {
    console.log(JSON.stringify(result, null, 2));
    if (status === "finished") await downloadFiles(taskId, result.data?.files || [], requestedFormat);
    process.exit(status === "finished" ? 0 : 1);
  }
  await new Promise((resolveSleep) => setTimeout(resolveSleep, 5000));
}
throw new Error(`Timed out waiting for task ${taskId}`);
