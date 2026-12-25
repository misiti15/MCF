"""A10 build 2: redraw the 22 runs' specs from their seeds; check against the registry; save specs_raw.pkl + match table.
Educational only - not financial advice."""
import itertools, json, pickle
import numpy as np, pandas as pd
from panel import PANEL, SC, Panel, run_files
from mcf.research.generator import spec as S, seeds as SD
from mcf.research.generator.spec import Spec


def to_spec(d):
    return Spec(d["side"], d["window"], d["geom"], float(d["min_adv"]), [tuple(c) for c in d["conds"]])


def seed_universe():
    """Every spec the Setup lab translation can make (all layer combinations x window or none), key -> spec."""
    L = SD.LAYER_MAP
    groups = [[k for k in L if k.startswith("RSI14")], [k for k in L if "SMA" in k], [k for k in L if "VWAP" in k],
              [k for k in L if k.startswith("gap")], [k for k in L if "open" in k], [k for k in L if k.startswith("new")]]
    assert sum(map(len, groups)) == len(L)
    out = {}
    for combo in itertools.product(*[[None] + g for g in groups]):
        lay = [c for c in combo if c]
        if not 1 <= len(lay) <= 4:
            continue
        cs = [c for x in lay for c in L[x]]
        for side in ("long", "short"):
            for w in [None] + list(S.WINDOWS):
                for s in SD.variants(side, w, cs):
                    out.setdefault(s.key(), s)
    return out


def neighbours(s, qset):
    """Same draw with thresholds moved by at most 2 rounding steps (7 for the two prior-day-level distances) or to the value of a quantile within +-0.4 points."""
    opts = []
    for n, op, v in s.conds:
        if n in S.CONTEXT or op == "==":
            opts.append([v])
            continue
        o = {v} | qset.get((n, op, v), set())
        if v:
            mag = 10 ** (np.floor(np.log10(abs(v))) - 1)
            m = 7 if n in ('dist_pdl_atr', 'dist_pdh_atr') else 2          # these two sit near zero: more noise
            o |= {S.nice(v + j * mag) for j in range(-m, m + 1)}
        opts.append(sorted(o))
    for vs in itertools.product(*opts):
        yield Spec(s.side, s.window, s.geom, s.min_adv, [(c[0], c[1], x) for c, x in zip(s.conds, vs)])


def qnear(P, seed):
    """(indicator, op, table value) -> values the same quantile takes at q +- 0.004 (sampling / rebuild noise)."""
    rng = np.random.default_rng(seed)
    tr = np.flatnonzero(P.split == 0)
    pick = np.sort(rng.choice(tr, size=min(400_000, len(tr)), replace=False))
    out = {}
    for k in S.IND:
        v = P.a[k][pick].astype(np.float64)
        v = v[np.isfinite(v)]
        for op, qs in (("<=", S.QUANT_LO), (">=", S.QUANT_HI)):
            for q in qs:
                near = np.quantile(v, [q + d for d in (-.004, -.002, 0, .002, .004)])
                out.setdefault((k, op, S.nice(near[2])), set()).update(S.nice(x) for x in near)
    return out


def main():
    P = Panel(lambda d: d <= "2025-12-31")
    runs = run_files()
    seeds = seed_universe()
    print("seed universe", len(seeds), "train rows", int((P.split == 0).sum()), flush=True)
    seen, gen_fams, rows, table = set(), set(), [], []
    for run, d, keys in runs:
        ks, n_seed = set(keys), (d.get("seeds") or {}).get("seeds", 0)
        q = SC.quantile_table(P, seed=d["seed"])
        # (a) plain redraw with the generator's own code
        sk = keys[:n_seed]
        sp, rej = SC.generate(q, d["n_tried"] - n_seed, d["seed"], seen | set(sk), set(gen_fams))
        raw = [s.key() for s in sp]
        raw_match = len(set(raw) & ks) / len(raw)
        pos = float(np.mean([a == b for a, b in zip(raw, keys[n_seed:])]))
        # (b) the same random stream, thresholds moved by rounding noise until the logged hash fits
        qset = qnear(P, d["seed"])
        rng, found, miss = np.random.default_rng(d["seed"]), {}, []
        tries = d["n_tried"] - n_seed + sum(d["rejected_before_screen"].values())
        for _ in range(tries):
            s = S.random_spec(rng, q)
            if not S.valid(s)[0]:
                continue
            k = s.key()
            if k in ks:
                found.setdefault(k, (s, "exact"))
                continue
            for t in neighbours(s, qset):
                if t.key() in ks:
                    found.setdefault(t.key(), (t, "rounding"))
                    break
            else:
                if k not in seen and s.family() not in gen_fams:
                    miss.append(s)
        for k in sk:
            if k in seeds:
                found[k] = (seeds[k], "lab seed")
        top = {f["key"]: f for f in d["top50_finalists"]}
        picks = {p["screen"]["key"]: p for p in d["picks"]}
        n_added = 0
        for k, sd in [(k, f["spec"]) for k, f in top.items()] + [(k, p["spec"]) for k, p in picks.items()]:
            s = to_spec(sd)
            assert s.key() == k and k in ks, (run, k)
            if k not in found:
                found[k] = (s, "from run file")
                n_added += 1
        t1 = [k for k, f in top.items() if f["tier1"]]
        assert len(t1) == d["n_tier1"], (run, len(t1), d["n_tier1"])
        how = pd.Series([v[1] for v in found.values()]).value_counts()
        rec = dict(run=run, seed=d["seed"], tried=d["n_tried"], lab_seeds=n_seed, lab_seeds_found=int(how.get("lab seed", 0)),
                   plain_match=raw_match, same_position=pos, rej_logged=json.dumps(d["rejected_before_screen"]), rej_redraw=json.dumps(rej),
                   exact=int(how.get("exact", 0)), rounding=int(how.get("rounding", 0)), from_run_file=n_added,
                   confirmed_share=len(found) / len(ks), confirmed_wo_run_file=(len(found) - n_added) / len(ks), not_confirmed=len(miss),
                   tier1=len(t1), tier1_plain=len(set(t1) & (set(raw) | set(sk))), tier1_found_wo_run_file=sum(found[k][1] != "from run file" for k in t1),
                   top50_plain=len(set(top) & (set(raw) | set(sk))))
        table.append(rec)
        print({k: (round(v, 4) if isinstance(v, float) else v) for k, v in rec.items()}, flush=True)
        for k, (s, h) in found.items():
            rows.append((run, k, s, h, True))
        for s in {s.key(): s for s in miss}.values():
            rows.append((run, s.key(), s, "redraw only", False))
        seen |= ks
        gen_fams |= {to_spec(p["spec"]).family() for p in d["picks"]}
    pickle.dump(rows, open(PANEL / "specs_raw.pkl", "wb"))
    pd.DataFrame(table).to_csv(PANEL / "match.csv", index=False)
    print("REDRAW-OK", len(rows))


if __name__ == "__main__":
    main()
