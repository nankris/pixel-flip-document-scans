"""Score pixel-flip pairs and write summary tables and a chart."""
import sys, json
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
from stats import bootstrap, fmt_ci
from common_io import load_jsonl
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
man = [json.loads(l) for l in open(ROOT / "data/pairs/manifest.jsonl")]
pairs = sorted({m["pair"] for m in man}); meta = {m["pair"]: m for m in man if m["truth"] == "yes"}
ARMS = ["d1", "d1-omni", "qwen3-vl-2b"]
R = {a: load_jsonl(ROOT / f"results/raw/{a}.jsonl") for a in ARMS}
def pair_table(a):
    rec, _ = R[a]; out = {}
    for p in pairs:
        A, B = rec.get(p + "_A_yes"), rec.get(p + "_B_no")
        if A and B:
            pa, pb = A["probs"]["yes"], B["probs"]["yes"]
            out[p] = {"pA": pa, "pB": pb, "predA": A["pred"], "predB": B["pred"], "dP": pa - pb, "okA": A["pred"] == "yes", "okB": B["pred"] == "no",
                      "flip": A["pred"] != B["pred"], "stuck_conf": A["pred"] == B["pred"] and min(max(A["probs"].values()), max(B["probs"].values())) >= 0.8,
                      "type": meta[p]["type"], "size": meta[p]["size"]}
    return out
T = {a: pair_table(a) for a in ARMS}
def arr(a, key, ps): return np.array([float(T[a][p][key]) for p in ps])
summ = {}
for a in ARMS:
    ps = sorted(T[a]); n = len(ps)
    if n < 5: continue
    pa = arr(a, "okA", ps) * arr(a, "okB", ps); it = np.concatenate([arr(a, "okA", ps), arr(a, "okB", ps)])
    s = {"n_pairs": n, "errors_logged": R[a][1],
         "item_acc": bootstrap(lambda i: np.concatenate([arr(a, "okA", ps)[i], arr(a, "okB", ps)[i]]).mean(), n),
         "pair_acc": bootstrap(lambda i: pa[i].mean(), n), "flip_rate": bootstrap(lambda i: arr(a, "flip", ps)[i].mean(), n),
         "mean_dP": bootstrap(lambda i: arr(a, "dP", ps)[i].mean(), n), "conf_moves_rate": bootstrap(lambda i: (arr(a, "dP", ps)[i] >= 0.2).mean(), n),
         "stuck_and_confident": int(arr(a, "stuck_conf", ps).sum()),
         "share_pred_yes": float(np.mean([T[a][p]["predA"] == "yes" for p in ps] + [T[a][p]["predB"] == "yes" for p in ps])),
         "by_type": {}, "by_size": {}}
    for key, grp in [("by_type", "type"), ("by_size", "size")]:
        for g in sorted({T[a][p][grp] for p in ps}):
            q = [p for p in ps if T[a][p][grp] == g]
            s[key][str(g)] = {"n": len(q), "pair_acc": float(np.mean([T[a][p]["okA"] and T[a][p]["okB"] for p in q])),
                              "flip_rate": float(np.mean([T[a][p]["flip"] for p in q])), "mean_dP": float(np.mean([T[a][p]["dP"] for p in q]))}
    summ[a] = s
def paired(a, b):
    ps = sorted(set(T[a]) & set(T[b])); x = arr(a, "okA", ps) * arr(a, "okB", ps) - arr(b, "okA", ps) * arr(b, "okB", ps)
    return {"n": len(ps), "diff": bootstrap(lambda i: x[i].mean(), len(ps)) if ps else None}
V = {}
def ok(a, n=30): return a in summ and summ[a]["n_pairs"] >= n
if ok("d1"):
    p, lo, hi = summ["d1"]["pair_acc"]; V["H1 d1 pair accuracy >= 60%"] = {"n": summ["d1"]["n_pairs"], "ci": summ["d1"]["pair_acc"], "verdict": "PASS" if lo >= 0.5 and p >= 0.6 else "FAIL" if hi < 0.6 else "INCONCLUSIVE"}
    p, lo, hi = summ["d1"]["mean_dP"]; V["H2 d1 mean dP >= 0.30"] = {"n": summ["d1"]["n_pairs"], "ci": summ["d1"]["mean_dP"], "verdict": "PASS" if lo > 0.15 and p >= 0.30 else "FAIL" if hi < 0.30 else "INCONCLUSIVE"}
