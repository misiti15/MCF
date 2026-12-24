"""T3 supply track: one cause per empty seat-day, nightly supply table, arena flow. Educational only - not financial advice.
Usage: python3 t3_supply.py <scratchpad root>     (read-only on inputs; writes results.json + seat_ledger.csv beside this file)

PRECEDENCE, STATED BEFORE COUNTING (AMENDMENTS items 2-10; first match wins):
 a  not audited (G, H for 12-17)
 b1 audit fail, account share > 1% | b2 a setup with >= 10 signals > 5% | b3 only a setup with < 10 signals > 5%
 c  audit pass but held: borderline halving, or Testing G "keep changes minimal"
 d1 cadence: generator picks that already existed unplaced, or the weekly batch of 5 allowed but not run
 d2 hold: copies that passed the copy rule but are held by the skeptic bar / open card WB-HELD-IN (9 Tier B; upper bound)
 e  candidate existed, rejected for that account (crowding, opposite side, look-alike, mix)
 f  supply: no eligible candidate
Second column (what BOUND): free seats served first (d1, d2, e, f as above); a / b / c seats count as binding only while eligible
unplaced candidates (d1 pool, not holds) are left over; every other a / b / c seat is supply.
"""
import collections, json, os, sys
import pandas as pd
R = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__)); ST = os.path.dirname(HERE)
AC = dict(H="primary", G="testing", A="testing2", B="explore1", C="livelab", D="testingd", E="testinge", F="testingf")
ALL = dict(AC, Gen="gen", GY="graveyard"); W = "2026-12-"
SES = [W + x for x in "02 03 04 07 08 09 10 11 14 15 16 17 18 21 22 23 24".split()]
SEAT = SES[3:]; HOLD = SES[11:]

en = {}
for k, a in ALL.items():
    for d in SES:
        st = json.load(open(f"{R}/data/tree/{a}/setups/{d}.json"))["strategies"]
        en[k, d] = {s for s, v in st.items() if v.get("enabled")}
empty = {d: {k: 25 - len(en[k, d]) for k in AC} for d in SEAT}

# audit in force: published verdicts, last note before the open (text of the SEATFILL notes). F<n> = PASS with n free after fills.
AUD = {
 "07": ("12-06", dict(H="b1", G="b3", A="b1", B=0, C="b2", D="b2", E=0, F="b2")),
 "08": ("12-07", dict(H="b1", G="b3", A="b1", B=0, C="b3", D="b2", E=0, F="b3")),
 "09": ("12-08", dict(H="b1", G="b2", A="b1", B=0, C="b2", D="b1", E="b3", F="b2")),
 "10": ("12-09", dict(H="b1", G="b2", A=9, B=0, C="b2", D=8, E="b3", F="b2")),
 "11": ("12-10", dict(H="b1", G="b3", A=9, B=0, C="b2", D=8, E="b3", F="b2")),
 "14": ("12-13", dict(H="b1", G="b3", A=10, B=0, C=7, D="b2", E="b2", F="b2")),
 "15": ("12-14", dict(H="b1", G="c", A=8, B=0, C=3, D="b2", E="b2", F=6)),
 "16": ("12-15", dict(H="b1", G="c", A=8, B=0, C=3, D=4, E="b2", F=6)),
 "17": ("12-16", dict(H="a", G="a", A=7, B=0, C=2, D=6, E="b2", F=5)),
 "18": ("12-17", dict(H="b1", G=11, A="b3", B=0, C=2, D=6, E="b2", F=5)),
 "21": ("12-20", dict(H="b1", G=7, A="b3", B=1, C=0, D=3, E="b2", F="b2")),
 "22": ("12-21", dict(H="b1", G="b3", A="b3", B=1, C=1, D="b2", E="b2", F="b2")),
 "23": ("12-22", dict(H="b1", G="b2", A=11, B=1, C=1, D="b2", E="b2", F="b2")),
 "24": ("12-23", dict(H=12, G="b2", A=11, B=1, C="b2", D="b2", E=3, F="b2"))}
# candidate pools the night before: d1 any = usable anywhere; d1 AHE = rejected for G/D/B/C only on 12-20, so open to A/H/E;
# hold = Tier B copies; e = rejected that night; silent = of d1, how many rest on notes that do not name them that night
def P(any_=0, batch=0, ahe=0, hold=9, e=0, silent=0): return dict(any=any_, batch=batch, ahe=ahe, hold=hold, e=e, silent=silent)
POOL = {"07": P(15, 5), "08": P(15, 5), "09": P(15, 5), "10": P(15, 5), "11": P(15, 5), "14": P(15, 5),
        "15": P(5), "16": P(5), "17": P(5), "18": P(5),               # GENX leftovers -09 -02 -12 -15 -10; week's intake used
        "21": P(0, e=11),                                               # GEN-FILL: 11 seats left, 11 picks rejected; GENX leftovers not mentioned
        "22": P(6, ahe=5, silent=11), "23": P(6, ahe=5, silent=11), "24": P(6, ahe=5, silent=11)}  # 5 GENX + 1 mix; 3 opposite + 2 look-alike

