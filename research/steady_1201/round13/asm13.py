"""ROUND 13 assembly: bench trades (round-5 bench, regenerated) -> per-setup DAILY series under three cost views, plus the
in-play momentum rows of rounds 9/10 (committed trades; CHECK/T2 only - their FIT trades were never committed, so FIT
enters only through the committed FIT summary statistics).

Cost views (R = stop units; net = gross - cost):
  LIVE    LIVE-L (round4 common.livel; stop exit -> stop cell, other exits -> market cell)            [official]
  LR8S    LR8 2026 fees + half the per-symbol median quoted spread per market-taking side (round4 common.lr8s)
  P11HI   PROPOSAL ONLY (round 11/12, not approved): the round-12 mapping for bench rows without a separate spread =
          LR8S + (16.088 bps + 3 bps on stop exits) / stop width.                                       [info]
  In-play rows (rounds 9/10): LIVE = committed R; LR8S = committed R_lr8; P11HI = round-12 rescore formula
          (net + b x w - A x (1 + hedged) - 5 bps path-exit slip) / w.
Splits: FIT = 2024-10 + 2025-03..09; CHECK = 2025-10-01..2026-11-04 (bench frames end 11-04, so in-play rows'
2026-11-05..11-25 are dropped to keep one day set); T2 = 2023-01-03..2024-09-13 (bench T2 end). The locked block
2024-11-01..2025-02-28 is never read (asserted).
Outputs (scratch, not committed): <S>/daily.pkl = {split: {"days", "spy_oc", "cnt", "LIVE", "LR8S", "P11HI", "cap{k}_*"}},
<S>/meta.pkl (setup side / family / active). FIT outcomes only are printed.
    python asm13.py <fc dir> <t2 dir> <out dir>
Educational only - not financial advice."""
import json
import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
S1 = HERE.parent
sys.path.insert(0, str(S1 / "round4")); sys.path.insert(0, str(S1 / "round6"))
sys.path.insert(0, str(S1.parents[1] / "research" / "history2y"))
import common as r4  # noqa: E402
import r6lib as R6  # noqa: E402

P11 = json.load(open(S1 / "round11/out/params11.json"))["hi_rt_bps"]
LOCK = ("2024-11-01", "2025-02-28")
CAPS = (1, 2, 3, 5)
INPLAY = ["R9A", "R9D", "R9E", "R9F", "R10A", "R10B", "R10C", "R10D", "R10E", "R10F"]   # momentum rows (R9B/R9C = fades)


def split_of(d):
    s = pd.Series(d).astype(str).to_numpy()
    out = np.full(len(s), "", object)
    out[(s >= "2024-10-01") & (s <= "2024-10-31")] = "FIT"
    out[(s >= "2025-03-01") & (s <= "2025-09-30")] = "FIT"
    out[(s >= "2025-10-01") & (s <= "2026-11-04")] = "CHECK"
    out[(s >= "2023-01-03") & (s <= "2024-09-13")] = "T2"
    assert not ((s >= LOCK[0]) & (s <= LOCK[1])).any(), "locked block row found"
    return out


def costs(A):
    p, w, k = A.entry.to_numpy(float), A.w_bps.to_numpy(float), A.kind.to_numpy()
    stop = (k == 1).astype(int)
    A["c_LIVE"] = r4.livel(p, w, stop)
    A["c_LR8S"] = r4.lr8s(A.symbol.to_numpy(), p, w, stop, A.side.to_numpy(), False)
    A["c_P11HI"] = A.c_LR8S + (P11 + 3.0 * stop) / w
    for v in ("LIVE", "LR8S", "P11HI"):
        A[f"n_{v}"] = A.gross - A[f"c_{v}"]
    return A


