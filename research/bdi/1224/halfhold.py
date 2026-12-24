"""HALFHOLD-1224 scoring (rules frozen in HALFHOLD_PREREG.md; sha256 checked; pushed in c5822bf9fa before scoring).
Live only: 10 journals, run 1, identical signals once, R after costs on the LR8 basis (mcf.costs.cost_r_lr8).
Usage: python halfhold.py <scratch>. Educational only - not financial advice."""
import hashlib, sqlite3, sys
from pathlib import Path
import numpy as np, pandas as pd, yaml
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[2]
assert hashlib.sha256((HERE / "HALFHOLD_PREREG.md").read_bytes()).hexdigest() == (HERE / "HALFHOLD_PREREG.sha256").read_text().split()[0]
sys.path.insert(0, str(ROOT))
from mcf.costs import cost_r_lr8  # noqa: E402
S = Path(sys.argv[1]); TZ = "America/New_York"; HALF = ["2026-11-27", "2026-12-24"]
cfg = yaml.safe_load(open(ROOT / "config" / "default.yaml"))
fr = []
for a in ("p", "od", "ta", "tb", "tc", "td", "te", "tf", "gen", "gy"):
    x = pd.read_sql("select * from trades where run_id=1 and exit_time is not null", sqlite3.connect(S / a / "journal.db")); x["acct"] = a; fr.append(x)
T = pd.concat(fr, ignore_index=True)
T["et"] = pd.to_datetime(T.entry_time, utc=True, format="mixed").dt.tz_convert(TZ); T["xt"] = pd.to_datetime(T.exit_time, utc=True, format="mixed").dt.tz_convert(TZ)
T["k"] = T.et.dt.floor("min"); T = T.drop_duplicates(["strategy", "symbol", "side", "k"]).reset_index(drop=True)
T["R"] = cost_r_lr8(T, cfg).astype(float); T = T[np.isfinite(T.R)].copy()
T["hold"] = (T.xt - T.et).dt.total_seconds() / 60; T["half"] = T.date.isin(HALF)
fl = np.where(T.half, 12 * 60 + 55, 15 * 60 + 55); T["left"] = fl - (T.et.dt.hour * 60 + T.et.dt.minute)
out = []
def p(*a): out.append(" ".join(str(v) for v in a)); print(*a, flush=True)
p(f"HALFHOLD-1224 (Live, 10 journals run 1, dedup, LR8 basis): lots {len(T)}, sessions {T.date.nunique()} ({T.date.min()}..{T.date.max()}); configs 3")
# --- A ---
rows = []; FULLS = []
for h in HALF:
    full = T[(~T.half) & (T.date < h)]; med = full.groupby("strategy").hold.agg(["median", "size"]); LH = set(med[(med["size"] >= 10) & (med["median"] > 120)].index)
    H = T[T.date == h].copy(); H["lh"] = H.strategy.isin(LH); H["cls"] = H.strategy.isin(med[med["size"] >= 10].index)
    x = H[H.lh]; fx = full[full.strategy.isin(set(x.strategy))]
    p(f"{h}: lots {len(H)} (classified {int(H.cls.sum())}); LONG-HOLD setups {len(LH)} (traded today {x.strategy.nunique()}); skipped lots {len(x)} R {x.R.sum():+.2f} avg {x.R.mean():+.3f}; "
      f"other lots {len(H) - len(x)} avg {H[~H.lh].R.mean():+.3f}; flatten share skipped {(x.exit_reason == 'flatten').mean():.0%} / others {(H[~H.lh].exit_reason == 'flatten').mean():.0%}; "
      f"same setups on full days avg {fx.R.mean():+.3f} (n {len(fx)})")
    x = x.assign(h=h); rows.append(x)
    FULLS.append(fx.assign(h=h))
