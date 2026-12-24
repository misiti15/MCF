"""Independent re-computation of T2 (seat audit). Reads journals and frozen setups files directly; shares no code with t2_audit.
Live only (paper, run 1), Testing A-H. Educational only - not financial advice.   python3 verify_t2.py <tree dir> [out.json]
results.json = this output under "numbers", plus the written corrections."""
import json, os, sqlite3, sys
from collections import Counter, defaultdict
from datetime import datetime
import numpy as np
from scipy import stats
TREE = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__))
K = dict(H="primary", G="testing", A="testing2", B="explore1", C="livelab", D="testingd", E="testinge", F="testingf")
CORE = {"lot cap", "opposite side held", "daily loss limit"}
ep = lambda x: datetime.fromisoformat(str(x).replace("Z", "+00:00"))
sig, trd, EN = [], defaultdict(list), {}
for a, d in K.items():
    c = sqlite3.connect(f"file:{TREE}/{d}/journal.db?mode=ro", uri=True)
    for day, ts, sym, st, side, status, rs in c.execute("select substr(day,1,10),ts,symbol,strategy,side,status,reason from signals where run_id=1 and day>='2026-11-30' and substr(day,1,10)<='2026-12-24'"):
        rs = (rs or "").strip().lower(); assert not any(w in rs for w in ("twin", "max positions", "buying power", "slot")), rs
        sig.append((a, day, st, sym, side, status, rs, ts))
    for sym, st, side, e, x, day in c.execute("select symbol,strategy,side,entry_time,exit_time,substr(date,1,10) from trades where run_id=1 and date>='2026-12-07'"):
        trd[a, day, sym].append((st, side, e, x))
    for f in os.listdir(f"{TREE}/{d}/setups"):
        if "2026-12-02" <= f[:10] <= "2026-12-24":
            EN[a, f[:10]] = {k for k, v in json.load(open(f"{TREE}/{d}/setups/{f}"))["strategies"].items() if v.get("enabled")}
    c.close()
DAYS = sorted({x[1] for x in sig}); AR = [d for d in DAYS if d >= "2026-12-02"]
def tab(halted):
    t = defaultdict(lambda: [0, 0, 0]); R = CORE | ({"halted"} if halted else set())
    for a, d, st, _, _, status, rs, _ in sig:
        z = t[a, d, st]; z[0] += status == "skipped" and rs in R; z[1] += 1; z[2] += status == "submitted"
    return t
def tot(t, a, days, only=None):
    g = defaultdict(lambda: np.zeros(3))
    for (x, d, st), v in t.items():
        if x == a and d in days and (only is None or st in only): g[st] += v
    return g
def judge(t, a, days, seatmin):
    g = tot(t, a, days); k, n, u = sum(g.values(), np.zeros(3)); bad = {s: v for s, v in g.items() if v[0] / v[1] > .05}
    big = {s for s in bad if bad[s][1] >= 10}
    h = "b1" if k / n > .01 else "b2" if big else "b3" if bad and not seatmin else "PASS"
    return h, int(k), int(n), bad, big, int(u)
# published verdicts, transcribed separately from the notes: accounts that PASS (everything else FAIL; 12-16 G,H not audited)
PASSES = {"12-04": "BE", "12-07": "B", "12-08": "B", "12-09": "ABD", "12-10": "ABD", "12-11": "ABC", "12-14": "GABCF", "12-15": "GABCDF",
          "12-16": "ABCDF", "12-17": "GBCDF", "12-18": "GBCD", "12-21": "BC", "12-22": "ABC", "12-23": "HABE"}