def inplay():
    """rows of rounds 9/10 for CHECK and T2 under the three views (round-12 formula for P11HI)."""
    out = []
    for rnd in ("round9", "round10"):
        for sp in ("CHECK", "T2"):
            T0 = pd.read_csv(S1 / f"{rnd}/out/trades_{sp}.csv.gz")
            res = json.load(open(S1 / f"{rnd}/out/results_{sp}.json"))["configs"]
            for cfg in sorted(T0.cfg.unique()):
                if cfg not in INPLAY:
                    continue
                T = T0[T0.cfg == cfg].reset_index(drop=True)
                bw_all = (T.net_lr8 - T.net).to_numpy()
                bw_stock = R6.bterm(T.px.to_numpy()) * T.w.to_numpy()
                hedged = np.abs(bw_all - bw_stock) > 1e-3
                rule = res[cfg]["cfg"].get("rule", "")
                path = rule.startswith("TR") or rule in ("ST", "VW", "VWTR2")
                slip = np.where(path & (T.x.to_numpy() < 385), 5.0, 0.0) if "x" in T else np.zeros(len(T))
                U = pd.DataFrame({"setup": cfg, "date": T.date.astype(str), "side": T.side.astype(int), "tod": T.g,
                                  "n_LIVE": T.R, "n_LR8S": T.R_lr8,
                                  "n_P11HI": (T.net.to_numpy() + bw_all - P11 * (1 + hedged) - slip) / T.w.to_numpy()})
                out.append(U)
    U = pd.concat(out, ignore_index=True)
    U["split"] = split_of(U.date)
    return U[U.split != ""]


def daily_mats(A, days, setups, cap=None):
    B = A
    if cap:
        B = A.sort_values(["setup", "date", "tod"], kind="mergesort")
        B = B[B.groupby(["setup", "date"]).cumcount() < cap]
    out = {"cnt": B.groupby(["date", "setup"]).size().unstack().reindex(index=days, columns=setups).fillna(0.0)}
    for v in ("LIVE", "LR8S", "P11HI"):
        out[v] = B.groupby(["date", "setup"])[f"n_{v}"].sum().unstack().reindex(index=days, columns=setups).fillna(0.0)
    return out


def main(fc, t2, S):
    inv = pd.read_csv(HERE / "out" / "inventory.csv").query("covered")
    A = pd.concat([pd.read_parquet(p) for p in sorted(Path(fc).glob("tr_*.parquet"))] +
                  [pd.read_parquet(p) for p in sorted(Path(t2).glob("t2_tr_*.parquet"))], ignore_index=True)
    A["date"] = A.date.astype(str)
    A["split"] = split_of(A.date)
    A = costs(A[A.split != ""].reset_index(drop=True))
    import lib
    lib.DATA = Path("/home/user/MCF/research/history2y/data")
    D = lib.daily()
    spy = D[D.symbol == "SPY"].assign(oc=lambda x: (x.close / x.open - 1) * 100)
    spy = dict(zip(spy.date.astype(str), spy.oc))
    T2D = pd.read_parquet(Path(t2) / "t2_daily.parquet")
    s2 = T2D[T2D.symbol == "SPY"]
    spy.update(dict(zip(s2.date.astype(str), (s2.close_d / s2.open_d - 1) * 100)))
    # sessions per split = SPY sessions of the bench (FIT / CHECK: 2-year frames; T2: SIP bars)
    sess = sorted(k for k in spy)
    IP = inplay()
    setups = sorted(inv.setup) + INPLAY
    out = {}
    for sp in ("FIT", "CHECK", "T2"):
        days = [d for d in sess if split_of([d])[0] == sp]
        a = A[A.split == sp]
        ip = IP[IP.split == sp]
        ip = ip[ip.date.isin(days)]
        B = pd.concat([a[["setup", "date", "tod", "side", "n_LIVE", "n_LR8S", "n_P11HI"]], ip], ignore_index=True)
        rec = {"days": days, "spy_oc": pd.Series([spy[d] for d in days], index=days)}
        rec.update(daily_mats(B, days, setups))
        for k in CAPS:
            for kk, v in daily_mats(B, days, setups, cap=k).items():
                rec[f"cap{k}_{kk}"] = v
        rec["dropped_inplay_days"] = int((IP.split == sp).sum() - len(ip))
        out[sp] = rec
        print(sp, "days", len(days), "bench trades", len(a), "setups with trades", a.setup.nunique(), "in-play trades", len(ip),
              flush=True)
    meta = inv.set_index("setup")[["side", "family", "active", "account", "geom"]].copy()
    for c in INPLAY:
        meta.loc[c] = ["mixed", "INPLAY", True, "research", "inplay"]
    pickle.dump(out, open(Path(S) / "daily.pkl", "wb"))
    pickle.dump(meta, open(Path(S) / "meta.pkl", "wb"))
    f = A[A.split == "FIT"]
    print("FIT bench gross / LIVE / LR8S / P11HI net per trade:", *(round(float(f[c].mean()), 4) for c in
                                                                    ("gross", "n_LIVE", "n_LR8S", "n_P11HI")))
    print("rows per split:", A.groupby("split").size().to_dict())   # CHECK / T2 outcomes not printed


if __name__ == "__main__":
    main(*sys.argv[1:4])
