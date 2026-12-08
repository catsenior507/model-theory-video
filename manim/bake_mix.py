"""Bake the final mix (voice bed + bgm bed) into one track.

Remotion turns every per-frame volume callback into a giant nested if() for
ffmpeg; 300 fade steps overflow the expression parser. Mixing offline leaves a
single audio cue with a constant gain, which cannot fail that way.
"""
import json
import os
import subprocess

ROOT = os.environ.get("MATH_VIDEO_ROOT", os.path.join(os.path.dirname(__file__), "..", "project"))
TIMELINE = os.path.join(ROOT, "timeline.json")
ASSETS = os.path.join(ROOT, "assets")
VOICE = os.path.join(ASSETS, "voice", "voice-all.mp3")
BGM = os.path.join(ASSETS, "bgm", "drone.mp3")
OUT_DIR = os.path.join(ASSETS, "audio")
OUT = os.path.join(OUT_DIR, "mix.mp3")
os.makedirs(OUT_DIR, exist_ok=True)

# bgm 在世界里的增益是 +4dB（10**(4/20)）
graph = "[1:a]volume=1.5849[b];[0:a][b]amix=inputs=2:normalize=0:duration=longest,alimiter=limit=0.95[out]"
cmd = [
    "ffmpeg", "-y", "-i", VOICE, "-i", BGM,
    "-filter_complex", graph, "-map", "[out]",
    "-c:a", "libmp3lame", "-b:a", "224k", "-ar", "48000", "-ac", "2", OUT,
]
proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
if proc.returncode != 0:
    raise SystemExit(proc.stderr[-2000:])
print("mixed", os.path.getsize(OUT) // 1024, "KB")

with open(TIMELINE, encoding="utf-8") as handle:
    timeline = json.load(handle)
frames = timeline["durationInFrames"]
timeline["audio"] = [{
    "id": "mix-all",
    "file": "audio/mix.mp3",
    "role": "bgm",
    "from": 0,
    "durationInFrames": frames,
    "gainDb": 0,
    "fadeIn": 0,
    "fadeOut": 0,
    "trimStart": 0,
    "loop": False,
    "duck": False,
}]
with open(TIMELINE, "w", encoding="utf-8") as handle:
    json.dump(timeline, handle, ensure_ascii=False, indent=2)
print("audio cues ->", len(timeline["audio"]), "subtitles", len(timeline.get("subtitles", [])))
