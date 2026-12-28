"""B20 panel sanity checks (no outcome statistics). Usage: B20_DATA=<dir> python check_panel.py
 1. bar alignment: SPY 5-minute bars rebuilt independently from the raw 1-minute pack (wall-clock resample) match the panel exactly
    (one EDT session, one EST session, one March 2025 session, one clock-mismatch-week session);
 2. no locked dates: no panel, previous-close date, daily-return date or March proxy file falls in 2024-11-01..2025-02-28;
    March 2025 panels use only March 2025 dates;
 3. no look-ahead in adv / atr / pc: prev < session and = the previous built session; newest daily-return date = prev; pc matches the
    PREVIOUS session's last panel close (not the session's own); adv / atr / pc recomputed from the raw daily pack with rows < session
    match, and the same recompute INCLUDING the session's own daily bar does not.
Educational only - not financial advice."""
import glob, json, os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_panel as B
OUT = os.environ["B20_DATA"]; RES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results")
days = sorted(os.path.basename(f)[:10] for f in glob.glob(f"{OUT}/panel/*.npz"))
L = lambda d: np.load(f"{OUT}/panel/{d}.npz", allow_pickle=False)
J = json.load(open(f"{OUT}/catalog.json")); rep = {}
os.makedirs(f"{OUT}/chk", exist_ok=True)
J2, _ = B.catalog()


def check1():
    out = {}
    for day in ["2025-06-17", "2026-01-14", "2025-03-12", "2025-10-28"]:
        z = L(day); t = f"{OUT}/chk/{day}.m"; m = B.pull(J2[day][1], f"1min-{day}.parquet", t); os.remove(t)
        s = m[m.symbol == "SPY"].copy(); s.index = s.ts.dt.tz_convert("America/New_York").dt.tz_localize(None)
        r = s.resample("5min", origin=pd.Timestamp(day + " 09:30"), closed="left", label="left").agg(dict(open="first", high="max", low="min", close="last", volume="sum"))
        r = r[(r.index >= day + " 09:30") & (r.index < day + " 16:00")]; assert len(r) == 78 and str(r.index[4].time()) == "09:50:00"
        i = list(z["sym"]).index("SPY"); d = max(float(np.nanmax(np.abs(z[q][i] - r[c].to_numpy("f4")))) for q, c in zip("ohlcv", ["open", "high", "low", "close", "volume"]))
        first950 = float(s[s.index >= day + " 09:50"].open.iloc[0])
        assert d == 0, (day, d); assert abs(z["o"][i, 4] - np.float32(first950)) == 0 and abs(z["c"][i, 77] - np.float32(s.close.iloc[-1])) == 0
        out[day] = dict(max_abs_diff=d, bar4_open=float(z["o"][i, 4]), raw_0950_open=first950, utc_of_bar0=str(s.ts.iloc[0]))
    return out


def check2():
    n = 0
    for d in days:
        assert not B.locked(d); z = L(d); dd = [x for x in z["d_dates"] if x]; prev = str(z["prev"])
        assert not B.locked(prev) and not any(B.locked(x) for x in dd), d
        if d.startswith("2025-03"): assert int(z["mar25"]) == 1 and prev >= "2025-03-03" and min(dd) >= "2025-03-03", d
        else: assert int(z["mar25"]) == 0
        n += 1
    mf = sorted(os.listdir(f"{OUT}/mar25_daily")); assert all(f.startswith("2025-03") for f in mf)
    for f in mf: assert (pd.read_parquet(f"{OUT}/mar25_daily/{f}").date == f[:10]).all()
    assert not any(B.locked(x) for x in J["listed"]) and not any(m[-7:] in ("2024-11", "2024-12", "2025-01", "2025-02") for m in B.MONTHS)
    src = open(B.__file__).read(); assert "1day-2025-03" not in src
    return dict(panels_checked=n, mar25_daily_files=len(mf), first_after_block=min(d for d in days if d > "2025-01-01"), last_before_block=max(d for d in days if d < "2025-01-01"))


