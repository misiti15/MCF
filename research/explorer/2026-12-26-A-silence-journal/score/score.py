"""A12 scorer: B2, B3, B4, B7 from the patched and unpatched rig runs. usage: python3 score.py [half]   (half = 12-24 rerun with the exchange close at 13:00)
Matching rules were fixed before the first result was read. Session replay + offline recompute. Educational only - not financial advice."""
import sys, json, gzip; from pathlib import Path; from collections import Counter
import pandas as pd
H = Path(__file__).resolve().parent; X = H.parents[1]
S = Path("/tmp/claude-0/-home-user-MCF/c478fa22-61fc-5bfc-9ed0-90fb08d322a1/scratchpad")
sys.path.insert(0, str(H.parent / "rig")); import rig
HALF = "half" in sys.argv[1:]
NINE = [("explore1", "2026-12-04"), ("testingf", "2026-12-03"), ("testinge", "2026-12-09"), ("testing", "2026-12-10"), ("testing2", "2026-12-11"), ("gen", "2026-12-16"), ("testingd", "2026-12-18"), ("livelab", "2026-12-24"), ("explore1", "2026-12-14")]
THREE = [("testingf", "2026-12-23"), ("testinge", "2026-12-24"), ("testing", "2026-12-08")]
GROUPS = {"nine": NINE, "three": THREE, "all 12": NINE + THREE}
def suf(d): return "_half" if HALF and d == "2026-12-24" else ""
def pdir(a, d): return S / "score/out" / f"{a}_{d}{suf(d)}"
def bdir(a, d): return S / "score/out" / f"{a}_{d}_half_base" if suf(d) else S / "rig/base" / f"{a}_{d}"
C = pd.read_csv(X / "2026-12-26-A-no-signal-day/t1_classes/classes.csv.gz")
IDX = pd.read_csv(X / "2026-12-26-A-no-signal-day/t4_coded/idx_days.csv")
MISS = pd.read_csv(X / "2026-12-26-A-no-signal-day/t2_trace/missed_days_final.csv")
LIVE = pd.read_csv(X / "2026-12-24-A-seat-use/data/signals_arena.csv.gz")
T = pd.read_csv(H.parent / "truth/truth.csv.gz"); RAW = pd.read_csv(H.parent / "truth/raw_hits.csv.gz")
M = json.load(open(H.parent / "prototype/mapping.json"))["a11_to_reason"]
CAUSE11 = {"M2a": "before first poll", "M2b": "thin minute", "M2c": "no poll"}
def rate(a, b): return None if not b else round(100 * a / b, 1)

days, seats, claims = {}, [], []
for a, d in NINE + THREE:
    p = pdir(a, d); L = json.load(open(p / "lines.json")); ex = json.load(open(p / "extra.json")); rg = json.load(open(p / "rig.json"))
    head, lost, body = L[0], L[-1]["rows"], L[1:-1]
    rs = pd.read_csv(p / "signals.csv.gz"); rows = set(rs.strategy) if len(rs) else set()
    live = set(LIVE[(LIVE.account == a) & (LIVE.date == d)].setup)
    snap = json.load(open(S / f"truth/out/meta_{a}_{d}.json"))["seats"]      # built from that day's frozen snapshot, not from the prototype
    names = [x["seat"] for x in body]; ex11 = {r.setup: r.cls for r in C[(C.account == a) & (C.date == d)].itertuples()}
    for r in IDX[(IDX.account == a) & (IDX.date == d)].itertuples(): ex11[r.setup] = "IDX dip not deep enough"
    for r in MISS[(MISS.account == a) & (MISS.date == d) & (MISS.kind == "coded")].itertuples(): ex11[r.setup] = "1 MISSED"
    fp = head["first"]
    for x in body:
        s = x["seat"]; sl, ll = s not in rows, s not in live
        seats.append({"account": a, "date": d, "seat": s, "silent_replay": sl, "silent_live": ll, "n": x["n"], "why": x["why"], "detail": x.get("detail"), "watched": x.get("watched"),
                      "bars": x.get("bars"), "missed": x.get("missed"), "lost": x.get("lost"), "ex": x.get("ex"), "flags": x.get("flags"), "a11": ex11.get(s), "first_poll": fp,
                      "adds_up": None if not x.get("bars") else x["bars"][0] == x["bars"][1] + sum((x.get("missed") or {}).values())})
    for s, n, m, c in lost: claims.append({"account": a, "date": d, "setup": s, "symbol": n, "minute": m, "cause": c})
    days[(a, d)] = {"seats_snapshot": len(snap), "seats_file": len(names), "twice": [k for k, v in Counter(names).items() if v > 1], "not_in_file": sorted(set(snap) - set(names)), "extra_in_file": sorted(set(names) - set(snap)),
                    "silent_replay": len(set(snap) - rows), "silent_live": len(set(snap) - live), "only_live": sorted((set(snap) - live) - (set(snap) - rows)), "only_replay": sorted((set(snap) - rows) - (set(snap) - live)),
                    "journal_error": head.get("error") or ex.get("broken") or ex.get("save_error"), "sweep_s": ex.get("sweep_s"), "session_s": rg["session_s"], "state_same_after_sweep": ex.get("state_same_after_sweep"), "flatten_seen": head.get("flatten"),
                    "missing_modules": rg.get("missing_modules"), "closing_file_bytes": (p / "sil" / f"{d}.json.gz").stat().st_size, "notes_bytes": sum(f.stat().st_size for f in (p / "sil" / d).glob("*"))}
