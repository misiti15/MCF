"""Turn the fit-screen picks (screen.json) into pre-registered Workbench copies: <parent>-WB<n> module + config stub +
variants.jsonl lineage (python -m mcf.research.workbench spawn for the first part the CLI can express; the second part,
and new gate layers the CLI cannot express, are written into the same files by hand, both parts recorded). Writes
prereg.json (id, parent, parts, spec, fit stats) for score.py. Engine root = WBT/root (live trunk), WT = a staging tree
with the repo layout. WB-QUEUE-1222: copies are written under research/wb_queue_1222/copies/<parent>/ (research only,
no account loads them; ids <parent>-WB<n>, n = next unused for that parent: none existed, so WB1..).
Usage: python materialize.py screen.json prereg.json WT. Educational only - not financial advice."""
import copy, json, re, sys
from pathlib import Path
import yaml
sys.path.insert(0, str(Path(__file__).parent))
import evalx as E
from mcf.report import blueprint as BP
from mcf.research import workbench as WB

ROUND = "WB-QUEUE-1222"
TODAY = "2026-12-22"
import mechanism as MX   # WB-QUEUE-1222: every copy carries its pre-registered mechanism
CLI_KEYS = {"window": "window", "geom": "geom", "r_frac": "r_atr_frac", "spy_exit": "spy_exit_pct", "refire": "refire",
            "min_adv": "min_adv"}


def parts_of(spec, st, conds):
    """ordered [(kind, key, old, new, text)] ; kind cfg | cond | clause."""
    out = []
    cn = {c[0]: c for c in conds}
    for k, v in spec.items():
        if k == "parent":
            continue
        if k == "gates":
            for f, op, val in v:
                if f in cn and cn[f][1] == op:
                    out.append(("cond", f"cond.{f}", cn[f][2], round(float(val), 6), f"{f} {op} {cn[f][2]:g} -> {val:.4g}"))
                else:
                    out.append(("clause", f, op, val, f"new layer: {f} {op} {val}"))
        elif k == "window":
            out.append(("cfg", "window", [st["w_lo"], st["w_hi"]], list(v), f"window -> {v[0]}-{v[1]}"))
        elif k == "geom":
            out.append(("cfg", "geom", st["geom"], v, f"geom {st['geom']} -> {v}"))
        elif k == "r_frac":
            out.append(("cfg", "r_atr_frac", 0.25, v, f"r_atr_frac 0.25 -> {v}"))
        elif k == "spy_exit":
            out.append(("cfg", "spy_exit_pct", st["spy_exit"], v, f"spy_exit_pct -> {v}"))
        elif k == "refire":
            out.append(("cfg", "refire", st["refire"], v, f"refire {st['refire']} -> {v}"))
        elif k == "cooldown":
            out.append(("cfgx", "refire_cooldown", st["cooldown"], v, f"refire_cooldown -> {v}"))
        elif k == "min_adv":
            out.append(("cfg", "min_adv", st["min_adv"], v, f"min_adv {st['min_adv']:g} -> {v:g}"))
        elif k == "tstop":
            out.append(("cfgx", "time_stop_min", st["tstop"], v, f"time_stop_min -> {v}"))
        elif k == "tstop_r":
            out.append(("cfgx", "time_stop_min_r", st["tstop_r"], v, f"time_stop_min_r -> {v}"))
        elif k == "trail":
            if v is None:
                out.append(("cfgx", "trail_r", 1.0, None, "trail off"))
            else:
                out.append(("cfgx", "trail_r", None, v[1], f"trail_r -> {v[1]}"))
                out.append(("cfgx", "trail_after_r", None, v[0], f"trail_after_r -> {v[0]}"))
        else:
            raise KeyError(k)
    return out


def clause_code(f, op, val):
    if f in ("spy_fo", "qqq_fo", "breadth", "breadth_open"):
        a = f'(df["{f}"].to_numpy(dtype=float) if "{f}" in df else np.full(len(df), np.nan))'
    elif f == "gap":
        a = 'df["gap"].to_numpy(dtype=float)'
    elif f == "entry":
        a = 'df["close"].to_numpy(dtype=float)'
    elif f == "dow":
        return f"~np.isin(_wb_dow(df), {list(val)})"
    else:
        a = f'_wb_ind(df, "{f}")'
    return f"({a} {op} {float(val)!r})"


