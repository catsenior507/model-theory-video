"""Swap the 143 per-sentence voice cues for the single pre-mixed bed."""
import json
import os

ROOT = os.environ.get("MATH_VIDEO_ROOT", os.path.join(os.path.dirname(__file__), "..", "project"))
TIMELINE = os.path.join(ROOT, "timeline.json")

with open(TIMELINE, encoding="utf-8") as handle:
    timeline = json.load(handle)

fps = timeline["fps"]
frames = timeline["durationInFrames"]
old = timeline.get("audio", [])
bgm = [cue for cue in old if cue.get("role") == "bgm"]
voice_count = sum(1 for cue in old if cue.get("role") == "voice")

bed = {
    "id": "voice-all",
    "file": "voice/voice-all.mp3",
    "role": "voice",
    "from": 0,
    "durationInFrames": frames,
    "gainDb": 0,
    "fadeIn": 0,
    "fadeOut": 0,
    "trimStart": 0,
    "loop": False,
    "duck": False,
}

timeline["audio"] = bgm + [bed]
with open(TIMELINE, "w", encoding="utf-8") as handle:
    json.dump(timeline, handle, ensure_ascii=False, indent=2)

print("voice cues %d -> 1, bgm cues %d, subtitles %d, audio now %d"
      % (voice_count, len(bgm), len(timeline.get("subtitles", [])), len(timeline["audio"])))