def run(halted):
    t = tab(halted); aud = []; o = {}; agree = 0
    for e, ps in PASSES.items():
        e = "2026-" + e; i = DAYS.index(e); w = DAYS[i - 4:i + 1]; assert len(w) == 5
        for a in K:
            if e == "2026-12-16" and a in "GH": continue
            h, k, n, bad, big, u = judge(t, a, w, e >= "2026-12-22"); pub = "PASS" if a in ps else "FAIL"
            agree += (h == "PASS") == (pub == "PASS")
            use = big if e >= "2026-12-22" else set(bad)
            aud.append(dict(end=e, i=i, a=a, pub=pub, half=h, k=k, n=n, bad=use, badall=set(bad), one=h in ("b2", "b3") and max(bad[s][0] for s in use) == 1))
    f = [x for x in aud if x["pub"] == "FAIL"]; oneset = [x for x in f if x["half"] in ("b2", "b3")]
    ds = {(x["a"], j) for x in oneset for j, s in enumerate(sig) if s[0] == x["a"] and s[1] in DAYS[x["i"] - 4:x["i"] + 1] and s[2] in x["badall"] and s[5] == "skipped" and s[6] in CORE | ({"halted"} if halted else set())}
    o["audit"] = dict(distinct_audits=len(aud), agree=agree, fails=len(f), halves=Counter(x["half"] for x in f), b1_by_acct=Counter(x["a"] for x in f if x["half"] == "b1"),
        one_skip=sum(x["one"] for x in oneset), distinct_skips=len(ds), distinct_setups=len({(x["a"], s) for x in oneset for s in x["badall"]}),
        after_seatmin=[(x["end"], x["a"], x["half"], x["one"]) for x in f if x["end"] >= "2026-12-22"], E_counts={x["end"]: f"{x['k']}/{x['n']}" for x in aud if x["a"] == "E" and x["end"] <= "2026-12-08"})
    def t2a(drop):
        r = []
        for x in aud:
            nx = [d for d in DAYS[x["i"] + 1:x["i"] + 6] if d not in drop]
            if len(nx) < 3: continue
            _, k, n, _, _, u = judge(t, x["a"], nx, False); r.append(dict(x, y=int(k / n > .01), y2=int(k / max(1, k + u) > .01), nk=k, nn=n, nx=nx))
        return r
    def cmpr(r, y="y"):
        F, P = [x[y] for x in r if x["pub"] == "FAIL"], [x[y] for x in r if x["pub"] == "PASS"]
        return f"{sum(F)}/{len(F)}", f"{sum(P)}/{len(P)}", 100 * (np.mean(F) - np.mean(P)) if F and P else None
    def bt(r, key):
        rng = np.random.default_rng(7); ks = sorted({x[key] for x in r}); m = np.array([[sum(x["y"] for x in r if x[key] == c and x["pub"] == p) if q else sum(1 for x in r if x[key] == c and x["pub"] == p) for p in ("FAIL", "PASS") for q in (1, 0)] for c in ks], float)
        z = m[rng.integers(0, len(ks), (10000, len(ks)))].sum(1); z = z[(z[:, 1] > 0) & (z[:, 3] > 0)]; return np.percentile(100 * (z[:, 0] / z[:, 1] - z[:, 2] / z[:, 3]), [2.5, 97.5]).round(1).tolist()
    for nm, drop in (("with_1224", ()), ("no_1224", ("2026-12-24",))):
        r = t2a(drop); nh = [x for x in r if x["a"] != "H"]
        no = [x for x in r if x["end"] in ("2026-12-04", "2026-12-11", "2026-12-18")]
        o["T2a_" + nm] = dict(rows=len(r), all=cmpr(r), day=bt(r, "end"), account=bt(r, "a"), no_H=cmpr(nh), non_overlap=cmpr(no), non_overlap_no_H=cmpr([x for x in no if x["a"] != "H"]),
            halves={h: cmpr([x for x in r if x["pub"] == "PASS" or x["half"] == h])[0] for h in ("b1", "b2", "b3")}, b1_acct={a: f"{sum(x['y'] for x in r if x['half'] == 'b1' and x['a'] == a)}/{sum(1 for x in r if x['half'] == 'b1' and x['a'] == a)}" for a in "HAD"},
            hits_not_H=[(x["a"], x["end"], x["pub"], x["nk"], x["nn"]) for x in r if x["y"] and x["a"] != "H"], H_hits=[(x["end"], x["pub"], x["nk"], x["nn"]) for x in r if x["y"] and x["a"] == "H"],
            tradeable_base=dict(all=cmpr(r, "y2"), no_H=cmpr(nh, "y2")))
        if not drop:
            rows = again = nos = 0; first = {}
            for x in r:
                if x["half"] not in ("b2", "b3") or x["pub"] != "FAIL": continue
                for s in x["badall"]:
                    v = sum((np.array(t[x["a"], d, s]) for d in x["nx"] if (x["a"], d, s) in t), np.zeros(3)); rows += 1; nos += v[1] == 0; again += v[1] > 0 and v[0] / v[1] > .05
                    first.setdefault((x["a"], s), v)
            o["repeat"] = dict(rows=rows, again=int(again), no_later=int(nos), first_fail=[int(sum(v[0] for v in first.values())), int(sum(v[1] for v in first.values()))], setups=len(first))
    # ---- T2b
    rg = lambda p, q: [d for d in AR if p <= d[5:] <= q]
    EV = {"12-07": ("BE", "HGCADF", rg("12-02", "12-04"), rg("12-07", "12-11")), "12-15": ("CF", "HGBDE", rg("12-08", "12-14"), rg("12-15", "12-18")), "12-21": ("GD", "HAEF", rg("12-15", "12-18"), rg("12-21", "12-24"))}
    o["net_ge3"] = {f"{d[5:]} {a}": len(EN[a, d]) - len(EN[a, p]) for p, d in zip(AR, AR[1:]) for a in K if abs(len(EN[a, d]) - len(EN[a, p])) >= 3}
    o["gross_additions_in_controls"] = {f"{e} {a}": len(EN[a, post[0]] - EN[a, pre[-1]]) for e, (tr, co, pre, post) in EV.items() for a in co}
    traded = {(a, d, s) for (a, d, _), v in trd.items() for s, *_ in v}
    for a, d in K.items():
        c = sqlite3.connect(f"file:{TREE}/{d}/journal.db?mode=ro", uri=True); traded |= {(a, x, s) for x, s in c.execute("select substr(date,1,10),strategy from trades where run_id=1 and exit_time is not null and date>='2026-12-02'")}; c.close()
    def did(noH=False, drop=()):
        M = {}
        for e, (tr, co, pre, post) in EV.items():
            for a in tr + co:
                if noH and a == "H": continue
                inc = set.intersection(*(EN[a, d] for d in pre + post))
                M[e, a] = [np.array([np.r_[sum((np.array(t[a, d, s]) for s in inc if (a, d, s) in t), np.zeros(3)), sum((a, d, s) in traded for s in inc), len(inc)] for d in w if d not in drop]) for w in (pre, post)]
        rt = lambda z, m: z[0] / z[1] if m == "skip" else z[3] / z[4]
        def calc(ix, m, pool):
            r = {}
            for e, (tr, co, *_ ) in EV.items():
                S = {a: [M[e, a][w][ix[e][w]].sum(0) for w in (0, 1)] for a in tr + co if (e, a) in M}; cs = [a for a in co if a in S]
                ct = rt(sum(S[a][1] for a in cs), m) - rt(sum(S[a][0] for a in cs), m) if pool else np.mean([rt(S[a][1], m) - rt(S[a][0], m) for a in cs])
                for a in tr: r[e, a] = 100 * (rt(S[a][1], m) - rt(S[a][0], m) - ct)
            return r
        L = {e: [len(M[e, EV[e][0][0]][w]) for w in (0, 1)] for e in EV}; full = {e: [np.arange(n) for n in L[e]] for e in EV}; rng = np.random.default_rng(7); out = {}
        draws = [{e: [rng.integers(0, n, n) for n in L[e]] for e in EV} for _ in range(4000)]
        for m, pool in (("skip", 0), ("skip", 1), ("act", 0)):
            r = calc(full, m, pool); b = np.percentile([np.mean(list(calc(x, m, pool).values())) for x in draws], [2.5, 97.5]); dt = [np.mean([v for (e, _), v in r.items() if e == q]) for q in EV]
            h = stats.t.ppf(.975, 2) * np.std(dt, ddof=1) / np.sqrt(3)
            out[m + ("_pooled" if pool else "_mean")] = dict(events={f"{e} {a}": round(v, 2) for (e, a), v in r.items()}, mean=round(np.mean(dt), 3), boot=b.round(2).tolist(), t=[round(np.mean(dt) - h, 2), round(np.mean(dt) + h, 2)], upper=round(max(b[1], np.mean(dt) + h), 2))
        if not noH and not drop: out["raw"] = {f"{e} {a}": " -> ".join(f"{int(x.sum(0)[0])}/{int(x.sum(0)[1])}" for x in v) for (e, a), v in M.items()}
        return out
    o["T2b"] = dict(base=did(), no_H=did(True), no_1202=did(drop=("2026-12-02",)), no_1224=did(drop=("2026-12-24",)), no_1202_no_H=did(True, ("2026-12-02",)))
    # ---- direct blockers
    def holders(s, slack=60):
        a, d, st, sym, side, _, rs, ts = s; T = ep(ts).timestamp()
        return {x[0] for x in trd[a, d, sym] if ep(x[2]).timestamp() <= T + slack and ep(x[3]).timestamp() >= T - slack and (rs == "lot cap" or x[1] == -side)}
    n = b = u = k = 0; hit = Counter(); unk = 0; per = {}
    n24 = b24 = 0
    for e, (tr, _, pre, post) in EV.items():
        for a in tr:
            inc = set.intersection(*(EN[a, d] for d in pre + post)); new = EN[a, post[0]] - EN[a, pre[-1]]; q = [s for s in sig if s[0] == a and s[1] in post and s[2] in inc]; c = 0
            for s in q:
                u += s[5] == "submitted"
                if s[5] == "skipped" and s[6] in CORE:
                    k += 1; h = holders(s); unk += not h
                    if h & new: c += 1; hit[s[1]] += 1
            n += len(q); b += c; per[f"{e} {a}"] = f"{c}/{len(q)}"; n24 += sum(s[1] != "2026-12-24" for s in q)
    o["direct"] = dict(blocked=b, signals=n, signals_no1224=n24, upper=100 * stats.beta.ppf(.975, b + 1, n - b), by_day=hit, per=per, unknown_holder=unk, tradeable=u + k, pct_tradeable=100 * b / (u + k), upper_tradeable=100 * stats.beta.ppf(.975, b + 1, u + k - b), upper_tradeable_one_sided=100 * stats.beta.ppf(.95, b + 1, u + k - b))
    base = {a: EN[a, "2026-12-04"] for a in K}; c = Counter(); H = 0; w = [s for s in sig if s[1] >= "2026-12-07"]; H2 = Counter()
    for s in w:
        if s[5] == "skipped" and s[6] in ("lot cap", "opposite side held"):
            h = holders(s); lose = "added" if s[2] not in base[s[0]] else "inc"; ho = "unknown" if not h else "added" if h - base[s[0]] else "inc"; c[lose + "<-" + ho] += 1; H += s[0] == "H"; H2[s[0], lose, ho] += s[0] == "H"
    o["blockers_since_1207"] = dict(total=sum(c.values()), H=H, table=c, H_table={str(q): v for q, v in H2.items() if v},
        added=f"{sum(s[5]=='skipped' and s[6] in CORE for s in w if s[2] not in base[s[0]])}/{sum(s[2] not in base[s[0]] for s in w)}", inc=f"{sum(s[5]=='skipped' and s[6] in CORE for s in w if s[2] in base[s[0]])}/{sum(s[2] in base[s[0]] for s in w)}")
    g = Counter((s[0], s[2]) for s in sig if s[1] >= "2026-12-18"); o["setups_10_19"] = [sum(10 <= v < 20 for v in g.values()), len(g)]
    return o
out = dict(source="Live, run 1, Testing A-H; educational only - not financial advice", as_t2_halted_not_counted=run(False), halted_counted_as_account_halt=run(True))
json.dump(out, open(sys.argv[2] if len(sys.argv) > 2 else f"{HERE}/numbers.json", "w"), indent=1, default=lambda x: x.item() if hasattr(x, "item") else str(x))
