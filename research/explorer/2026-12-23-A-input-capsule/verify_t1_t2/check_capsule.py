"""Independent check of the T1 capsules: hashes, sizes, inputs vs live, leaks. No import of T1 code.
usage: check_capsule.py <scratch> <out.json>   Educational only - not financial advice."""
import gzip, hashlib, io, json, pickle, sqlite3, subprocess, sys, types
from pathlib import Path
import numpy as np, pandas as pd, zstandard as zstd
S = Path(sys.argv[1]); X = S / "verify_t12/x"; NY = "America/New_York"
sys.path.insert(0, "/home/user/MCF")
BR = {a: "mcf-data" + ("" if a == "primary" else "-" + a) for a in "primary testing testing2 gen graveyard livelab explore1 testingd testinge testingf".split()}
def git(*a): return subprocess.run(["git", "-C", "/home/user/MCF", *a], capture_output=True, check=True).stdout
def z1(b): return len(zstd.ZstdCompressor(level=19, compression_params=zstd.ZstdCompressionParameters.from_level(9, window_log=27, enable_ldm=True)).compress(b)) if 0 else len(zstd.ZstdCompressor(compression_params=zstd.ZstdCompressionParameters.from_level(9, window_log=27, enable_ldm=True)).compress(b))
Q = pd.read_parquet(S / "tables/quotes.parquet"); Q["day"] = Q.t.str[:10]
P = pd.read_parquet(S / "tables/polls.parquet", columns=["account", "day", "t", "n"])
R = {}
for D in sorted(p.name for p in X.iterdir()):
    d = X / D; M = json.loads((d / "manifest.json").read_text()); r = {}
    disk = {str(p.relative_to(d)) for p in d.rglob("*") if p.is_file()} - {"manifest.json"}
    r["sha_bad"] = [n for n, f in M["files"].items() if hashlib.sha256((d / n).read_bytes()).hexdigest() != f["sha256"]]
    r["set_diff"] = sorted(disk ^ set(M["files"])); r["replay_ready"] = M["replay_ready"]; r["missing"] = M["missing"]
    r["mb"] = round((S / f"capsules/capsule-{D}.tar.zst").stat().st_size / 1e6, 3)
    # own size per item: polls, one stream; bars and priors alone
    pol = b"".join((d / f"polls/{a}.jsonl").read_bytes() for a in BR)
    r["polls_raw_mb"] = round(len(pol) / 1e6, 2); r["polls_zstd_mb"] = round(z1(pol) / 1e6, 2)
    r["polls_zstd_sep_mb"] = round(sum(z1((d / f"polls/{a}.jsonl").read_bytes()) for a in BR) / 1e6, 2)
    r["bars_mb"] = round(((d / "bars/1min.parquet").stat().st_size + (d / "bars/1day.parquet").stat().st_size) / 1e6, 2); r["priors_zstd_mb"] = round(z1((d / "priors/live.pkl").read_bytes()) / 1e6, 2)
    # polls + quotes byte-equal to branch; stored size there
    st = 0; pe = qe = True
    for a, b in BR.items():
        for k in ("polls", "quotes"):
            fs = git("ls-tree", "-r", "--name-only", f"origin/{b}", f"{k}/{D}/").decode().split(); g = [git("show", f"origin/{b}:{f}") for f in sorted(fs)]
            L = [l for x in g for l in gzip.decompress(x).splitlines()]; C = (d / f"{k}/{a}.jsonl").read_bytes().splitlines()
            if k == "polls": st += sum(map(len, g)); pe &= sorted(L) == sorted(C)
            else: qe &= sorted(L) == sorted(C)
    r["polls_stored_mb"] = round(st / 1e6, 2); r["polls_rows_equal_branch"] = pe; r["quotes_rows_equal_branch"] = qe
    # universe / setups / earnings / poll n / journal
    U = {}; r["universe"] = {}
    for a in BR:
        u = pd.read_csv(d / f"universe/{a}.csv", keep_default_na=False); U[a] = u; bt = pd.to_datetime(u.built_at.iloc[0]).tz_convert(NY); e = json.loads((d / f"earnings/{a}.json").read_text())["symbols"]
        ns = sorted(P[(P.day == D) & (P.account == a)].n.unique()); w = len(set(u.symbol) - set(e)); con = sqlite3.connect(d / f"journal/{a}.db"); live = sqlite3.connect(f"file:{S}/tables/{a}.db?mode=ro", uri=True)
        q = "select symbol,strategy,side,ts,ref_price,stop,status,reason from signals where run_id=1 and day=? order by id"; s1 = con.execute(q, (D,)).fetchall(); s2 = live.execute(q, (D,)).fetchall()
        t = "select symbol,strategy,entry_time,entry,exit,r_multiple from trades where run_id=1 and date=? order by id"; t1 = con.execute(t, (D,)).fetchall(); t2 = live.execute(t, (D,)).fetchall()
        od = con.execute("select count(*) from signals where day<>?", (D,)).fetchone()[0]
        qr = Q[(Q.day == D) & (Q.account == a)]; k1 = sorted((x.t, x.sym, x.strat, x.side, x.status) for x in qr.itertuples()); k2 = sorted((x[3], x[0], x[1], x[2], x[6]) for x in s1)
        r["universe"][a] = dict(built=str(bt)[:19], day_ok=str(bt.date()) == D, before_open=bt.strftime("%H:%M") < "09:30", n_uni_minus_earn=w, poll_n=[int(x) for x in ns], sig_eq=s1 == s2, trd_eq=t1 == t2, n_sig=len(s1), other_day_rows=od, quote_keys_eq_signals=k1 == k2, setups_eq=(d / f"setups/{a}.json").read_bytes() == git("show", f"origin/{BR[a]}:setups/{D}.json"))
    # bars
    m = pd.read_parquet(d / "bars/1min.parquet"); ts = pd.DatetimeIndex(m.ts).tz_convert(NY); uni = set().union(*[set(u.symbol) for u in U.values()])
    r["bars1"] = dict(first=str(ts.min()), last=str(ts.max()), minutes=int(ts.strftime("%H:%M").nunique()), dup=int(m.duplicated(["symbol", "ts"]).sum()), uni_missing=len(uni - set(m.symbol.astype(str))))
    y = pd.read_parquet(d / "bars/1day.parquet"); y["day"] = pd.DatetimeIndex(y.ts).tz_convert(NY).strftime("%Y-%m-%d"); dd = y[y.day == D].set_index("symbol")
    m["symbol"] = m.symbol.astype(str); g = m.assign(ts=ts).sort_values("ts").groupby("symbol").close.last(); j = (g / dd.close.reindex(g.index)).dropna(); r["bars1"]["close_vs_daily_off20pct"] = {k: round(float(v), 3) for k, v in j[(j > 1.2) | (j < .8)].items()}; r["bars1"]["n_cmp"] = len(j)
    sig = pd.concat([pd.read_sql("select symbol,ts,ref_price from signals where run_id=1", sqlite3.connect(d / f"journal/{a}.db")) for a in BR]); sg = sig.groupby("symbol").ref_price.median(); rg = m.groupby("symbol").close.median(); j2 = (sg / rg).dropna(); r["bars1"]["live_ref_vs_bars_off20pct"] = {k: round(float(v), 3) for k, v in j2[(j2 > 1.25) | (j2 < .8)].items()}; r["bars1"]["live_ref_n"] = len(j2)
    # priors: leaks + match with live's universe + independent rebuild from daily bars
    pr = pickle.loads((d / "priors/live.pkl").read_bytes()); prev = y[y.day < D].day.max(); mx = max(p.tail5.index.max() for p in pr.values() if p.tail5 is not None and len(p.tail5))
    u = U["testing"].set_index("symbol"); c = pd.DataFrame({"pc": {s: p.prev_close for s, p in pr.items()}, "adv": {s: p.adv for s, p in pr.items()}, "atr": {s: p.atr for s, p in pr.items()}}).join(u[["price", "adv", "atr"]], rsuffix="_u", how="inner")
    yb = y[y.day < D].sort_values("day"); lc = yb.groupby("symbol").close.last(); dvol = (yb.close * yb.volume).groupby(yb.symbol).apply(lambda z: z.tail(20).mean())
    q0 = pd.Series({s: p.prev_close for s, p in pr.items()})
    r["priors"] = dict(n=len(pr), uni_without_prior=len(uni - set(pr)), last_tail5=str(mx), last_daily=prev, tail5_leak=not str(mx.date()) < D, prev_close_eq_live_pct=round(100 * float(np.isclose(c.pc, c.price, rtol=1e-6).mean()), 2), adv_within1_pct=round(100 * float(((c["adv"] / c.adv_u - 1).abs() < .01).mean()), 2), atr_within1_pct=round(100 * float(((c.atr / c.atr_u - 1).abs() < .01).mean()), 2), atr_within5_pct=round(100 * float(((c.atr / c.atr_u - 1).abs() < .05).mean()), 2), prev_close_eq_daily_pct=round(100 * float(np.isclose(q0, lc.reindex(q0.index), rtol=1e-6).mean()), 2), no_profile=sum(p.avg_cum is None for p in pr.values()), stale_tail=sum(p.tail5 is None or not len(p.tail5) or str(p.tail5.index[-1].date()) != prev for p in pr.values()))
    v = pd.Series({s: float(p.avg_cum[-1]) / p.avg_volume for s, p in pr.items() if p.avg_cum is not None and p.avg_volume}); r["priors"]["profile_full_day_vs_avgvol_p1_50_99"] = [round(float(x), 3) for x in v.quantile([.01, .5, .99])]
    t5 = pd.Series({s: float(p.tail5.close.iloc[-1]) / p.prev_close for s, p in pr.items() if p.tail5 is not None and len(p.tail5)}); r["priors"]["tail5_vs_prevclose_off20pct"] = {k: round(float(x), 2) for k, x in t5[(t5 > 1.25) | (t5 < .8)].items()}
    # universe price on late starts: today's bars?
    b0 = m.assign(hm=ts.strftime("%H:%M")); pu = u.price; hi = b0[b0.hm < "10:05"].groupby("symbol").high.max(); lo = b0[b0.hm < "10:05"].groupby("symbol").low.min(); k = pu.index.intersection(hi.index); r["universe_price"] = dict(eq_prev_close_pct=round(100 * float(np.isclose(pu.reindex(k), lc.reindex(k), rtol=1e-6).mean()), 1), within_todays_early_range_pct=round(100 * float(((pu[k] <= hi[k] + 1e-6) & (pu[k] >= lo[k] - 1e-6)).mean()), 1))
    r["borrow"] = {k: json.loads((d / "borrow/info.json").read_text()).get(k) for k in ("day", "fetched_at_et")}; r["code"] = json.loads((d / "code.json").read_text())["code_commit"]
    R[D] = r; print(D, json.dumps(r, default=str), flush=True)
mb = [r["mb"] for r in R.values()]; tot = dict(mean_mb=np.mean(mb), min=min(mb), max=max(mb), gb_year=np.mean(mb) * 252 / 1e3, mean_wo_bars=np.mean([r["mb"] - r["bars_mb"] for r in R.values()]), polls_raw=np.mean([r["polls_raw_mb"] for r in R.values()]), polls_stored=np.mean([r["polls_stored_mb"] for r in R.values()]), polls_zstd=np.mean([r["polls_zstd_mb"] for r in R.values()]), polls_zstd_separately=np.mean([r["polls_zstd_sep_mb"] for r in R.values()]))
print({k: round(float(v), 2) for k, v in tot.items()}); json.dump({"totals": {k: round(float(v), 3) for k, v in tot.items()}, "sessions": R}, open(sys.argv[2], "w"), indent=1, default=str)