def ledger(use_hold=True, use_batch=True, use_silent=True, pool1222=False):
    rows = []
    for d in SEAT:
        t = d[8:]; aud = AUD[t][1]; p = POOL[t]
        anyc = p["any"] + (p["batch"] if use_batch else 0); ahe = p["ahe"]
        if not use_silent and p["silent"]: anyc = ahe = 0
        hold = p["hold"] if use_hold else 0; e = p["e"]
        extra = 200 if pool1222 and t in ("23", "24") else 0            # GEN-POOL-1222 finished 12-22 15:09 ET
        free, blocked = [], []
        for k in AC:
            n = empty[d][k]; v = aud[k]
            if isinstance(v, int):
                assert v <= n, (d, k)
                free += [k] * v; blocked += [(k, "c")] * (n - v) if v < n else []
            else: blocked += [(k, v)] * n
        if t in ("07", "08", "09", "10", "11", "14"): assert not any(c == "c" for _, c in blocked)
        for k in sorted(free, key=lambda k: k not in "AHE"):            # A / H / E first take the account-specific picks
            if k in "AHE" and ahe: ahe -= 1; c = "d1"
            elif anyc: anyc -= 1; c = "d1"
            elif extra: extra -= 1; c = "d1p"
            elif hold: hold -= 1; c = "d2"
            elif e: e -= 1; c = "e"
            else: c = "f"
            rows.append((d, k, c, c))
        for k, c in blocked:
            b = "f"
            if k in "AHE" and ahe: ahe -= 1; b = c
            elif anyc: anyc -= 1; b = c
            elif extra: extra -= 1; b = c
            rows.append((d, k, c, b))
    return pd.DataFrame(rows, columns=["date", "account", "gate_cause", "binding_cause"])

def tab(L):
    o = {}
    for nm, ds in (("all", SEAT), ("all_ex_1224", SEAT[:-1]), ("fit", SEAT[:8]), ("holdout", HOLD), ("holdout_ex_1224", HOLD[:-1])):
        x = L[L.date.isin(ds)]
        o[nm] = dict(n=len(x), gate=x.gate_cause.value_counts().sort_index().to_dict(), binding=x.binding_cause.value_counts().sort_index().to_dict())
    return o

L = ledger(); L.to_csv(f"{HERE}/seat_ledger.csv", index=False)
assert len(L) == sum(sum(v.values()) for v in empty.values())
assert [int((L.date == d).sum()) for d in HOLD] == [46, 46, 45, 45, 45, 45]
fr = L[L.gate_cause.isin(["d1", "d2", "e", "f"])]
grsv = L[(L.gate_cause == "c") & (L.account == "G")]
assert len(fr[fr.date.isin(HOLD)]) == 97 and len(fr) + len(grsv) == 210
# account spells: a run of consecutive sessions with the same gate cause in one account
sp = collections.Counter()
for k in AC:
    prev = set()
    for d in SEAT:
        cur = set(L[(L.date == d) & (L.account == k)].gate_cause)
        for c in cur - prev: sp[c] += 1
        prev = cur
gapspells = sum(1 for k in AC for i, d in enumerate(SEAT) if empty[d][k] > 0 and (i == 0 or empty[SEAT[i-1]][k] == 0))
L["blk"] = L.gate_cause.str[0]
sil = sum(min(POOL[d[8:]]["silent"], int(((L.date == d) & (L.gate_cause == "d1")).sum())) for d in SEAT)