Q = pd.DataFrame(seats); K = pd.DataFrame(claims, columns=["account", "date", "setup", "symbol", "minute", "cause"])
out = {"note": "Educational only - not financial advice. Session replay (patched runs) against A11 (offline), Live journal rows and the offline truth list.", "half_day_close_repaired": HALF}

# ---------------------------------------------------------------- B2
b2 = {}
for g, dd in GROUPS.items():
    q = Q[[t in dd for t in zip(Q.account, Q.date)]]; z = q[q.silent_replay]; one = z[z.n.between(1, 12)]
    per = {f"{a} {d}": [int((k.n == 12).sum()), len(k)] for (a, d), k in z.groupby(["account", "date"])}
    b2[g] = {"silent_seats": len(z), "one_reason": len(one), "unknown": int((z.n == 12).sum()), "unknown_pct": rate((z.n == 12).sum(), len(z)), "reasons": {f"{n} {w}": int(v) for (n, w), v in z.groupby(["n", "why"]).size().items()},
             "had_rows_but_reason": int((~q.silent_replay & (q.n != 0)).sum()), "seat_missing_or_twice": [k for k in dd if days[k]["not_in_file"] or days[k]["twice"]], "buckets_do_not_add_up": int((z.adds_up == False).sum()),
             "looked_partly_watched": int(((z.n == 11) & (z.watched.fillna(1) < .9)).sum()), "journal_errors": {f"{a} {d}": days[(a, d)]["journal_error"] for a, d in dd if days[(a, d)]["journal_error"]},
             "days_over_1pct_unknown_with_20_silent": [k for k, (u, n) in per.items() if n >= 20 and u / n > .01]}
    v = b2[g]; v["holds"] = v["silent_seats"] == v["one_reason"] and v["unknown_pct"] <= 1 and not v["had_rows_but_reason"] and not v["seat_missing_or_twice"] and not v["buckets_do_not_add_up"] and not v["days_over_1pct_unknown_with_20_silent"]
out["B2"] = b2

# ---------------------------------------------------------------- B3
def ok(r):
    m = M.get(r.a11)
    if m is None or m.get("agree") is None: return None
    if r.n in m["agree"]: return True
    if r.n in m.get("agree_if_no_lost_or_born_later_row_for_the_seat", ()): return not len(K[(K.account == r.account) & (K.date == r.date) & (K.setup == r.seat)])
    if r.n in m.get("agree_if_window_closed_before_first_poll", ()): return r.first_poll > "100500"      # IDX windows end by 10:05 at the latest
    return False
