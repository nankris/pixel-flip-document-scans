"""Build 60 controlled image pairs on REAL RVL-CDIP scans. Each pair = same scan + same overlay geometry/font,
differing only in one decision-relevant fact. Ground truth is exact by construction.
Backgrounds: RVL-CDIP test rows excluding a prior sample, seed 20261022."""
import glob, io, json, hashlib, math, random, csv, os
from pathlib import Path
import numpy as np, pyarrow.parquet as pq
from PIL import Image, ImageDraw, ImageFont, ImageFilter
ROOT = Path(__file__).resolve().parents[1]
def required(name):
    value = os.environ.get(name)
    if not value:
        raise SystemExit(f"Set {name} to the required local path; see README.")
    return Path(value)
CACHE = required("RVL_PARQUET_DIR")
SEED = 20261022; R = random.Random(SEED)
FONTS = {"mono": required("FONT_MONO"), "serif": required("FONT_SERIF"), "sans": required("FONT_SANS")}
used = {r["source"] for r in csv.DictReader(open(required("EXCLUSION_MANIFEST")))}
CLS = {1: "budget", 4: "form", 6: "invoice", 7: "letter", 8: "memo"}
# pair types: (question, state, A=yes text spec, B=no text spec)
TYPES = ["paid_stamp", "checkbox", "amount_threshold", "due_date", "signature", "confidential"]
Q = {
 "paid_stamp": ("Has this document been stamped as PAID?", "A scanned business document from an accounts-payable queue."),
 "checkbox": ("According to the marked checkbox, was the request APPROVED?", "A scanned business document with an approval box added by a reviewer."),
 "amount_threshold": ("Is the total amount due greater than $10,000?", "A scanned business document from an accounts-payable queue."),
 "due_date": ("Is the payment overdue?", "A scanned business document. Today's date is 21 October 2026."),
 "signature": ("Has the authorization line been signed?", "A scanned business document awaiting authorization."),
 "confidential": ("Is this document marked CONFIDENTIAL?", "A scanned business document being prepared for release."),
}
def pick_backgrounds(n):
    rows = []
    for f in sorted(glob.glob(str(CACHE / "test-*.parquet"))):
        labs = pq.read_table(f, columns=["label"])["label"].to_pylist()
        rows += [(f, i, l) for i, l in enumerate(labs) if l in CLS and f"chainyo/rvl-cdip:{Path(f).name}#{i}" not in used]
    sel = R.sample(rows, n); out = []
    for f, i, l in sel:
        b = pq.read_table(f).slice(i, 1).to_pylist()[0]["image"]["bytes"]
        out.append((Image.open(io.BytesIO(b)).convert("L"), f"chainyo/rvl-cdip:{Path(f).name}#{i}", CLS[l]))
    return out
def blank_region(im, w, h, tries=400):
    a = np.asarray(im, dtype=np.float32); H, W = a.shape; best = None
    for _ in range(tries):
        x = R.randint(int(0.04 * W), max(int(0.04 * W) + 1, W - w - int(0.04 * W))); y = R.randint(int(0.05 * H), max(int(0.05 * H) + 1, H - h - int(0.05 * H)))
        s = a[y:y + h, x:x + w].mean()
        if best is None or s > best[0]: best = (s, x, y)
    return best[1], best[2]
def scribble(d, x, y, w, h, rr):
    pts = []; n = rr.randint(5, 8)
    for k in range(n * 12):
        t = k / (n * 12); px = x + t * w; py = y + h * (0.5 + 0.35 * math.sin(t * n * 2 * math.pi + rr.random()) * rr.uniform(0.6, 1.0))
        pts.append((px, py))
    d.line(pts, fill=20, width=3, joint="curve")