# audit label re-check from Live signals (all rows in the denominator, item 6)
s = pd.read_csv(f"{ST}/data/signals_arena.csv.gz"); res = s.bucket.isin(["lot_cap", "opposite_side", "max_positions_setup", "twin", "slots", "buying_power", "shock", "halt"])
s["res"] = (res | ((s.bucket == "other") & s.reason.astype(str).str.contains("daily loss limit"))).astype(int)
recheck = []; nchk = 0
for t, (_, aud) in AUD.items():
    i = SES.index(W + t)
    if i < 5: continue
    w = s[s.date.isin(SES[i-5:i])]
    for k, a in AC.items():
        x = w[w.account == a]; g = x.groupby("setup").res.agg(["sum", "size"]); share = x.res.mean()
        bad = g[g["sum"] / g["size"] > .05]; big = bad[bad["size"] >= 10]
        mine = "b1" if share > .01 else "b2" if len(big) else "b3" if len(bad) else "pass"
        if mine == "b3" and t in ("23", "24"): mine = "pass"           # SEAT-MIN acts from the 12-22 evening audit
        pub = aud[k] if str(aud[k]).startswith("b") else "n/a" if aud[k] == "a" else "pass"
        nchk += pub != "n/a"
        if mine != pub: recheck.append(dict(session=W + t, account=k, published=pub, recomputed=mine, share_pct=round(100 * share, 2), setups_over_5pct=[(n[:28], int(r["sum"]), int(r["size"])) for n, r in bad.iterrows()]))

# flow A-H
led = [json.loads(l) for l in open(f"{R}/code/research/ledger.jsonl")]
def where(d): 
    w = {}
    for k in ALL:
        for x in en[k, d]: w.setdefault(x, []).append(k)
    return w
FK = ("moves", "retired", "placements", "archived", "patch", "setups")
def code(x, d):
    h = [e.get("code") or e["id"] for e in led if e.get("effective") == d and any(('"' + x + '"') in json.dumps(e.get(k)) or ('"' + x + ':') in json.dumps(e.get(k)) or ('.' + x + '.') in json.dumps(e.get(k)) or (x + " ") in json.dumps(e.get(k)) for k in FK if e.get(k))]
    return "+".join(sorted(set(h))) or "?"
def wk(d): return {"02": "wk 12-02 (3 sess)", "07": "wk 12-07 (5)", "14": "wk 12-14 (5)", "21": "wk 12-21 (4, half day)"}[max(x for x in ("02", "07", "14", "21") if x <= d[8:])]
flow = []
for p, d in zip(SES, SES[1:]):
    a, b = where(p), where(d)
    for x in sorted(set(a) | set(b)):
        f = [k for k in a.get(x, []) if k in AC]; t = [k for k in b.get(x, []) if k in AC]
        if bool(f) == bool(t):
            if f != t: flow.append((d, wk(d), x, "inside", f[0], t[0], "moved inside A-H", code(x, d)))
            continue
        if t:
            o = a.get(x)
            src = "from Setup Generator (move)" if o and "Gen" in o else "Graveyard revival (move)" if o else "Workbench copy (new)" if "-WB" in x else "original-research variant (new)" if x.startswith("C5") else "generator pick (new)" if x.startswith("GEN-") else "other new"
            flow.append((d, wk(d), x, "in", (o or ["new"])[0], t[0], src, code(x, d)))
        else:
            c = code(x, d); o = b.get(x)
            rs = "retired" if not o else "rotation floor to Graveyard" if "ROT-B" in c else "review exit to Graveyard" if "FRIDAY" in c else "losing-copy exit to Graveyard" if "L3-COPIES" in c else "other to Graveyard"
            flow.append((d, wk(d), x, "out", f[0], (o or ["retired"])[0], rs, c))
F = pd.DataFrame(flow, columns=["session", "week", "setup", "dir", "from", "to", "reason", "ledger"]); F.to_csv(f"{HERE}/flow.csv", index=False)
seated = {d: sum(len(en[k, d]) for k in AC) for d in SES}
wks = {}
for w, g in F[F.dir != "inside"].groupby("week"):
    i, o = g[g.dir == "in"], g[g.dir == "out"]
    wks[w] = dict(arrivals=len(i), departures=len(o), net=len(i) - len(o), arrivals_by_source=i.reason.value_counts().to_dict(), departures_by_reason=o.reason.value_counts().to_dict(), new_to_arena=int(i.reason.str.contains("new").sum()))
g = F[(F.dir != "inside") & (F.session >= "2026-12-07")]; o = g[g.dir == "out"]; i = g[g.dir == "in"]
seatdays = sum(seated[d] for d in SEAT)
flowsum = dict(seated=seated, weeks=wks, since_1207=dict(arrivals=len(i), departures=len(o), seated_1204=seated[W+"04"], seated_1224=seated[W+"24"], departures_per_seated_session=round(len(o) / seatdays, 4),
    departures_per_week_avg_3wk=round(len(o) / 3, 1), standing_arrivals=int((~i.ledger.str.contains("GENMOVE|GEN-BATCH-10|GEN-FILL-1221|SEATFILL-1204|SEATFILL-1206|ST1-REVIVE")).sum()),
    arrivals_by_ledger=i.ledger.value_counts().to_dict(), departures_by_ledger=o.ledger.value_counts().to_dict()), inside_moves=int((F.dir == "inside").sum()))

