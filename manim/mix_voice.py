"""Flatten the 143 per-sentence voice clips into one timed bed.

Remotion stacks every <Audio> into the same filter graph, and 143 cues make the
mixer extremely slow (and, with ducking on, push ffmpeg's expression parser past
its limit). One pre-mixed bed keeps the render simple and identical in sound.
"""
import json
import os
import subprocess
import sys

ROOT = os.environ.get("MATH_VIDEO_ROOT", os.path.join(os.path.dirname(__file__), "..", "project"))
TIMELINE = os.path.join(ROOT, "timeline.json")
ASSETS = os.path.join(ROOT, "assets")
OUT = os.path.join(ASSETS, "voice", "voice-all.mp3")
SCRIPT = os.path.join(ROOT, ".out", "voice-mix.txt")

with open(TIMELINE, encoding="utf-8") as handle:
    timeline = json.load(handle)

fps = timeline["fps"]
total = timeline["durationInFrames"] / fps
voices = [cue for cue in timeline.get("audio", []) if cue.get("role") == "voice"]
voices.sort(key=lambda cue: cue["from"])

inputs, graph, pads = [], [], []
for i, cue in enumerate(voices):
    path = os.path.join(ASSETS, cue["file"].replace("/", os.sep))
    if not os.path.exists(path):
        sys.exit("missing voice file: " + path)
    inputs += ["-i", path]
    ms = int(round(cue["from"] * 1000.0 / fps))
    graph.append("[%d:a]adelay=%d|%d,aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo[a%d]" % (i, ms, ms, i))
    pads.append("[a%d]" % i)

graph.append("".join(pads) + "amix=inputs=%d:normalize=0:duration=longest,apad,atrim=0:%.3f[out]" % (len(voices), total))
with open(SCRIPT, "w", encoding="utf-8") as handle:
    handle.write(";\n".join(graph))

cmd = ["ffmpeg", "-y"] + inputs + [
    "-filter_complex_script", SCRIPT,
    "-map", "[out]", "-c:a", "libmp3lame", "-b:a", "192k", "-ar", "48000", "-ac", "2", OUT,
]
proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
print("exit", proc.returncode)
if proc.returncode != 0:
    print(proc.stderr[-3000:])
else:
    print("wrote", OUT, os.path.getsize(OUT) // 1024, "KB")
