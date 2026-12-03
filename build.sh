#!/usr/bin/env bash
# Rebuild all code-drawn art with Agent Sprite Forge (codeart2d).
# Usage: ASF=/path/to/agent-sprite-forge ./build.sh
set -euo pipefail
ASF="${ASF:-../agent-sprite-forge}"
CA="$ASF/skills/codeart2d/scripts"
rm -rf build && mkdir -p build/sprites assets/sprites
python3 art/gen_art.py
for f in art/svg/*.svg; do
  n=$(basename "$f" .svg)
  python3 "$CA/svg_render.py" render --svg "$f" --output-dir "build/sprites/$n" --crisp --strict-qc >/dev/null
done
cp build/sprites/*/base/*.png assets/sprites/
cp build/sprites/bg_city_far/base/bg_city_far.png build/sprites/bg_night_far/base/bg_night_far.png art/parallax/
rm -f assets/sprites/bg_*.png
for s in s1 s2 s3 s4; do
  python3 "$CA/parallax_build.py" --spec "art/parallax/$s.json" --output-dir "build/bg_$s" --strict-qc
  mkdir -p "assets/bg/$s" && cp build/bg_$s/{*.png,parallax-plan.json} "assets/bg/$s/" && rm -f "assets/bg/$s/sweep-sheet.png"
done
python3 - <<'PY'
import json
out = {}
for s in ["s1", "s2", "s3", "s4"]:
    p = json.load(open(f"assets/bg/{s}/parallax-plan.json"))
    out[s] = [{"src": f"assets/bg/{s}/{l['image']}", "scroll": l["scroll_factor"][0], "repeat": l["repeat"][0]} for l in p["layers"]]
open("assets/bg/plans.js", "w").write("// generated from codeart2d parallax plans\nwindow.BG_PLANS = " + json.dumps(out, indent=1) + ";\n")
PY
echo "done"
