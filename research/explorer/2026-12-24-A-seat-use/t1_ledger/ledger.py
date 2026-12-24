"""T1 seat ledger + slot / buying-power use. Live (paper, run 1), sessions 2026-12-07..12-24. Read-only on the journals.
Educational only - not financial advice.   python3 ledger.py <tree dir> <notes txt>   (writes next to this file)"""
import glob, gzip, json, os, re, sqlite3, sys
import numpy as np, pandas as pd
TREE, NOTES = sys.argv[1], sys.argv[2]
OUT = os.path.dirname(os.path.abspath(__file__))
AC = dict(primary="H", testing="G", testing2="A", explore1="B", livelab="C", testingd="D", testinge="E", testingf="F", gen="Gen")
AH = [a for a in AC if a != "gen"]
L2K = {v: k for k, v in AC.items()}
SES = [f"2026-12-{d}" for d in "07 08 09 10 11 14 15 16 17 18 21 22 23 24".split()]
ALL = [f"2026-11-{d}" for d in ("30",)] + [f"2026-12-{d}" for d in "01 02 03 04".split()] + SES
CAP, SLOTS, BP = 25, 400, 2.0

# Transcribed by hand from the notes: session -> note id, extra ledger id, last signal day, PASS accounts, NOT AUDITED,
# published resource skips / signals, free seats AFTER that night's fills (reserved = free but tagged keep-minimal),
# published enabled counts. Every account not in PASS / NA was published FAIL.
N = {
 "12-07": ("SEATFILL-1206", "", "12-04", "BE", "", "H67/987 G2/502 A15/743 B0/286 C3/647 D8/890 E3/556 F5/769", "", "H15 G17 A15 B25 C18 D17 E25 F15"),
 "12-08": ("SEATFILL-1207", "", "12-07", "B", "", "B0/330", "", "H15 G17 A15 B25 C18 D17 E25 F15"),
 "12-09": ("SEATFILL-1208", "", "12-08", "B", "", "H64/1024 A9/745 B0/308 D9/819 E4/741 F7/823", "", "H14 G17 A15 B25 C18 D16 E23 F15"),
 "12-10": ("SEATFILL-1209", "", "12-09", "ABD", "", "H9/829 G2/420 A0/735 B0/586 C2/631 D2/688 E1/701 F7/883", "A9 D8", "H14 G17 A16 B25 C18 D17 E23 F15"),
 "12-11": ("SEATFILL-1210", "", "12-10", "ABD", "", "H15/803 A0/912 B0/652 D1/507", "A9 D8", "H14 G17 A16 B25 C18 D17 E23 F15"),
 "12-14": ("SEATFILL-1213", "", "12-11", "ABC", "", "H19/708 A0/738 B1/774 C0/454", "A10 C7", "H13 G16 A15 B25 C18 D17 E23 F15"),
 "12-15": ("SEATFILL-1214", "GEN-BATCH-10", "12-14", "GABCF", "", "H21/719 G0/348 A0/850 B1/818 C0/435 F0/742", "A8 G12 F6 C3", "H13 G13 A17 B25 C22 D17 E22 F19"),
 "12-16": ("SEATFILL-1215", "", "12-15", "GABCDF", "", "H15/713 G0/543 A1/1058 B1/862 C1/418 D2/411 F0/734", "G12 A8 F6 D4 C3", "H13 G13 A17 B25 C22 D17 E22 F19"),
 "12-17": ("SEATFILL-1216", "", "12-16", "ABCDF", "GH", "A2/1060 B1/710 C1/454 D2/433 E6/866 F0/630", "A7 D6 F5 C2", "H13 G14 A18 B25 C23 D19 E22 F20"),
 "12-18": ("SEATFILL-1217", "", "12-17", "GBCDF", "", "H21/788 G0/567 A3/815 B2/861 C2/554 D2/416 E6/830 F0/571", "G11 D6 F5 C2", "H13 G14 A18 B25 C23 D19 E22 F20"),
 "12-21": ("SEATFILL-1220", "GEN-FILL-1221", "12-18", "GDBC", "", "G0/567 D1/411 B2/876 C5/694 H17/1386", "G7 D3 B1", "H13 G18 A14 B24 C23 D22 E22 F19"),
 "12-22": ("SEATFILL-1221", "", "12-21", "BC", "", "B2/791 C5/652 G1/623 D3/486 H14/1387", "B1 C1", "H13 G18 A14 B24 C23 D22 E22 F19"),
 "12-23": ("SEATFILL-1222", "", "12-22", "ABC", "", "A2/400 B2/759 C4/698 H16/1404 G2/516 D3/568 E2/645 F5/591", "A11 B1 C1", "H13 G18 A14 B24 C23 D22 E22 F19"),
 "12-24": ("SEATFILL-1223", "", "12-23", "HABE", "", "H7/1212 A1/292 B2/713 E1/336 C4/552 G2/477 D3/524 F5/543", "H12 A11 E3 B1", "H13 G18 A14 B24 C23 D22 E22 F19"),
}
num = lambda s: {x[0]: int(x[1:]) for x in s.split()}