if ok("d1") and ok("qwen3-vl-2b"):
    r = paired("d1", "qwen3-vl-2b"); p, lo, hi = r["diff"]; V["H3 pair-acc d1 - qwen > 0"] = {"n": r["n"], "ci": r["diff"], "verdict": "PASS" if lo > 0 else "FAIL" if hi < 0 else "INCONCLUSIVE"}
if ok("d1-omni"):
    p, lo, hi = summ["d1-omni"]["flip_rate"]; V["H4 d1-omni flip rate >= 50%"] = {"n": summ["d1-omni"]["n_pairs"], "ci": summ["d1-omni"]["flip_rate"], "verdict": "PASS" if lo >= 0.35 and p >= 0.5 else "FAIL" if hi < 0.5 else "INCONCLUSIVE"}
for h in ["H1 d1 pair accuracy >= 60%", "H2 d1 mean dP >= 0.30", "H3 pair-acc d1 - qwen > 0", "H4 d1-omni flip rate >= 50%"]:
    V.setdefault(h, {"verdict": "PENDING"})
ctrl = {}
for a in ARMS:
    c, _ = load_jsonl(ROOT / f"results/raw/{a}_controls.jsonl")
    if c:
        bg = [v for v in c.values() if v.get("control") == "background_only"]
        ctrl[a] = {"background_only_share_yes": float(np.mean([v["pred"] == "yes" for v in bg])) if bg else None, "n_bg": len(bg),
                   "blank": {v["type"]: round(v["probs"]["yes"], 3) for v in c.values() if v.get("control") == "blank"},
                   "label_only": {v["type"]: round(v["probs"]["yes"], 3) for v in c.values() if v.get("control") == "label_only"}}
json.dump({"arms": summ, "verdicts": V, "controls": ctrl}, open(ROOT / "results/summary.json", "w"), indent=1)
L = ["| model | pairs | item acc | pair acc (both right) | flip rate | mean ΔP | ΔP≥0.2 | stuck & confident | share 'yes' |", "|---|---|---|---|---|---|---|---|---|"]
for a, s in summ.items():
    L.append(f"| {a} | {s['n_pairs']} | {fmt_ci(s['item_acc'], True)} | {fmt_ci(s['pair_acc'], True)} | {fmt_ci(s['flip_rate'], True)} | {fmt_ci(s['mean_dP'], d=2)} | {fmt_ci(s['conf_moves_rate'], True)} | {s['stuck_and_confident']} | {s['share_pred_yes']:.0%} |")
L += ["", "| hypothesis | n pairs | estimate [95% CI] | verdict |", "|---|---|---|---|"]
for k, v in V.items(): L.append(f"| {k} | {v.get('n', '-')} | {fmt_ci(v['ci']) if 'ci' in v else '-'} | {v['verdict']} |")
(ROOT / "results/summary.md").write_text("\n".join(L) + "\n"); print("\n".join(L)); print(json.dumps(ctrl)[:1500])
for a, s in summ.items(): print(a, json.dumps(s["by_type"]))
if summ:
    types = sorted({m["type"] for m in man}); fig, ax = plt.subplots(figsize=(8, 4))
    for k, a in enumerate(summ):
        for j, t in enumerate(types):
            d = [T[a][p]["dP"] for p in T[a] if T[a][p]["type"] == t]
            ax.scatter(np.full(len(d), j + (k - 1) * 0.25) + np.random.default_rng(j).uniform(-0.06, 0.06, len(d)), d, s=12, label=a if j == 0 else None, alpha=.7)
    ax.axhline(0, color="gray", lw=.8); ax.axhline(1, color="gray", ls="--", lw=.8); ax.set_xticks(range(len(types))); ax.set_xticklabels(types, rotation=20, fontsize=8)
    ax.set_ylabel("ΔP = P(yes|fact present) − P(yes|fact absent)"); ax.set_ylim(-1.05, 1.05); ax.legend(fontsize=8); ax.set_title("Does confidence move when one fact changes? (ideal = +1)")
    fig.tight_layout(); fig.savefig(ROOT / "figures/deltaP_by_type.png", dpi=150); plt.close(fig)