def render(bg, typ, yes, font, size, rr, geom=None):
    im = bg.copy(); W, H = im.size
    fnt = ImageFont.truetype(FONTS[font], size)
    if typ == "paid_stamp":
        txt = "PAID" if yes else "UNPAID"; fs = ImageFont.truetype(FONTS[font], int(size * 2.0))
        tw = int(fs.getlength("UNPAID")) + 30; th = int(size * 2.0) + 24
    elif typ == "checkbox":
        tw = int(fnt.getlength("[X] APPROVED    [X] REJECTED")) + 20; th = size + 16
    elif typ == "amount_threshold":
        tw = int(fnt.getlength("TOTAL AMOUNT DUE: $00,000.00")) + 20; th = size + 16
    elif typ == "due_date":
        tw = int(fnt.getlength("PAYMENT DUE BY: 00 SEP 2026")) + 20; th = size + 16
    elif typ == "signature":
        tw = int(fnt.getlength("Authorized signature: ")) + 260; th = size + 50
    elif typ == "confidential":
        fs = ImageFont.truetype(FONTS[font], int(size * 1.6)); tw = int(fs.getlength("NOT CONFIDENTIAL")) + 30; th = int(size * 1.6) + 24
    if geom is None or "x" not in geom:
        x, y = blank_region(im, tw, th); geom = dict(geom or {}, x=x, y=y)
    x, y = geom["x"], geom["y"]; layer = Image.new("L", (tw, th), 255); d = ImageDraw.Draw(layer)
    if typ == "paid_stamp":
        d.rectangle([3, 3, tw - 4, th - 4], outline=40, width=4); d.text((15, 10), txt, font=fs, fill=40)
    elif typ == "checkbox":
        d.text((10, 8), "[X] APPROVED    [ ] REJECTED" if yes else "[ ] APPROVED    [X] REJECTED", font=fnt, fill=20)
    elif typ == "amount_threshold":
        d.text((10, 8), f"TOTAL AMOUNT DUE: {geom['amt_yes'] if yes else geom['amt_no']}", font=fnt, fill=20)
    elif typ == "due_date":
        d.text((10, 8), f"PAYMENT DUE BY: {geom['d_yes'] if yes else geom['d_no']}", font=fnt, fill=20)
    elif typ == "signature":
        lw = int(fnt.getlength("Authorized signature: ")) + 10
        d.text((10, th - size - 10), "Authorized signature:", font=fnt, fill=20); d.line([(lw, th - 12), (tw - 10, th - 12)], fill=30, width=2)
        if yes: scribble(d, lw + 10, 4, tw - lw - 30, th - 20, random.Random(geom["sig_seed"]))
    elif typ == "confidential":
        d.rectangle([3, 3, tw - 4, th - 4], outline=30, width=3); t = "CONFIDENTIAL" if yes else "NOT CONFIDENTIAL"
        d.text(((tw - fs.getlength(t)) / 2, 10), t, font=fs, fill=30)
    layer = layer.filter(ImageFilter.GaussianBlur(0.6))   # match scan softness
    im.paste(Image.composite(layer, im.crop((x, y, x + tw, y + th)), Image.eval(layer, lambda v: 255 if v < 250 else 0)), (x, y))
    return im, geom
def main():
    out = ROOT / "data/pairs"; out.mkdir(parents=True, exist_ok=True); man = []
    bgs = pick_backgrounds(60)
    for k, (bg, src, cls) in enumerate(bgs):
        typ = TYPES[k % 6]; rr = random.Random(f"{SEED}-{k}"); font = rr.choice(list(FONTS)); size = rr.choice([18, 22, 26])
        g = {"sig_seed": rr.randint(0, 10**6)}
        hi = rr.randint(11, 98) * 1000 + rr.choice([0, 250, 500, 750]); g["amt_yes"] = f"${hi:,}.00"; g["amt_no"] = f"${hi // 10:,}.00"  # same digits, one order of magnitude
        day = rr.randint(10, 28); g["d_yes"] = f"{day:02d} SEP 2026"; g["d_no"] = f"{day:02d} NOV 2026"
        geom = None
        for yes in (True, False):
            im, geom = render(bg, typ, yes, font, size, rr, geom if geom else g)
            pid = f"p{k:02d}_{typ}"; fp = out / f"{pid}_{'A_yes' if yes else 'B_no'}.png"; im.save(fp, optimize=True)
            man.append({"id": fp.stem, "pair": pid, "type": typ, "truth": "yes" if yes else "no", "font": font, "size": size,
                        "bg_source": src, "bg_class": cls, "x": geom["x"], "y": geom["y"], "question": Q[typ][0], "state": Q[typ][1],
                        "path": str(fp.relative_to(ROOT)), "sha256": hashlib.sha256(fp.read_bytes()).hexdigest()})
        bg.save(out / f"p{k:02d}_{typ}_bg.png", optimize=True)   # background-only control
    # Record the generated image hashes and pair metadata.
    (out / "manifest.jsonl").write_text("\n".join(json.dumps(m) for m in man) + "\n"); print(len(man))
if __name__ == "__main__": main()