lines = open(NOTES).read().split("\n")
def src(code):
    for i, l in enumerate(lines, 1):
        if re.match(rf"\d+:- {re.escape(code)} ", l) or (l.startswith("{") and f'"code": "{code}"' in l and code == "GEN-FILL-1221"): return i
    raise SystemExit("no note " + code)

# ---- journals, snapshots, equity
con = {a: sqlite3.connect(f"file:{TREE}/{a}/journal.db?mode=ro", uri=True) for a in AC}
sig = pd.concat([pd.read_sql("SELECT substr(day,1,10) day, strategy, status, reason FROM signals WHERE run_id=1 AND day>='2026-11-30'", con[a]).assign(a=a) for a in AC])
R = sig.reason.fillna("").str.lower()
RES = r"lot cap|opposite side|twin|max positions|slot|buying power|daily loss limit|account halt|shock"
sig["res"] = (sig.status.eq("skipped") & R.str.contains(RES) & ~R.str.contains("setup daily loss")).astype(int)
sig["room"] = (sig.status.eq("skipped") & R.str.contains("max positions|slot|buying power")).astype(int)
tr = pd.concat([pd.read_sql("SELECT substr(date,1,10) d, strategy, entry_time, exit_time, entry, shares FROM trades WHERE run_id=1 AND date>='2026-12-07'", con[a]).assign(a=a) for a in AC])
no_exit = int(tr.exit_time.isna().sum())
for c in ("entry_time", "exit_time"): tr[c] = pd.to_datetime(tr[c].astype(str), utc=True, format="mixed").dt.tz_convert("America/New_York")
snap, bench, eq = {}, {}, {}
for a in AC:
    h = json.load(open(f"{TREE}/{a}/status.json"))["equity_history"]
    for d in SES:
        j = json.load(open(f"{TREE}/{a}/setups/{d}.json"))
        snap[a, d] = [k for k, v in j["strategies"].items() if v.get("enabled")]
        r = j.get("rotation") or {}
        b = set(r.get("benched") or []) | set((r.get("footrace") or {}).get("benched") or [])
        for v in (r.get("family_benched") or {}).values(): b |= set(v if isinstance(v, list) else [])
        bench[a, d] = len(b)
        eq[a, d] = h[max(k for k in h if k < d)]["equity_close"]      # previous close = start-of-day equity

# ---- recomputed audit (validation of the hand transcription, and b1/b2/b3 split of the fails)
def audit(a, last, seatmin):
    w = [d for d in ALL if d <= last][-5:]
    s = sig[(sig.a == a) & sig.day.isin(w)]
    g = s.groupby("strategy").res.agg(["sum", "size"])
    bad = g[g["sum"] / g["size"] > .05]
    big, small = bad[bad["size"] >= 10], bad[bad["size"] < 10]
    acc = s.res.sum() / max(len(s), 1)
    v = "b1 account share > 1%" if acc > .01 else "b2 setup with >= 10 signals > 5%" if len(big) else \
        "b3 only setups with < 10 signals > 5%" if len(small) and not seatmin else "pass"
    return int(s.res.sum()), len(s), v

led, aud, mism = [], [], []
for D in SES:
    code, extra, last, ok, na, pub, fr, en = N[D[5:]]
    free, pubn = num(fr), num(en)
    pubs = {x[0]: x[1:] for x in pub.split()}
    ln = [src(code)] + ([src(extra)] if extra else [])
    for a in AH:
        L = AC[a]; e = len(snap[a, D]); emp = CAP - e; f = free.get(L, 0)
        if pubn[L] != e: mism.append((D, L, pubn[L], e))
        k, n, v = audit(a, "2026-" + last, D >= "2026-12-23")
        P = "not_audited" if L in na else "pass" if L in ok else "fail"
        aud.append(dict(date=D, account=L, published=P, pub_counts=pubs.get(L), re_skips=k, re_signals=n, recomputed=v,
                        verdict_agrees=P == "not_audited" or (P == "pass") == (v == "pass"), counts_agree=None if L not in pubs else pubs[L] == f"{k}/{n}"))
        held = emp - f if P == "pass" else 0
        if P == "pass" and emp and held and not (L, D[5:]) in {("D", "12-16"), ("C", "12-21"), ("C", "12-22"), ("C", "12-23")}: raise SystemExit(f"unexplained {D} {L}")
        res = f if L == "G" and D[5:] in ("12-15", "12-16") else 0
        st = "no_audit_found" if P == "not_audited" else "not_free_audit_failed" if P == "fail" else "full" if emp == 0 else \
             "free_reserved" if res else "free" if held == 0 else "borderline_held" if f == 0 else "free_part_borderline_held"
        led.append(dict(date=D, account=L, enabled=e, empty=emp, audit_state=st, seats_declared_free=f, source_line=";".join(map(str, ln)),
                        benched=bench[a, D], free_open=f - res, free_reserved=res, held_borderline=held, not_free_fail=emp if P == "fail" else 0,
                        not_audited=emp if P == "not_audited" else 0, fail_type=v if P == "fail" else "", note=code + ("+" + extra if extra else "")))