A = pd.concat(rows); F = pd.concat(FULLS)
c1 = len(A) >= 60 and A.R.mean() <= -0.10 and all(A[A.h == h].R.sum() < 0 for h in HALF)
# lot-weighted comparison: per setup-day, full-day mean of that setup, weighted by its half-day lots
fm = F.groupby(["h", "strategy"]).R.mean(); A["fullmean"] = [fm.get((h, s), np.nan) for h, s in zip(A.h, A.strategy)]
gap = (A.R - A.fullmean).mean(); c2 = gap <= -0.10
ps = A.groupby("strategy").R.agg(["size", "sum"]).sort_values("sum"); imp, wor = int((ps["sum"] < 0).sum()), int((ps["sum"] > 0).sum())
xl = A[A.strategy != ps.index[0]]; c3 = imp > wor and xl.R.mean() <= -0.05
p(f"A skip LONG-HOLD on half days: n {len(A)}, R {A.R.sum():+.2f}, avg {A.R.mean():+.3f} (saved {-A.R.sum():+.2f}R); by day " + ", ".join(f"{h} n {int((A.h == h).sum())} {A[A.h == h].R.sum():+.2f}R" for h in HALF) + f" -> bar 1 {'PASS' if c1 else 'FAIL'}")
p(f"   vs the same setups on full days (lot-weighted): half-day minus full-day {gap:+.3f}R -> bar 2 {'PASS' if c2 else 'FAIL'}")
p(f"   breadth: setups improved {imp} (saved {-ps[ps['sum'] < 0]['sum'].sum():+.2f}R) / worse {wor} (lost {ps[ps['sum'] > 0]['sum'].sum():+.2f}R); largest {ps.index[0][:60]} {ps['sum'].iloc[0]:+.2f}R ({int(ps['size'].iloc[0])}); w/o it avg {xl.R.mean():+.3f} -> bar 3 {'PASS' if c3 else 'FAIL'}")
p("   by account: " + ", ".join(f"{a} {g.R.sum():+.2f}/{len(g)}" for a, g in A.groupby("acct")))
p("   top setups: " + "; ".join(f"{s[:50]} {r['sum']:+.2f} ({int(r['size'])})" for s, r in ps.head(6).iterrows()) + " | best: " + "; ".join(f"{s[:50]} {r['sum']:+.2f} ({int(r['size'])})" for s, r in ps.tail(3).iterrows()))
p(f"B half size (descriptive): saved {-A.R.sum() / 2:+.2f}R")
# --- T ---
Fu = T[~T.half].copy(); med = Fu.groupby("strategy").hold.agg(["median", "size"]); LH = set(med[(med["size"] >= 10) & (med["median"] > 120)].index)
Fu = Fu[Fu.strategy.isin(LH)].copy(); Fu["late"] = Fu.left <= 175
cnt = Fu.groupby(["strategy", "late"]).size().unstack(fill_value=0); ok = cnt[(cnt.get(True, 0) >= 5) & (cnt.get(False, 0) >= 5)].index
Fu = Fu[Fu.strategy.isin(ok)]; base = Fu[~Fu.late].groupby("strategy").R.mean(); L = Fu[Fu.late].copy(); L["ex"] = L.R - L.strategy.map(base)
d = L.groupby("date").ex.agg(["sum", "size"]); mu = L.ex.mean(); se = np.sqrt(((d["sum"] - d["size"] * mu) ** 2).sum()) / len(L); t = mu / se
c4 = mu <= -0.05 and t <= -2.0 and len(d) >= 20
p(f"T full days, LONG-HOLD setups with >= 5 lots each side ({len(ok)} setups): late (<= 175 min left) n {len(L)} on {len(d)} sessions avg {L.R.mean():+.3f} vs early n {int((~Fu.late).sum())} avg {Fu[~Fu.late].R.mean():+.3f}; "
  f"within-setup excess {mu:+.3f}R, day t {t:+.2f}; w/o worst day {L[L.date != d['sum'].idxmin()].ex.mean():+.3f}; setups late-worse {int((L.groupby('strategy').ex.mean() < 0).sum())} / better {int((L.groupby('strategy').ex.mean() > 0).sum())} -> bar 4 {'PASS' if c4 else 'FAIL'}")
nm = (c1 + c2 + c3 >= 3) and mu < 0 and t <= -1.0
p(f"HALFHOLD-1224 PASS {c1 and c2 and c3 and c4}; NEAR-MISS {(not (c1 and c2 and c3 and c4)) and nm}")
p("Educational only - not financial advice.")
(HERE / "halfhold_out.txt").write_text("\n".join(out) + "\n")