def check3():
    listed = J["listed"]; out = dict(pc_vs_prev_panel_close={}); k = 0; worst = 0
    for a, b in zip(days[:-1], days[1:]):
        z = L(b); prev = str(z["prev"]); dd = [x for x in z["d_dates"] if x]
        assert prev < b and max(dd) == prev and dd == sorted(dd), b
        assert prev == listed[listed.index(b) - 1] or b == "2025-03-04" or (b > "2025-01-01" and a < "2025-01-01"), (b, prev)   # previous listed session
        if prev != a: continue
        y = L(a)
        if int(y["truncated"]) or int(y["half_day"]): continue
        ia = {s: i for i, s in enumerate(y["sym"])}; ix = [(ia[s], j) for j, s in enumerate(z["sym"]) if s in ia]; ia_, ib_ = map(np.array, zip(*ix))
        ca = y["c"][ia_]; lastc = np.array([r[~np.isnan(r)][-1] for r in ca]); own = z["c"][ib_]; ownc = np.array([r[~np.isnan(r)][-1] for r in own])
        e_prev = np.nanmedian(np.abs(z["pc"][ib_] / lastc - 1)); e_own = np.nanmedian(np.abs(z["pc"][ib_] / ownc - 1)); worst = max(worst, e_prev)
        assert e_prev < 0.0015 and e_prev < e_own, (b, e_prev, e_own); k += 1
        if b in ("2024-09-17", "2025-03-12", "2025-06-17", "2026-12-24"): out["pc_vs_prev_panel_close"][b] = dict(median_abs_diff_vs_prev_session_last_bar=float(e_prev), vs_own_session_last_bar=float(e_own))
    out["session_pairs_checked"] = k; out["worst_median_abs_pc_diff"] = float(worst); out["recompute"] = {}
    for day in ["2025-06-17", "2026-11-10"]:                                  # independent recompute from the raw daily pack
        z = L(day); t = f"{OUT}/chk/{day}.d"; raw = B.pull(J2[day][2], f"1day-{day}.parquet", t); os.remove(t)
        assert (raw.date == day).any()                                        # the pack DOES hold the session's own bar: the trap is real
        res = {}
        for lab, d in [("strict", raw[raw.date < day]), ("leaky", raw[raw.date <= day])]:
            e = []
            for s in ["SPY", "ASML", "TSM", "XLF", "VGK"]:
                x = d[d.symbol == s].sort_values("date"); c = x.close.to_numpy(); h = x.high.to_numpy(); l = x.low.to_numpy(); v = x.volume.to_numpy()
                tr = np.maximum(h[1:], c[:-1]) - np.minimum(l[1:], c[:-1]); i = list(z["sym"]).index(s)
                e.append(max(abs(z["adv"][i] / (c * v)[-20:].mean() - 1), abs(z["atr"][i] / tr[-14:].mean() - 1), abs(z["pc"][i] / c[-1] - 1),
                             abs(float(z["d_ret"][i, -1]) - (c[-1] / c[-2] - 1))))
            res[lab] = float(max(e))
        assert res["strict"] < 1e-6 and res["leaky"] > 1e-4, (day, res); out["recompute"][day] = res
    for day in ["2025-03-12"]:                                                # March 2025: recompute from the March proxy files only
        z = L(day); fs = sorted(f for f in os.listdir(f"{OUT}/mar25_daily") if f[:10] < day); assert int(z["n_prior"]) == len(fs)
        d = pd.concat(pd.read_parquet(f"{OUT}/mar25_daily/{f}") for f in fs); x = d[d.symbol == "SPY"].sort_values("date"); i = list(z["sym"]).index("SPY")
        assert abs(z["pc"][i] / x.close.iloc[-1] - 1) < 1e-9 and abs(z["adv"][i] / (x.close * x.volume).iloc[-20:].mean() - 1) < 1e-9 and str(z["prev"]) == x.date.iloc[-1]
        out["recompute"][day] = dict(n_prior=len(fs), source="earlier March 2025 1-minute packs only", spy_pc=float(z["pc"][i]))
    return out


for name, fn in [("1_bar_alignment_SPY", check1), ("2_no_locked_dates", check2), ("3_no_lookahead_adv_atr_pc", check3)]:
    rep[name] = dict(status="PASS", **fn()); print(name, "PASS", json.dumps(rep[name])[:600], flush=True)
json.dump(rep, open(f"{RES}/panel_checks.json", "w"), indent=1)
