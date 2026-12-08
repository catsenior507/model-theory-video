"""Write subtitles.srt from the timeline so the film can be re-cut elsewhere."""
import json
import os

ROOT = os.environ.get("MATH_VIDEO_ROOT", os.path.join(os.path.dirname(__file__), "..", "project"))
OUT = r"D:\deepseek_harness\math_video\subtitles.srt"

with open(os.path.join(ROOT, "timeline.json"), encoding="utf-8") as handle:
    timeline = json.load(handle)

fps = timeline["fps"]


def stamp(frame):
    total = frame / fps
    hours = int(total // 3600)
    minutes = int((total % 3600) // 60)
    seconds = int(total % 60)
    millis = int(round((total - int(total)) * 1000))
    if millis == 1000:
        seconds += 1
        millis = 0
    return "%02d:%02d:%02d,%03d" % (hours, minutes, seconds, millis)


rows = timeline.get("subtitles", [])
with open(OUT, "w", encoding="utf-8") as handle:
    for index, row in enumerate(rows, start=1):
        handle.write("%d\n%s --> %s\n%s\n\n" % (
            index, stamp(row["startFrame"]), stamp(row["endFrame"]), row["text"]))

print("wrote", OUT, len(rows), "cues")
