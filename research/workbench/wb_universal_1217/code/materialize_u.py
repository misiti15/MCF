"""WB-U-1217: turn the FIT-screen picks (screen.json) into pre-registered copies <parent>-WB-U<n> (module + config stub +
variants.jsonl lineage) under research/workbench/wb_universal_1217/copies/<parent>/. The parents' modules, config and
live blocks are NOT touched (owner 2026-12-17): each copy's module is a new file written from the parent's source with
(1) the market-gate condition widened / removed and (2) the one compensating part. Research only: no account loads them.
Writes prereg.json (id, parent, parts, spec for score.py, FIT stats). Usage: python materialize_u.py screen.json prereg.json WT
Educational only - not financial advice."""
import copy, json, re, sys
from pathlib import Path
import yaml
sys.path.insert(0, str(Path(__file__).parent))
import evalx as E
import parts as PM
import screen_u as SU
from screen import conds_of, merge
from materialize import parts_of, clause_code, HELPERS

ROUND = "WB-U-1217"
TODAY = "2026-12-17"
OUT = "research/workbench/wb_universal_1217/copies"
NAME = {SU.P07: "Generated: Lunch Choppy RSI Turn Buy", SU.P09: "Generated: Midday Stretched Dip Buy"}


def main(screen, prereg, wt):
    S = json.load(open(screen))
    PR = {}
    for p, r in S.items():
        st = E.INV[p]; g = SU.GATE[p]
        conds = [c for c in conds_of(st) if c[0] != g["cond"]]
        menu = {m[0]: m for m in PM.menu(st, conds, r["proven"], json.load(open(E.SP / "split.json"))[p]["live_all"]["avg"])}
        out = []
        for i, pk in enumerate(r["picks"], 1):
            rid = f"{p}-WB-U{i}"
            spec = SU.gate_spec(p, pk["gate"])
            comp = None
            if pk["part"]:
                comp = menu[pk["part"]]
                spec = merge(spec, comp[3])
            # ---- module: parent source, gate condition widened / removed, compensating part
            src = (E.W.ROOT / st["module"]).read_text()
            pat = re.compile(r"\n    \('%s', '%s', (-?[\d.]+)\)," % (g["cond"], re.escape(g["op"])))
            assert len(pat.findall(src)) == 1
            if pk["gate"] is None:
                src = pat.sub("", src, count=1)
                src = src.replace(f"CONTEXT = ['{g['cond']}']", "CONTEXT = []")
            else:
                src = pat.sub(f"\n    ('{g['cond']}', '{g['op']}', {pk['gate']!r}),", src, count=1)
            src = re.sub(r"^LAYERS = .*$", lambda m_: "LAYERS = " + repr(
                [x for x in eval(m_.group(0).split("=", 1)[1]) if not x.startswith(g["cond"])]
                + ([] if pk["gate"] is None else [f"{g['cond']} {g['op']} {pk['gate']:g}"])), src, count=1, flags=re.M)
            blk = {"enabled": False, "type": "lab", "module": None, "context": ([g["cond"]] if pk["gate"] is not None else []),
                   "min_adv": int(st["min_adv"]), "window": [st["w_lo"], st["w_hi"]], "refire": False, "scale_out_r": None}
            pts = [("gate", g["cond"], g["parent"], pk["gate"], SU.gate_text(p, pk["gate"]))]
            clauses, layers = [], []
            if comp:
                for kind, key, old, new, t in parts_of({k: v for k, v in comp[3].items()}, st, conds):
                    pts.append((kind, key, old, new, t))
                    if kind == "cond":
                        nm = key.split(".", 1)[1]
                        cp = re.compile(r"\('%s', '([<>=]+)', (-?[\d.]+)\)" % nm)
                        assert len(cp.findall(src)) == 1
                        src = cp.sub(lambda m_: f"('{nm}', '{m_.group(1)}', {round(float(new), 6)!r})", src, count=1)
                    elif kind == "clause":
                        clauses.append(clause_code(key, old, new)); layers.append(t)
                    elif kind in ("cfg", "cfgx"):
                        blk[key] = new
                        if key == "geom":
                            src = re.sub(r'^GEOM = .*$', f"GEOM = {new!r}", src, count=1, flags=re.M)
                    else:
                        raise KeyError(kind)
            if clauses:
                src += HELPERS.format(rid=rid, round=ROUND, clauses="\n".join(f"        m &= {c}" for c in clauses), layers=layers)
            txt = " + ".join(x[4] for x in pts)
            pdir = Path(wt) / OUT / p
            mp = pdir / "modules" / f"{rid}.py"; yp = pdir / f"{rid}.yaml"
            mp.parent.mkdir(parents=True, exist_ok=True)
            mp.write_text(f"# WORKBENCH COPY {rid} (research only, not enabled in any account; the parent is unchanged)\n"
                          f"# parent: {p} ({st['module']}); {ROUND} copy, parts: {txt}; {TODAY}\n"
                          f"# Educational only - not financial advice.\n" + src)
            blk["module"] = str(mp.relative_to(wt))
            disp = f"{NAME[p]} — WB-U{i}: {txt}"
            blk["tags"] = ["workbench", f"parent:{p}"]
            blk["workbench"] = {"parent": p, "round": ROUND, "parts": [x[4] for x in pts], "date": TODAY, "display_name": disp,
                                "owner_override": ("C3-WB rule 1 one-time override (owner 2026-12-17 'Yes, override once'): "
                                                   "this copy of a proven parent may change its market gate") if r["proven"] else None}
            yp.write_text(f"# Workbench copy stub (research only). NOT an account config: no account loads this file.\n"
                          f"# Parent {p} (unchanged); {ROUND}: {txt}. Educational only - not financial advice.\n"
                          + yaml.safe_dump({"strategies": {rid: blk}}, sort_keys=False))
            rec = dict(id=rid, parent=p, date=TODAY, round=ROUND, display_name=disp, parent_account=json.load(open(E.SP / "blocks_live.json"))[p]["account"],
                       parts=[dict(kind=k, key=kk, old=o, new=n, text=t) for k, kk, o, n, t in pts],
                       files={"module": str(mp.relative_to(wt)), "config": str(yp.relative_to(wt))},
                       prereg={"chosen_on": "FIT half replay only", "tier": pk["tier"], "fit": pk["stats"]},
                       owner_override=blk["workbench"]["owner_override"], status="pre-registered; scoring pending")
            with open(pdir / "variants.jsonl", "a") as f:
                f.write(json.dumps(rec, default=str) + "\n")
            out.append(dict(id=rid, key=pk["key"], tier=pk["tier"], text=txt, display_name=disp,
                            spec={k: ([list(x) for x in v] if k == "gates" else (list(v) if isinstance(v, tuple) else v)) for k, v in spec.items()},
                            parts=[x[4] for x in pts], module=str(mp.relative_to(wt)), config=str(yp.relative_to(wt)), fit=pk["stats"]))
        PR[p] = dict(fit_last=r["fit_last"], proven=r["proven"], parent_fit=r["parent_fit"], n_configs=r["n_configs"], copies=out)
        print(p[:14], [(c["id"][-6:], c["parts"]) for c in out], flush=True)
    json.dump(PR, open(prereg, "w"), indent=1, default=str)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], Path(sys.argv[3]).resolve())