ev = lambda e, s_, free, src, seat, bound: dict(evening=e, session=s_, free_before_fill=free, eligible_by_source=src, seated=seat, bound=bound)
Z = dict(workbench=0, backlog=0, gen_graduates=0, graveyard=0)
night = [
 ev("12-06", "12-07", "6 (B2 E4)", dict(Z, generator_unplaced=21, workbench_held=9), "6 generator picks", "seats (audit): 15 picks left over"),
 ev("12-07", "12-08", "0", dict(Z, generator_unplaced=15, weekly_batch_not_run=5, workbench_held=9), "0", "seats (audit): 20 at most waiting"),
 ev("12-08", "12-09", "0", dict(Z, generator_unplaced=15, weekly_batch_not_run=5, workbench_held=9), "0", "seats (audit)"),
 ev("12-09", "12-10", "19 (A10 D9)", dict(Z, gen_graduates=2, generator_unplaced=15, weekly_batch_not_run=5, workbench_held=9), "2 Gen graduates", "cadence: weekly batch allowed, not run"),
 ev("12-10", "12-11", "17 (A9 D8)", dict(Z, generator_unplaced=15, weekly_batch_not_run=5, workbench_held=9), "0", "cadence: batch allowed, not run (no 2-year data in that session; Gen failing its audit)"),
 ev("12-11 / 12-13", "12-14", "17 (A10 C7)", dict(Z, generator_unplaced=15, weekly_batch_not_run=5, workbench_held=9), "0", "cadence: batch HELD, GEN-BATCH card open"),
 ev("12-14", "12-15", "27 (A12 F10 C5) + G12 reserved", dict(Z, gen_graduates=2, generator_unplaced=15, workbench_held=9), "10 generator picks (owner one-time) + 2 Gen moves to C (owner, GENMOVE-1214)", "batch size 10, then supply"),
 ev("12-15", "12-16", "21 (A8 F6 D4 C3) + G12 reserved", dict(Z, generator_unplaced=5, workbench_held=9), "0", "cadence (week's intake used), hold, then supply"),
 ev("12-16", "12-17", "20 after fills (A7 D6 F5 C2); 25 before", dict(Z, workbench=5, graveyard=1, generator_unplaced=5, workbench_held=9), "5 Workbench copies + ST1 revival (owner)", "cadence, hold, then supply"),
 ev("12-17", "12-18", "24 (G11 D6 F5 C2)", dict(Z, generator_unplaced=5, workbench_held=9), "0", "cadence, hold, then supply"),
 ev("12-18 / 12-20", "12-21", "25 (G13 D6 B4 C2) after C5", dict(Z, original_variant=1, weekly_batch=5, generator_fill_picks=20, workbench_held=9), "1 original variant + 5 weekly picks + 9 owner one-off picks", "crowding: 11 picks rejected for the 11 seats left (holds also open)"),
 ev("12-21", "12-22", "2 (B1 C1)", dict(Z, generator_unplaced=11, workbench_held=9), "0", "seats (audit) and cadence"),
 ev("12-22", "12-23", "13 (A11 B1 C1)", dict(Z, generator_unplaced=11, workbench_held=9, pool1222_not_approved=200), "0", "cadence / approval: 200 screened pool picks not an approved source"),
 ev("12-23", "12-24", "27 (H12 A11 E3 B1)", dict(Z, generator_unplaced=11, workbench_held=9, pool1222_not_approved=200), "0", "cadence / approval, then supply")]