led = pd.DataFrame(led); aud = pd.DataFrame(aud)
CA = ["free_open", "free_reserved", "held_borderline", "not_free_fail", "not_audited"]
assert (led[CA].sum(axis=1) == led["empty"]).all()
led.to_csv(f"{OUT}/ledger.csv", index=False); aud.to_csv(f"{OUT}/audit_check.csv", index=False)

# ---- slot + buying-power use
def poll(a, d):
    pk = gr = 0
    for p in glob.glob(f"{TREE}/{a}/polls/{d}/*.jsonl.gz"):
        for l in gzip.open(p, "rt"):
            i = l.rfind('"mtm"')
            m = re.search(r'"nl":\s*(\d+),\s*"ns":\s*(\d+),\s*"net":\s*(-?\d+),\s*"gross":\s*(\d+)', l[i:]) if i >= 0 else None
            if m: pk = max(pk, int(m[1]) + int(m[2])); gr = max(gr, int(m[4]))
    return pk, gr
use = []
for a in AC:
    for d in SES:
        t = tr[(tr.a == a) & (tr.d == d)]
        ev = pd.concat([pd.DataFrame(dict(t=t.entry_time, n=1, v=t.entry * t.shares, o=0)), pd.DataFrame(dict(t=t.exit_time, n=-1, v=-t.entry * t.shares, o=1))]).sort_values(["t", "o"])  # tie: entry first
        t0, t1 = pd.Timestamp(d + " 09:50", tz="America/New_York"), pd.Timestamp(d + (" 12:55" if d.endswith("24") else " 15:55"), tz="America/New_York")
        def twa(x):
            if t.empty: return 0.0
            en, ex = t.entry_time.clip(t0, t1), t.exit_time.clip(t0, t1)
            return float(((ex - en).dt.total_seconds() * x).sum() / (t1 - t0).total_seconds())
        n, v = ev.n.cumsum(), ev.v.cumsum()
        cap = eq[a, d] * BP; pk, gr = poll(a, d)
        use.append(dict(date=d, account=AC[a], enabled=len(snap[a, d]), trades=len(t), peak_lots=int(n.max()) if len(t) else 0,
            peak_time=ev.t.iloc[int(np.argmax(n.values))].strftime("%H:%M") if len(t) else "", peak_lots_pct_of_400=0, avg_lots=round(twa(1), 2),
            equity_start=eq[a, d], peak_notional=round(v.max(), 0) if len(t) else 0, peak_bp_pct=round(100 * v.max() / cap, 2) if len(t) else 0,
            avg_bp_pct=round(100 * twa(t.entry * t.shares) / cap, 3), median_lot_vs_slot=round(float((t.entry * t.shares).median() / (cap / SLOTS)), 3) if len(t) else None,
            poll_peak_lots=pk, poll_peak_gross=gr, slot_or_bp_skips=int(sig[(sig.a == a) & (sig.day == d)].room.sum())))
use = pd.DataFrame(use); use["peak_lots_pct_of_400"] = (100 * use.peak_lots / SLOTS).round(2)
use.to_csv(f"{OUT}/slot_use.csv", index=False)

# ---- summary
def spells(mask_col):
    x = 0
    for L, g in led.groupby("account"):
        m = (g.set_index("date").loc[SES, mask_col] > 0).values
        x += int(m[0]) + int((m[1:] & ~m[:-1]).sum())
    return x
def summ(l):
    d = {c: int(l[c].sum()) for c in ["enabled", "empty", "benched"] + CA}; d["cap_seat_days"] = CAP * len(l)
    d["empty_pct_of_cap"] = round(100 * d["empty"] / d["cap_seat_days"], 1); d["declared_free"] = int(l.seats_declared_free.sum())
    d["pct_of_empty"] = {c: round(100 * d[c] / d["empty"], 1) for c in CA}
    d["fail_split"] = {k: int(v) for k, v in l[l.fail_type != ""].groupby("fail_type")["empty"].sum().items()}
    return d