HELPERS = '''

# ---- Workbench layer ({rid}, {round}; added by hand: the spawn CLI cannot express a new gate layer) ----
def _wb_dow(df):
    import pandas as _wb_pd
    if "date" in df:
        return _wb_pd.to_datetime(df["date"]).dt.dayofweek.to_numpy()
    return _wb_pd.DatetimeIndex(df.index).dayofweek.to_numpy()


def _wb_ind(df, name):
    from mcf.research.arena.indicators import compute as _wb_compute
    return _wb_compute(df, names=[name], context=False)[name].to_numpy(dtype=np.float32).astype(float)


_wb_parent_mask = mask


def mask(df):
    m = np.asarray(_wb_parent_mask(df), dtype=bool)
    with np.errstate(invalid="ignore"):
{clauses}
    return m


LAYERS = list(globals().get("LAYERS", [])) + {layers!r}
'''


def main(screen, prereg, wt):
    S = json.load(open(screen))
    wbdir = Path(wt) / "research/wb_queue_1222/copies"
    PR = {}
    import screen as SC
    for p, r in S.items():
        if r.get("skipped"):
            PR[p] = dict(fit_last=r["fit_last"], proven=r["proven"], parent_fit=r["parent_fit"], n_configs=0, copies=[], skipped=r["skipped"])
            continue
        st = E.INV[p]
        conds = SC.conds_of(st)
        cands = [m for m in r["menu"] if m["pid"] in r["picks"]]
        cands = sorted(cands, key=lambda m: r["picks"].index(m["pid"]))
        copies = [(c["pid"], {"parent": p, **{k: (tuple(v) if k == "trail" and v else v) for k, v in c["delta"].items()}},
                   c["txt"], c["stats"]) for c in cands]
        cb = r.get("combo")
        if cb and not cb.get("rejected"):
            sp = cb["spec"]
            if "trail" in sp and sp["trail"]:
                sp["trail"] = tuple(sp["trail"])
            copies.append(("+".join(cb["pids"]), sp, " + ".join(m["txt"] for m in cands), cb["stats"]))
        out = []
        for pid, spec, txt, fst in copies:
            if "gates" in spec:
                spec["gates"] = [tuple(g) for g in spec["gates"]]
            pts = parts_of(spec, st, conds)
            bp = BP.extract(p, with_record=False)
            cli = [x for x in pts if x[0] in ("cfg", "cond")]
            first = cli[0] if cli else None
            if first:
                key, new = first[1], first[3]
                raw = f"{new[0]}-{new[1]}" if key == "window" else yaml.safe_dump(new, default_flow_style=True).strip().replace("\n...", "")
                rec = WB.spawn(p, f"{key}={raw}", note=f"{ROUND}: {txt}", out_dir=wbdir, today=TODAY)
                rest = [x for x in pts if x is not first]
            else:
                rid = WB.next_id(p, wbdir / p)
                rec = dict(id=rid, parent=p, param=None, old=None, new=None, date=TODAY, note=f"{ROUND}: {txt}",
                           parent_account=bp["account"], status="research only (not enabled in any account)", files={})
                rest = pts
            rid = rec["id"]
            pdir = wbdir / p
            mp = pdir / "modules" / f"{rid}.py"
            yp = pdir / f"{rid}.yaml"
            if not first:     # hand-written module + stub (same format as the CLI)
                src = (E.W.ROOT / bp["module"]["path"]).read_text()
                mp.parent.mkdir(parents=True, exist_ok=True)
                mp.write_text(f"# WORKBENCH VARIANT {rid} (research only, not enabled in any account)\n"
                              f"# parent: {p} ({bp['module']['path']}); {ROUND} copy, parts: {txt}; {TODAY}\n"
                              f"# Next: scored under docs/RESEARCH_RULES.md (split check + 2-year backtest). Educational only - not financial advice.\n" + src)
                blk = copy.deepcopy(bp["block"])
                for k in WB.DROP_KEYS:
                    blk.pop(k, None)
                blk["module"] = str(mp.relative_to(wt))
                blk["enabled"] = False
                blk["tags"] = ["workbench", f"parent:{p}"]
                yp.write_text(f"# Workbench variant stub (research only). NOT an account config: no account loads this file.\n"
                              f"# Parent {p}; {ROUND} copy: {txt}. Educational only - not financial advice.\n"
                              + yaml.safe_dump({"strategies": {rid: blk}}, sort_keys=False))
                with open(pdir / "variants.jsonl", "a") as f:
                    f.write(json.dumps(rec) + "\n")
                rd = pdir / "README.md"
                if not rd.exists():
                    rd.write_text(f"# Workbench: {bp['name']} (`{p}`)\n\nTeardown variants of `{p}`.\n\n## Log\n\n")
                with open(rd, "a") as f:
                    f.write(f"- {TODAY} `{rid}`: {txt}. Status: research only; scored in {ROUND}.\n")
            y = yaml.safe_load(yp.read_text())
            blk = y["strategies"][rid]
            src = mp.read_text()
            # WB-QUEUE-1222: H5V-style modules choose their leg from the setup-name suffix ("-X"); a copy id ends "-WB<n>",
            # so the copy would fall back to leg F live and in research. Pin the parent's leg in the copy's module.
            if "LEG = _leg_from_name(__name__)" in src:
                src = src.replace("LEG = _leg_from_name(__name__)", f"LEG = _leg_from_name({p!r})   # pinned to the parent's leg (copy id ends -WB<n>)", 1)
            clauses, layers = [], []
            for kind, key, old, new, t in rest:
                if kind in ("cfg", "cfgx"):
                    if new is None:
                        blk.pop(key, None)
                    else:
                        blk[key] = new
                    if key == "geom":
                        src = re.sub(r'^GEOM = .*$', f"GEOM = {new!r}", src, count=1, flags=re.M)
                    if key == "window":
                        src = re.sub(r'^WINDOW = .*$', f"WINDOW = {tuple(new)!r}", src, count=1, flags=re.M)
                    if key == "min_adv":
                        src = re.sub(r'^MIN_ADV = .*$', f"MIN_ADV = {float(new)!r}", src, count=1, flags=re.M)
                elif kind == "cond":
                    mp.write_text(src)
                    pm = BP.parse_module(mp)
                    c = next(x for x in pm["conds"] + pm["time"] if x["key"] == key)
                    src = WB._splice(src, c["span"], WB._lit(new, old))
                else:
                    clauses.append(clause_code(key, old, new)); layers.append(t)
                    if key in ("spy_fo", "qqq_fo", "breadth", "breadth_open"):
                        ctx = list(blk.get("context") or [])
                        if key not in ctx:
                            blk["context"] = ctx + [key]
            if clauses:
                src += HELPERS.format(rid=rid, round=ROUND, clauses="\n".join(f"        m &= {c}" for c in clauses), layers=layers)
            mp.write_text(src)
            blk["module"] = str(mp.relative_to(wt))
            disp = f"{bp['name']} — {rid.rsplit('-', 1)[1]}: {txt}"
            blk["workbench"] = {"parent": p, "round": ROUND, "parts": [x[4] for x in pts], "date": TODAY, "display_name": disp}
            yp.write_text("\n".join(yp.read_text().splitlines()[:2]) + "\n" + yaml.safe_dump({"strategies": {rid: blk}}, sort_keys=False))
            # rewrite this copy's lineage record with both parts
            vf = pdir / "variants.jsonl"
            lines = vf.read_text().splitlines()
            for i in range(len(lines) - 1, -1, -1):
                if json.loads(lines[i]).get("id") == rid:
                    rr = json.loads(lines[i])
                    rr.update(display_name=disp, round=ROUND, parts=[dict(kind=k, key=kk, old=o, new=n, text=t) for k, kk, o, n, t in pts],
                              files={"module": str(mp.relative_to(wt)), "config": str(yp.relative_to(wt))},
                              prereg={"chosen_on": "FIT half replay only", "fit": fst}, status="pre-registered; scoring pending")
                    if not first:
                        rr["param"] = "+".join(x[1] for x in pts)
                    lines[i] = json.dumps(rr, default=str)
                    break
            vf.write_text("\n".join(lines) + "\n")
            mech = [MX.mechanism(pp, m["txt"]) for pp in pid.split("+") for m in r["menu"] if m["pid"] == pp]
            assert all(mech), f"no mechanism for {pid}"
            out.append(dict(id=rid, pid=pid, text=txt, mechanism=mech, display_name=disp, spec={k: (list(v) if isinstance(v, tuple) else v) for k, v in spec.items()},
                            parts=[x[4] for x in pts], module=str(mp.relative_to(wt)), config=str(yp.relative_to(wt)), fit=fst))
        PR[p] = dict(fit_last=r["fit_last"], proven=r["proven"], parent_fit=r["parent_fit"], n_configs=r["n_configs"], copies=out)
        print(p[:44], [(c["id"].rsplit("-", 1)[1], c["parts"]) for c in out], flush=True)
    json.dump(PR, open(prereg, "w"), indent=1, default=str)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], Path(sys.argv[3]).resolve())