dec = [
 ("2026-11-25", "GEN2", "Start it but do 10 initially then 5 a week after that ... don't be too quick to change up its generation process", "docs/live/decisions.json"),
 ("2026-12-04 11:55 ET", "SEATS-25", "yes: testing accounts to 25 each; SEATS-30 after a week if blocked signals < 5%", "owner_inbox/2026-12-04.md"),
 ("2026-12-04 13:00 ET", "GENX-FILL / free-seat rule", "one-time fill; normally 5 GEN a week and only when >= 5 conservative free seats. \"Slots should only be deemed free if all setups in those slots in that corresponding account have equal opportunity to trade that day.\"", "owner_inbox/2026-12-04.md; ledger 2026-12-07-seatfill-1204"),
 ("2026-12-04 13:10 ET", "GENX-MIX", "this fill only: --n 5 --min-long 2, roughly 60/40 short/long; weekly runs keep --min-long 5", "owner_inbox/2026-12-04.md"),
 ("2026-12-14", "GEN-BATCH", "\"approve the Gen batch of 10\", \"before today's open\", \"Free testing seats\" - one-time, overrides cadence and hold; effective 12-15", "decisions.json; ledger 2026-12-15-gen-batch-10"),
 ("2026-12-14", "GENMOVE-1214", "move if the -2R keeps their numbers similar to other testing setups (2 Gen setups to C)", "ledger 2026-12-15-genmove-1214"),
 ("2026-12-16", "ST1-REVIVE", "Promote after close (Graveyard to G, from 12-17)", "ledger 2026-12-17-st1-revive"),
 ("2026-12-18", "ORIGVAR request", "fill half the remaining seats with variants of the original research (1 of 13 seats filled)", "ledger 2026-12-21-origvar-1218"),
 ("2026-12-20", "GEN-FILL-1221", "We also need to fill those remaining seats with generated setups. Empty seats means less testing. Fill enough seats with generated setups that every setup still has a chance to be signaled. Do not over crowd and be conscious of similar setups in the same account.", "ledger 2026-12-21-gen-fill-1221"),
 ("2026-12-22 10:05 ET", "SEAT-MIN", "YES: per-setup 5% test counts only setups with >= 10 signals in the 5-session window; from that evening's audit (session 12-23)", "decisions.json; owner_inbox/2026-12-22.md"),
 ("2026-12-22 13:25 ET", "SEATS-30", "HOLD at 25; re-ask when accounts near 25", "decisions.json; owner_inbox/2026-12-22.md"),
 ("open since 2026-12-04", "WB-HELD-IN", "no confirmed answer: 9 Tier B copies held by the skeptic bar + 11 barred / other; recommendation on card = keep held", "decisions.json")]
sens = {n: {k: tab(ledger(**kw))[k] for k in ("all", "holdout", "holdout_ex_1224")} for n, kw in dict(
    no_holds=dict(use_hold=False), existing_picks_only_no_unrun_batch=dict(use_batch=False), drop_picks_the_notes_are_silent_on=dict(use_silent=False), if_pool1222_had_been_approved=dict(pool1222=True)).items()}
out = dict(note="Educational only - not financial advice. Live paper unless stated; candidate counts from nightly notes and ledger; pool = 2-year screen.",
  rules_in_window="SEATS-25 12-07, ROT-B5 12-09, GEN-BATCH-10 + ROT-B6 12-15, WBDEPLOY 12-17, FRIDAY-1218 / ROT-B7 / GEN-WEEKLY / GEN-FILL 12-21, SEAT-MIN from the 12-22 evening audit",
  precedence=__doc__, empty_by_session={d: sum(empty[d].values()) for d in SEAT}, empty_by_account={k: sum(empty[d][k] for d in SEAT) for k in AC}, causes=tab(L),
  by_session={d: {c: L[L.date == d][c + "_cause"].value_counts().sort_index().to_dict() for c in ("gate", "binding")} for d in SEAT},
  account_empty_spells=gapspells, account_cause_spells=dict(sp), d1_seat_days_on_silent_notes=sil, sensitivity=sens, nightly=night, flow=flowsum,
  supply_cap_for_t4={n: dict(audit_free=int(q.gate_cause.isin(["d1", "d2", "e", "f"]).sum()), with_eligible_candidate=int((q.gate_cause == "d1").sum()), plus_held_copies=int(q.gate_cause.isin(["d1", "d2"]).sum())) for n, q in (("holdout", L[L.date.isin(HOLD)]), ("holdout_ex_1224", L[L.date.isin(HOLD[:-1])]))},
  audit_cells_rechecked=nchk, audit_label_recheck_mismatches=recheck, notes=["The b1/b2/b3 split of the binding column depends on account order; only its total means anything.", "Held copies (d2) are an upper bound: 9 Tier B copies passed the copy rule but still lost on one test leg; the card recommends keeping them held.", "Supply here means no candidate allowed by the rules then; the generator itself made 200 screened picks on 12-22 (2-year screen, not an approved source)."], owner_decisions=[dict(zip(("date", "code", "decision", "source"), x)) for x in dec],
  configurations=dict(planned=1, exploratory=5, list=["T3 main ledger (gate + binding columns)", *sens, "arena flow / leak rate"]))
json.dump(out, open(f"{HERE}/results.json", "w"), indent=1, ensure_ascii=False)
if __name__ == "__main__":
    print(json.dumps({k: out[k] for k in ("empty_by_session", "causes", "account_empty_spells", "account_cause_spells", "d1_seat_days_on_silent_notes", "flow", "supply_cap_for_t4", "audit_cells_rechecked", "audit_label_recheck_mismatches")}, indent=0))
    for n, v in sens.items(): print(n, json.dumps(v))
    print(F.to_string(max_colwidth=34))
