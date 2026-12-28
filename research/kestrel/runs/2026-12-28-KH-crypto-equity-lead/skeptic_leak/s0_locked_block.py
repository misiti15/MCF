"""KH-03 skeptic (LEAK) step 0: locked-block and split-separation checks. Educational only - not financial advice.
Reads only footers / key columns. Locked block = 2024-11-01..2025-02-28: nothing may be dated before 2025-03-01.
"""
import glob, json, os, sys
import numpy as np, pandas as pd, pyarrow.parquet as pq

S = sys.argv[1] if len(sys.argv) > 1 else "/home/user/kh03-scratch"
LOCK_END = pd.Timestamp("2025-03-01", tz="UTC")
out = {}

def footer(path, col):
    f = pq.ParquetFile(path); md = f.metadata; i = f.schema_arrow.names.index(col)
    mins = [md.row_group(r).column(i).statistics.min for r in range(md.num_row_groups)]
    maxs = [md.row_group(r).column(i).statistics.max for r in range(md.num_row_groups)]
    return min(mins), max(maxs)

# 1. crypto parquet (both copies): footer only
cr = {}
for sub in ("crypto_full", "scout/crypto_full"):
    lo_all, hi_all = None, None
    for f in sorted(glob.glob(f"{S}/{sub}/*.parquet")):
        lo, hi = footer(f, "t")
        lo, hi = pd.Timestamp(lo), pd.Timestamp(hi)
        lo_all = lo if lo_all is None or lo < lo_all else lo_all
        hi_all = hi if hi_all is None or hi > hi_all else hi_all
    cr[sub] = {"files": len(glob.glob(f"{S}/{sub}/*.parquet")), "min": str(lo_all), "max": str(hi_all),
               "ok": bool(lo_all >= LOCK_END)}
out["crypto_parquet"] = cr
# 2. scout crypto json sample files: file names carry the date; check names only, then min t inside
js = sorted(glob.glob(f"{S}/scout/crypto/*.json"))
names_ok = all(os.path.basename(f)[5:15] >= "2025-03-01" for f in js)
tmin = None
if names_ok:
    for f in js:
        j = json.load(open(f))
        for k, v in (j.get("bars") or j).items():
            for b in v:
                tmin = b["t"] if tmin is None or b["t"] < tmin else tmin
out["scout_crypto_json"] = {"files": len(js), "names_ok": names_ok, "min_t": tmin, "ok": bool(names_ok and tmin >= "2025-03-01")}
# 3. packs: per-session meta footers written by the builder + file names of every reduced grid
metas = [json.load(open(f)) for f in sorted(glob.glob(f"{S}/meta/20*.json"))]
out["pack_meta"] = {"n": len(metas), "min_footer_utc": min(m["footer_min_utc"] for m in metas),
                    "max_footer_utc": max(m["footer_max_utc"] for m in metas),
                    "first_session": min(m["session"] for m in metas), "last_session": max(m["session"] for m in metas)}
for sub in ("bars", "daily", "catraw"):
    fs = sorted(os.path.basename(f) for f in glob.glob(f"{S}/{sub}/*"))
    out[f"{sub}_files"] = {"n": len(fs), "first": fs[0], "last": fs[-1], "ok": fs[0][:10] >= "2025-03-01"}
sp = sorted(glob.glob(f"{S}/scout/packs/*.parquet"))
lo = [pd.Timestamp(footer(f, "ts")[0]) for f in sp]
out["scout_packs"] = {"n": len(sp), "first": os.path.basename(sp[0]), "min_footer": str(min(lo)), "ok": bool(min(lo) >= LOCK_END)}
out["raw_dir"] = sorted(os.listdir(f"{S}/raw"))[:5] if os.path.isdir(f"{S}/raw") else None
# 4. assets list: any asset the builder could have downloaded dated in the locked block?
a = json.load(open(f"{S}/meta/assets.json"))
out["asset_tags"] = {"n_tags": len(a), "first": min(a), "last": max(a),
                     "any_tag_before_2025_03": any(t.split("-", 1)[1] < "2025-03" for t in a)}
# 5. tables: session range per split file
tb = {}
for stem in ("shocks", "rows", "placebo", "placebo_minutes", "catalogue", "priors", "sigma"):
    for sfx in ("", "_dev", "_holdout"):
        p = f"{S}/{stem}{sfx}.parquet"
        cols = pq.ParquetFile(p).schema_arrow.names
        key = "parent_session" if "parent_session" in cols else "session"
        use = [key, "split"] + (["session"] if key != "session" and "session" in cols else []) + \
              (["placebo_session"] if "placebo_session" in cols else [])
        d = pd.read_parquet(p, columns=list(dict.fromkeys(use)))
        r = {"rows": len(d), "min": d[key].min(), "max": d[key].max(), "splits": sorted(d.split.unique())}
        for c in ("session", "placebo_session"):
            if c in d.columns and c != key:
                r[f"{c}_min"], r[f"{c}_max"] = d[c].min(), d[c].max()
                r[f"{c}_not_before_parent"] = int((d[c] >= d[key]).sum())
        tb[f"{stem}{sfx}"] = r
out["tables"] = tb
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "s0_locked_block.json"), "w"), indent=1, default=str)
print(json.dumps(out, indent=1, default=str))