Q["agree"] = [ok(r) for r in Q.itertuples()]
b3 = {}
for g, dd in GROUPS.items():
    inn = [t in dd for t in zip(Q.account, Q.date)]; q = Q[inn]; both = q[q.silent_replay & q.silent_live]; sc = both[[x is not None and x == x for x in both.agree]]
    lab = sc[~sc.a11.str.startswith("IDX") & ~sc.seat.str.startswith("BEG-")]; plain = lab[lab.a11.str[0].isin(list("234"))]; half = lab[lab.a11.str[0] == "0"]
    named = []
    for r in MISS[[t in dd for t in zip(MISS.account, MISS.date)]].itertuples():
        x = q[(q.account == r.account) & (q.date == r.date) & (q.seat == r.setup)].iloc[0]; k = K[(K.account == r.account) & (K.date == r.date) & (K.setup == r.setup)]
        want = CAUSE11[r.code[:3]]; rr = [(m.symbol, m.minute, m.cause) for m in k.itertuples()]
        hit = [z for z in rr if z[0] == r.symbol and z[1] == r.deciding_minute]
        named.append({"day": f"{r.account} {r.date}", "seat": r.setup, "a11": [r.symbol, r.bar_close, r.deciding_minute, want], "silent_replay": bool(x.silent_replay), "reason": f"{x.n} {x.why}", "detail": x.detail, "rows": rr,
                      "named": bool(x.silent_replay and x.n == 5 and hit), "cause_right": bool(hit and hit[0][2] == want)})
    ls, both_n = int(q.silent_live.sum()), len(both)
    f = {"live_silent": ls, "replay_silent": int(q.silent_replay.sum()), "silent_in_both": both_n, "silent_live_only": [f"{r.account} {r.date} {r.seat}" for r in q[q.silent_live & ~q.silent_replay].itertuples()], "silent_replay_only": [f"{r.account} {r.date} {r.seat} -> {r.n} {r.why}" for r in q[~q.silent_live & q.silent_replay].itertuples()],
         "live_silent_dropped_pct": rate(ls - both_n, ls), "scored": len(sc), "agree": int(sum(sc.agree == True)), "agree_pct": rate(sum(sc.agree == True), len(sc)), "lab_scored": len(lab), "lab_agree": int(sum(lab.agree == True)), "lab_agree_pct": rate(sum(lab.agree == True), len(lab)),
         "not_scored": [f"{r.account} {r.date} {r.seat}: {r.a11} -> {r.n} {r.why}" for r in both.itertuples() if r.agree is None or r.agree != r.agree],
         "missed_days": named, "missed_named": sum(z["named"] for z in named), "missed_named_with_cause": sum(z["named"] and z["cause_right"] for z in named), "missed_total": len(named),
         "half_day_cases": len(half), "half_day_named": int((half.n == 2).sum()), "plain": len(plain), "false_lost_trigger": int((plain.n == 5).sum()),
         "wrong": [f"{r.account} {r.date} {r.seat}: {r.a11} -> {r.n} {r.why} ({r.detail}) {r.ex}" for r in sc[sc.agree == False].itertuples()],
         "confusion": {k: dict(v) for k, v in pd.crosstab(both.a11.fillna("no A11 class"), both.n.astype(str) + " " + both.why).to_dict("index").items()}}
    f["holds"] = f["agree_pct"] >= 95 and f["lab_agree_pct"] >= 95 and f["missed_named_with_cause"] == f["missed_total"] and f["half_day_named"] == f["half_day_cases"] and f["false_lost_trigger"] <= .05 * f["plain"] and f["live_silent_dropped_pct"] <= 10
    b3[g] = f
out["B3"] = b3

# ---------------------------------------------------------------- B4
b4 = {}
for a, d in NINE + THREE:
    c = rig.compare(str(bdir(a, d)), str(pdir(a, d))); n = json.load(open(pdir(a, d) / "rig.json")); m = json.load(open(bdir(a, d) / "rig.json"))
    b4[f"{a} {d}"] = {"different_files": {k: v for k, v in c.items() if v is not None}, "files_compared": len(c), "signals": [m["signals"], n["signals"]], "trades": [m["trades"], n["trades"]], "calls": [m["calls"], n["calls"]], "polls": [m["polls"], n["polls"]]}
out["B4"] = {"days": b4, "identical_days": sum(not v["different_files"] for v in b4.values()), "of": len(b4)}
for g, dd in GROUPS.items(): out["B4"][g + "_holds"] = all(not b4[f"{a} {d}"]["different_files"] for a, d in dd)

