import json
import os, os
ROOT = os.environ.get("MATH_VIDEO_ROOT", os.path.join(os.path.dirname(__file__), "..", "project"))
p = os.path.join(ROOT, "timeline.json")
t = json.load(open(p, encoding="utf-8"))
t["audio"] = []
json.dump(t, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("audio cleared; subtitles", len(t.get("subtitles", [])))
