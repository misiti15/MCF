"""Verifier for T1 + T2: unpack the capsules, run the four checks, recount borrow and the release packs, merge to results.json.
usage: check.py <scratch> [--reuse]   (--reuse: keep earlier part outputs in <scratch>/verify_t12/out). The unpacked copies are deleted.
Educational only - not financial advice."""
import json, shutil, sqlite3, subprocess, sys, tarfile
from pathlib import Path
import pandas as pd, pyarrow.parquet as pq, zstandard
S = Path(sys.argv[1]); H = Path(__file__).parent; W = S / "verify_t12"; X = W / "x"; O = W / "out"; O.mkdir(parents=True, exist_ok=True); NY = "America/New_York"
PART = {"capsule": "check_capsule.py", "github": "check_github.py", "t2": "check_t2.py", "extra": "check_extra.py"}
if "--reuse" not in sys.argv:
    for f in sorted((S / "capsules").glob("capsule-*.tar.zst")):
        with open(f, "rb") as h, tarfile.open(fileobj=zstandard.ZstdDecompressor(max_window_size=2**31).stream_reader(h), mode="r|") as t: t.extractall(X / f.name[8:18], filter="data")
    for k, s in PART.items(): subprocess.run([sys.executable, str(H / s), str(S), str(O / f"{k}.json")], check=True, stdout=subprocess.DEVNULL)
R = {"note": "Educational only - not financial advice. Verification of INFRA measurements; no match, gate or R figure computed; 0 configurations scored."} | {k: json.loads((O / f"{k}.json").read_text()) for k in PART}
# borrow: that morning's universe.csv flags vs what live did, every short decision that reached the borrow check
I = json.loads((S / "t1_capsule/inputs.json").read_text()); Q = pd.read_parquet(S / "tables/quotes.parquet"); Q["day"] = Q.t.str[:10]; f = lambda s: s.astype(str).str.lower().isin(["true", "1"]); n = b = 0; miss = []
for d in sorted(I):
    for a, u in I[d]["universe"].items():
        if a == "graveyard" or not u: continue
        x = pd.read_csv(S / "t1_capsule/universe" / u["file"], keep_default_na=False).set_index("symbol"); ok = f(x.shortable) & f(x.easy_to_borrow); s = Q[(Q.day == d) & (Q.account == a) & (Q.side == -1)]
        e = s.why.fillna("").str.contains("ETB"); s = s[e | s.bid.notna() | (s.status == "submitted")]; live = ~s.why.fillna("").str.contains("ETB"); bad = ok.reindex(s.sym).to_numpy() != live.to_numpy(); n += len(s); b += int(bad.sum()); miss += s[bad][["t", "sym"]].values.tolist()
R["borrow_from_universe_csv"] = {"short_decisions": n, "disagree": b, "which": miss, "sessions": len(I)}
# last bar of every release pack of the quote era
L = {}
for d in sorted(I):
    p = S / f"packs/1min-{d}.parquet"
    if p.exists(): t = pd.DatetimeIndex(pq.read_table(p, columns=["ts"]).to_pandas().ts).tz_convert(NY); L[d] = [t.max().strftime("%H:%M"), int(t.strftime("%H:%M").nunique()) if len(t) else 0]
R["release_pack_last_bar"] = L; R["release_packs_partial"] = [d for d, v in L.items() if v[0] < "15:59" and d != "2026-11-27"]
# orders before the quote log by journal run id
k = {}
for a in "primary testing testing2 gen livelab explore1 testingd testinge testingf".split():
    for r, m in sqlite3.connect(f"file:{S}/tables/{a}.db?mode=ro", uri=True).execute("select r.kind,count(*) from orders o join runs r on r.id=o.run_id where substr(o.created_at,1,10)<'2026-11-18' group by 1"): k[r] = k.get(r, 0) + m
R["orders_pre_1118_by_run_kind"] = k
(H / "results.json").write_text(json.dumps(R, indent=1, default=str)); shutil.rmtree(X, ignore_errors=True)
print({k: R[k] for k in ("borrow_from_universe_csv", "release_packs_partial", "orders_pre_1118_by_run_kind")}, L)