def usum(u):
    return dict(account_days=len(u), peak_lots_max=int(u.peak_lots.max()), peak_where=(lambda r: f"{r.account} {r.date} {r.peak_time}")(u.loc[u.peak_lots.idxmax()]),
        peak_lots_median=float(u.peak_lots.median()), peak_lots_p95=round(float(u.peak_lots.quantile(.95)), 1), avg_lots=round(float(u.avg_lots.mean()), 2),
        peak_bp_pct_max=float(u.peak_bp_pct.max()), bp_where=(lambda r: f"{r.account} {r.date}")(u.loc[u.peak_bp_pct.idxmax()]), peak_bp_pct_median=round(float(u.peak_bp_pct.median()), 2),
        avg_bp_pct=round(float(u.avg_bp_pct.mean()), 3), slot_or_bp_skips=int(u.slot_or_bp_skips.sum()))
ho = led[led.date >= "2026-12-17"]; h = "2026-12-24"; A8 = use[use.account != "Gen"]; G = use[use.account == "Gen"]
both = aud.dropna(subset=["counts_agree"])
res = dict(source="Live (paper, run 1); closed trades; Testing A-H unless stated", note="Educational only - not financial advice",
  rules_in_window="ARENA 12-02; SEATS-25 12-07; ROT-B5 12-09; GEN-BATCH-10 and ROT-B6 12-15; WBDEPLOY 12-17; FRIDAY-1218 / ROT-B7 / GEN-WEEKLY / GEN-FILL 12-21; SEAT-MIN from the 12-22 evening audit",
  seats=dict(all=summ(led), all_ex_1224=summ(led[led.date != h]), fit_1207_1216=summ(led[led.date < "2026-12-17"]), holdout_1217_1224=summ(ho), holdout_ex_1224=summ(ho[ho.date != h])),
  per_session=led.groupby("date")[["enabled", "empty", "seats_declared_free"] + CA].sum().reset_index().to_dict("records"),
  per_account=led.groupby("account")[["enabled", "empty", "seats_declared_free"] + CA].sum().reset_index().to_dict("records"),
  spells={c: spells(c) for c in ["empty", "seats_declared_free"] + CA}, note_vs_snapshot_mismatch=mism,
  audit_recheck=dict(verdicts_agree=f"{int(aud[aud.published!='not_audited'].verdict_agrees.sum())} of {int((aud.published!='not_audited').sum())}",
     counts_agree=f"{int(both.counts_agree.sum())} of {len(both)}", disagree=aud[(~aud.verdict_agrees) | (aud.counts_agree == False)].to_dict("records"),
     not_audited_recomputed=aud[aud.published == "not_audited"][["date", "account", "re_skips", "re_signals", "recomputed"]].to_dict("records")),
  gen=dict(enabled_by_session={d: len(snap["gen", d]) for d in SES}, benched=sum(bench["gen", d] for d in SES), use=usum(G), use_ex_1224=usum(G[G.date != h])),
  use_AH=dict(all=usum(A8), ex_1224=usum(A8[A8.date != h]), only_1224=usum(A8[A8.date == h]), per_account={L: usum(g) for L, g in A8.groupby("account")}),
  poll_check=dict(max_poll_peak_lots_AH=int(A8.poll_peak_lots.max()), poll_above_trade_peak=int((use.poll_peak_lots > use.peak_lots).sum()),
     median_poll_over_trade_gross=round(float((use.poll_peak_gross / use.peak_notional.replace(0, np.nan)).median()), 3), account_days_without_poll_lots=int(((use.poll_peak_lots == 0) & (use.trades > 0)).sum())),
  trades_without_exit=no_exit, resource_reasons_counted=sig[sig.res == 1].reason.str.replace(r"\d+", "#", regex=True).value_counts().head(20).to_dict(),
  other_skip_reasons=sig[(sig.status == "skipped") & (sig.res == 0)].reason.str.replace(r"[\d.]+", "#", regex=True).value_counts().head(25).to_dict(),
  configs=dict(planned=2, exploratory=0, detail="T1 (1) and the 12-24 exclusion shown beside it (1); the audit re-check is validation, not scored"))
json.dump(res, open(f"{OUT}/results.json", "w"), indent=1, default=str)
print(json.dumps(res, indent=0, default=str)); print(led.pivot(index="date", columns="account", values="audit_state").to_string()); print(use.pivot(index="date", columns="account", values="peak_lots").to_string()); print(use.pivot(index="date", columns="account", values="peak_bp_pct").to_string())