# ---------------------------------------------------------------- B7: unit = setup + name + deciding bar; "born later" rows are kept apart (SPEC 6b, amendment 12) and shown in a strict line
key = ["account", "date", "setup", "symbol", "minute"]; T = T.rename(columns={"decision_minute": "minute"}); RAW = RAW.rename(columns={"decision_minute": "minute"})
born = K[K.cause == "born later"]; N = K[K.cause != "born later"]
def b7(dd, t=T, k=N):
    t = t[[x in dd for x in zip(t.account, t.date)]]; k = k[[x in dd for x in zip(k.account, k.date)]]
    j = t.merge(k, on=key, how="outer", suffixes=("_true", "_said"), indicator=True); h = j[j._merge == "both"]
    return j, {"true": len(t), "claimed": len(k), "found": len(h), "recall_pct": rate(len(h), len(t)), "false_alarms": int((j._merge == "right_only").sum()), "false_alarm_pct": rate((j._merge == "right_only").sum(), len(k)), "cause_right": int((h.cause_true == h.cause_said).sum()), "cause_right_pct": rate((h.cause_true == h.cause_said).sum(), len(h))}
o7 = {}
for g, dd in GROUPS.items():
    j, v = b7(dd); v["silent_seats_only"] = b7(dd, T[T.silent_seat == "yes"], N.merge(Q[Q.silent_replay][["account", "date", "seat"]].rename(columns={"seat": "setup"})))[1]
    v["lab_only"] = b7(dd, T[T.kind == "lab"], N[~N.setup.str.match("BEG-|IDX|orb20|SR-")])[1]; v["born_later_rows"] = int(sum(x in dd for x in zip(born.account, born.date)))
    v["strict_born_later_counted_as_claims"] = b7(dd, T, K)[1]
    v["per_day"] = {f"{a} {d}": b7([(a, d)])[1] for a, d in dd}
    v["without_cut_warm_up_days"] = b7([x for x in dd if x not in (("testingf", "2026-12-03"), ("gen", "2026-12-16"))])[1]
    v["not_found"] = j[j._merge == "left_only"][key + ["cause_true"]].values.tolist(); v["wrong_claims"] = j[j._merge == "right_only"][key + ["cause_said"]].values.tolist()
    w = {tuple(z) for z in RAW[key].values.tolist()}; v["wrong_claims_in_raw_hits"] = [z for z in v["wrong_claims"] if tuple(z[:5]) in w]
    v["cause_wrong"] = j[(j._merge == "both") & (j.cause_true != j.cause_said)][key + ["cause_true", "cause_said"]].values.tolist()
    ten = {k: z["recall_pct"] for k, z in v["per_day"].items() if z["true"] >= 10}; v["days_with_10_or_more"] = ten
    v["enough_50"] = v["true"] >= 50
    v["holds_on_numbers"] = bool(v["true"] and v["recall_pct"] >= 90 and (v["false_alarm_pct"] or 0) <= 5 and v["cause_right_pct"] >= 90 and all(z >= 80 for z in ten.values()))
    o7[g] = v
a8 = out["B3"]["all 12"]; o7["a11_missed_days_matching"] = [a8["missed_named_with_cause"], a8["missed_total"]]; o7["holds"] = o7["all 12"]["enough_50"] and o7["all 12"]["holds_on_numbers"] and a8["missed_named_with_cause"] == a8["missed_total"]
out["B7"] = o7
out["days"] = {f"{a} {d}": v for (a, d), v in days.items()}
json.dump(out, open(H / ("results_half_day_repaired.json" if HALF else "results.json"), "w"), indent=1, default=str)
tag = "_half_day_repaired" if HALF else ""
z = Q.copy()
for c in ("bars", "missed", "lost", "ex", "flags"): z[c] = [json.dumps(v) if isinstance(v, (list, dict)) else "" for v in z[c]]
(H / f"seats{tag}.csv.gz").write_bytes(gzip.compress(z.to_csv(index=False).encode(), 9, mtime=0)); (H / f"claims{tag}.csv").write_text(K.to_csv(index=False))
for g in GROUPS:
    print(g, "\n B2", {k: v for k, v in b2[g].items()}, "\n B3", {k: v for k, v in b3[g].items() if k not in ("missed_days",)}, "\n B7", {k: v for k, v in o7[g].items()})
print("missed days"); [print("  ", z) for z in b3["all 12"]["missed_days"]]
print("B4", json.dumps(out["B4"], default=str)); print("B7 holds", o7["holds"], o7["a11_missed_days_matching"])
