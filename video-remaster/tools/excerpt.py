"""Cut an excerpt spec out of a chapter's mix.json (for previews): everything that starts
before `until` is kept, the mix ends there on a fade.

usage: python3 tools/excerpt.py film/ch02_chickens/mix.json OUT.json UNTIL [END_FADE]
"""
import json
import sys

spec = json.load(open(sys.argv[1]))
until = float(sys.argv[3])
spec["duration"] = until
spec["end_fade"] = float(sys.argv[4]) if len(sys.argv) > 4 else 2.0
for k in ("vo", "music", "sfx", "nat"):
    spec[k] = [x for x in spec.get(k, []) if x["at"] - x.get("lead", 0.0) < until]
for k in ("vo_fx", "smother", "dry"):
    spec[k] = [x for x in spec.get(k, []) if (x["t0"] if "t0" in x else x.get("start", x[0] if isinstance(x, list) else 0)) < until]
spec["music_dips"] = [x for x in spec.get("music_dips", []) if x["t"] < until]
spec["silence"] = [x for x in spec.get("silence", []) if x[0] < until]
json.dump(spec, open(sys.argv[2], "w"), indent=1)
print(f"{sys.argv[2]}: {until:.2f}s, {len(spec['vo'])} vo, {len(spec['music'])} music, {len(spec['sfx'])} sfx, "
      f"{len(spec['nat'])} nat, {len(spec['vo_fx'])} throws, {len(spec['music_dips'])} dips")
