"""HOUSE-MONEY lock-in log: journal-only forward shadow (owner MCF Board 2026-12-01 "HOUSE-MONEY = shadow (lock-in
log)"; research/lockin_1130 LOCK-SHADOW). Rule frozen 2026-12-01 - see RULE.md (sha256 in RULE.sha256).

    python research/forward/lockin/shadow.py --date YYYY-MM-DD [--date ...]   # after the close; idempotent per date
    python research/forward/lockin/shadow.py --score                          # status; verdict once >= 20 sessions

Per account and session (Testing H/G/A-F; Gen and Graveyard not logged), from the runner's own ~1-minute marks
(polls/<date>/*.jsonl.gz: realised + open R after costs) and the journal:
- H1 house-money lock: once the day's MTM (realised + open R) first reaches +3R, a new lot is taken only while the open
  post-trigger lots + 1 <= the day's banked (closed) R at its entry; the others are logged as would-skip.
- L3 give-back flatten: armed once MTM >= +3R; when MTM later falls to <= 50% of the day's peak, every open lot is
  logged as flattened at the next poll mark (priced with the LIVE-L market-exit cost) and later entries as would-skip.
Nothing is skipped or flattened live. Also written per account-day: the same-time placebo grids (the block / flatten
action at every 5-minute mark 09:45..15:50) used by the score's controls. Educational only - not financial advice.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parents[2]))
import fwdlib as F  # noqa: E402

LOTS, DAYS = HERE / "lots", HERE / "days.csv"
FROZEN = "2026-12-01"
FIRST = "2026-12-02"
SESSIONS = 20
X = 3.0                     # owner: "once day R >= +3R" (= 0.25 x Primary's FIT daily sd in lockin_1130)
GIVEBACK = 0.5
GRID = list(range(585, 951, 5))      # 09:45 .. 15:50
ACCOUNTS = F.ARENA8
DCOLS = ["date", "acct", "lots", "day_R", "peak_mtm", "polls", "h1_trigger", "h1_skipped", "h1_dR", "l3_armed",
         "l3_fire", "l3_flat", "l3_blocked", "l3_dR", "day_R_h1", "day_R_l3", "grid_block", "grid_flat", "half_day",
         "status", "frozen"]


def hhmm(m) -> str:
    if m is None or not np.isfinite(m):
        return ""
    m = int(m)
    return f"{m // 60:02d}:{m % 60:02d}"


class Day:
    def __init__(self, lots: pd.DataFrame, P: pd.DataFrame, L: pd.DataFrame):
        self.j = lots.sort_values(["em", "id"]).reset_index(drop=True)
        self.em, self.xm = self.j.em.to_numpy(float), self.j.xm.fillna(1e9).to_numpy(float)
        self.r = self.j.R.fillna(0.0).to_numpy(float)
        self.P = P
        self.ser = F.lot_mark_series(self.j, L)
        self.cost = np.array([F.livel_cost_r(e, b, "market") for e, b in zip(self.j.entry, self.j.stop_bps)])
        self.mtm = (P.rr + P.ur).to_numpy(float) if len(P) else np.array([])
        self.tm = P.tm.to_numpy(float) if len(P) else np.array([])

    def flat_value(self, i: int, m: float) -> float:
        """after-cost value of lot i flattened at the first poll mark at or after minute m (original R when the lot
        had closed by then or has no mark)."""
        if self.xm[i] <= m:
            return self.r[i]
        s = self.ser.get(i)
        if s is None:
            return self.r[i]
        k = np.searchsorted(s[0], m, side="left")
        if k >= len(s[0]):
            return self.r[i]
        return float(s[1][k] - self.cost[i])

    def h1(self, t: float | None) -> np.ndarray:
        """skip mask of the house-money lock triggered at poll minute t."""
        skip = np.zeros(len(self.r), bool)
        if t is None:
            return skip
        post = []
        for i in range(len(self.r)):
            if self.em[i] <= t + 0.999:
                continue
            m = self.em[i]
            banked = float(sum(self.r[q] for q in range(i) if not skip[q] and self.xm[q] <= m))
            nopen = sum(1 for q in post if self.xm[q] > m)
            if nopen + 1 <= banked:
                post.append(i)
            else:
                skip[i] = True
        return skip

    def flatten(self, t: float) -> tuple[np.ndarray, np.ndarray]:
        """(new R per lot, action per lot: 0 keep, 1 flattened, 2 blocked) for the L3 action at minute t."""
        R, act = self.r.copy(), np.zeros(len(self.r), int)
        for i in range(len(R)):
            if self.em[i] <= t + 0.999 and self.xm[i] > t + 1:
                R[i] = self.flat_value(i, t + 1)
                act[i] = 1
            elif self.em[i] >= t + 1:
                R[i] = 0.0
                act[i] = 2
        return R, act


def triggers(mtm: np.ndarray, tm: np.ndarray) -> tuple[float | None, float | None, float]:
    """(H1 / L3 arm minute, L3 fire minute, peak MTM)."""
    if not len(mtm):
        return None, None, float("nan")
    w = np.flatnonzero(mtm >= X)
    arm = float(tm[w[0]]) if len(w) else None
    fire, pk, armed = None, -np.inf, False
    for v, m in zip(mtm, tm):
        pk = max(pk, v)
        armed = armed or v >= X
        if armed and v <= GIVEBACK * pk:
            fire = float(m)
            break
    return arm, fire, float(np.max(mtm))


def run_acct(day: str, acct: str, lots: pd.DataFrame) -> tuple[dict, pd.DataFrame]:
    P, L = F.polls(acct, day)
    D = Day(lots, P, L)
    arm, fire, peak = triggers(D.mtm, D.tm)
    h1 = D.h1(arm)
    if fire is not None:
        l3R, act = D.flatten(fire)
    else:
        l3R, act = D.r.copy(), np.zeros(len(D.r), int)
    gb = [round(-float(D.r[D.em >= g + 1].sum()), 3) for g in GRID]
    gf = [round(float(D.flatten(g)[0].sum() - D.r.sum()), 3) for g in GRID]
    out = D.j[["id", "strategy", "symbol", "side", "em", "xm", "R"]].copy()
    out.insert(0, "acct", acct)
    out.insert(0, "date", day)
    out["h1_skip"] = h1.astype(int)
    out["l3_act"] = act
    out["l3_R"] = np.round(l3R, 4)
    out["mark_n"] = [len(D.ser.get(i, ([], []))[0]) for i in range(len(out))]
    dayR = float(D.r.sum())
    row = dict(date=day, acct=acct, lots=len(D.r), day_R=round(dayR, 3), peak_mtm=round(peak, 3) if np.isfinite(peak) else "",
               polls=len(D.tm), h1_trigger=hhmm(arm), h1_skipped=int(h1.sum()), h1_dR=round(-float(D.r[h1].sum()), 3),
               l3_armed=hhmm(arm), l3_fire=hhmm(fire), l3_flat=int((act == 1).sum()), l3_blocked=int((act == 2).sum()),
               l3_dR=round(float(l3R.sum() - dayR), 3), day_R_h1=round(dayR + float(-D.r[h1].sum()), 3),
               day_R_l3=round(float(l3R.sum()), 3), grid_block=json.dumps(gb), grid_flat=json.dumps(gf),
               half_day=int(F.is_half_day(day)),
               status=("done" if lots.R.notna().all() and len(D.tm) >= 30 else
                       "partial: open lots" if len(D.tm) >= 30 else "no poll marks (not scored)"), frozen=FROZEN)
    return row, out


def run(day: str, fetch: bool = True) -> list[dict]:
    F.assert_open(day)
    if fetch:
        F.fetch_branches([F.BRANCHES[a] for a in ACCOUNTS])
    t = F.live_lots(day, ACCOUNTS)
    rows, lots = [], []
    for acct in ACCOUNTS:
        g = t[t.acct == acct] if len(t) else t
        if g.empty:
            rows.append(dict(date=day, acct=acct, lots=0, status="no trades", frozen=FROZEN))
            continue
        r, o = run_acct(day, acct, g)
        rows.append(r)
        lots.append(o)
    F.upsert(DAYS, DCOLS, rows, day)
    if lots:
        LOTS.mkdir(exist_ok=True)
        pd.concat(lots).to_csv(LOTS / f"{day}.csv.gz", index=False)
    return rows


# ------------------------------------------------------------------------------------------------ score
def _first_n(lt: pd.DataFrame, removed: int) -> float:
    """First-N lot cap with the same lot count removed: one N per account over the window. Delta R."""
    if removed <= 0:
        return 0.0
    lt = lt.sort_values(["date", "em"])
    rank = lt.groupby("date").cumcount()
    best = None
    for n in range(int(rank.max()) + 2, -1, -1):
        cut = rank >= n
        if cut.sum() >= removed:
            best = -float(lt.R[cut].sum())
            break
    return best if best is not None else 0.0


def score(start: str = FIRST, draws: int = 500, seed: int = 1201) -> dict:
    d = pd.read_csv(DAYS, dtype={"date": str})
    d = d[(d.date >= start) & d.status.fillna("").str.startswith("done")]
    ses = sorted(d.date.unique())
    rng = np.random.default_rng(seed)
    fs = [LOTS / f"{s}.csv.gz" for s in ses if (LOTS / f"{s}.csv.gz").exists()]
    lt = pd.concat([pd.read_csv(f, dtype={"date": str}) for f in fs], ignore_index=True) if fs else pd.DataFrame()
    if len(lt):
        lt = lt.merge(d[["date", "acct"]], on=["date", "acct"])
    out = {"window": f"{start}..", "sessions": len(ses), "account_days": int(len(d))}
    for scope, accts in (("primary", ["primary"]), ("pooled", ACCOUNTS)):
        dd = d[d.acct.isin(accts)]
        ll = lt[lt.acct.isin(accts)] if len(lt) else lt
        res = {}
        for rule, col, gcol in (("H1", "h1_dR", "grid_block"), ("L3", "l3_dR", "grid_flat")):
            dR = dd[col].astype(float)
            fired = dd[rule.lower() + ("_trigger" if rule == "H1" else "_fire")].fillna("") != ""
            base, after = dd.day_R.astype(float), dd.day_R.astype(float) + dR
            # same-day random: the same action at a random grid minute of every fired account-day
            sims = []
            for _ in range(draws):
                s = 0.0
                for _, r in dd[fired].iterrows():
                    s += float(rng.choice(json.loads(r[gcol])))
                sims.append(s)
            sims = np.array(sims) if sims else np.zeros(1)
            red_sims = []
            for _ in range(min(draws, 200)):
                a = base.copy()
                for ix, r in dd[fired].iterrows():
                    a[ix] = base[ix] + float(rng.choice(json.loads(r[gcol])))
                red_sims.append(int((a < 0).sum()))
            # same-time placebo: the fired minutes applied to the account-days where the rule did not fire
            fm = [r[rule.lower() + ("_trigger" if rule == "H1" else "_fire")] for _, r in dd[fired].iterrows()]
            plac = []
            for _, r in dd[~fired].iterrows():
                g = json.loads(r[gcol])
                for m in fm:
                    mm = int(m[:2]) * 60 + int(m[3:])
                    plac.append(g[min(range(len(GRID)), key=lambda q: abs(GRID[q] - mm))])
            removed = int(ll.h1_skip.sum()) if rule == "H1" and len(ll) else int((ll.l3_act > 0).sum()) if len(ll) else 0
            share = removed / max(len(ll), 1)
            fn = sum(_first_n(ll[ll.acct == a], int(ll[ll.acct == a].h1_skip.sum() if rule == "H1" else
                                                    (ll[ll.acct == a].l3_act > 0).sum())) for a in accts) if len(ll) else 0.0
            win = ll[ll.R >= 0.5] if len(ll) else ll
            cut_w = int(win.h1_skip.sum()) if rule == "H1" and len(win) else int((win.l3_R < 0.5).sum()) if len(win) else 0
            per_day = dR.groupby(dd.date).sum()
            res[rule] = dict(fired_days=int(fired.sum()), dR=round(float(dR.sum()), 2), t_day=round(F.tstat(per_day), 2),
                             random_pct=round(float((sims < dR.sum()).mean() * 100), 1),
                             red_days=f"{int((base < 0).sum())} -> {int((after < 0).sum())}",
                             red_random_p5=float(np.percentile(red_sims, 5)) if red_sims else None,
                             constant_cut=round(-share * float(base.sum()), 2), first_n_cap=round(fn, 2),
                             placebo_excess_per_fired_day=round(float(dR[fired].mean() - np.mean(plac)), 3)
                             if fired.any() and plac else None,
                             winners_cut_share=round(cut_w / max(len(win), 1), 3), **F.one_big_day(per_day))
            r = res[rule]
            r["bars"] = dict(red_below_random_p5=r["red_random_p5"] is not None and int(r["red_days"].split(" -> ")[1]) < r["red_random_p5"],
                             not_below_constant=r["dR"] >= r["constant_cut"],
                             one_big_day=bool((r["best_share"] or 1) < 0.5),
                             winners=r["winners_cut_share"] <= 0.15 if rule == "H1" else True)
            r["reported_not_bars"] = "first-N cap and same-time placebo are shown beside the rule (lockin_1130: any R gain must beat them to be more than a size cut)"
        out[scope] = res
    ready = len(ses) >= SESSIONS
    for rule in ("H1", "L3"):
        ok = all(all(out[s][rule]["bars"].values()) for s in ("primary", "pooled"))
        out[f"{rule}_verdict"] = ("PASS (lock-in lever: a size cut on good days, not an edge)" if ok else "FAIL") \
            if ready else f"not scored ({len(ses)}/{SESSIONS} sessions)"
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", action="append", default=[])
    ap.add_argument("--score", action="store_true")
    a = ap.parse_args()
    for i, d in enumerate(a.date):
        for r in run(d, fetch=(i == 0)):
            print(json.dumps({k: v for k, v in r.items() if not k.startswith("grid_")}))
    if a.score:
        print(json.dumps(score(), indent=1, default=str))
    print("Educational only - not financial advice.")
