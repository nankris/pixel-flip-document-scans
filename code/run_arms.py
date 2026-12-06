"""usage: run_arms.py ARM [--controls]  Pairs + background-only + blank/label-only controls. Resumable."""
import sys, json, argparse
from pathlib import Path
from PIL import Image
ROOT = Path(__file__).resolve().parents[1]
try:
    import vdec
except ImportError as exc:
    raise SystemExit("The original vdec inference helper is not included; see README for reproduction limitations.") from exc
MS = 768
CRIT = {"yes": "Yes", "no": "No"}
def q(m): return {"name": "answer", "instructions": m["question"], "criteria": CRIT}
ap = argparse.ArgumentParser(); ap.add_argument("arm"); ap.add_argument("--controls", action="store_true"); a = ap.parse_args()
arm = vdec.ARMS[a.arm](); man = [json.loads(l) for l in open(ROOT / "data/pairs/manifest.jsonl")]
if a.controls:
    items = []
    for m in man:
        if m["truth"] == "yes":   # background-only (scan without the fact), one per pair
            items.append({"id": m["pair"] + "_bg", "pair": m["pair"], "type": m["type"], "control": "background_only", "label": None,
                          "image": vdec.load_png_bytes(ROOT / "data/pairs" / f"{m['pair']}_bg.png", MS), "state": m["state"], "question": q(m)})
    seen = set()
    for m in man:
        if m["type"] in seen: continue
        seen.add(m["type"])
        items.append({"id": m["type"] + "_blank", "type": m["type"], "control": "blank", "label": None,
                      "image": vdec.load_png_bytes(Image.new("RGB", (768, 994), "white"), MS), "state": m["state"], "question": q(m)})
        items.append({"id": m["type"] + "_label_only", "type": m["type"], "control": "label_only", "label": None, "image": None, "state": m["state"], "question": q(m)})
    vdec.run_items(arm, items, ROOT / f"results/raw/{a.arm}_controls.jsonl"); sys.exit()
items = ({"id": m["id"], "pair": m["pair"], "type": m["type"], "label": m["truth"], "size": m["size"], "font": m["font"],
          "image": vdec.load_png_bytes(ROOT / m["path"], MS), "state": m["state"], "question": q(m)} for m in man)
vdec.run_items(arm, items, ROOT / f"results/raw/{a.arm}.jsonl")
