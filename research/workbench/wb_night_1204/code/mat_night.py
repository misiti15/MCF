"""Write module + config stub + lineage for each WB-NIGHT PASS copy (same file format as wb_top30_1204 materialize.py; the
pre-registered id is kept). cwd = the worktree. Usage: python mat_night.py cards.json [cards...]. Educational only."""
import json, re, sys, copy
from pathlib import Path
import yaml
WT = Path.cwd(); ROUND = "WB-NIGHT-1204"; TODAY = "2026-12-04"
BL = json.load(open("/tmp/claude-0/s/804116598332/scratchpad/n1204/sp/blocks_live.json"))
OLDP = {}
for f in ("prereg.json", "prereg_gy.json"):
    for p, e in json.load(open("/tmp/claude-0/s/804116598332/scratchpad/wbt/" + f)).items():
        for c in e["copies"]:
            if c.get("display_name"): OLDP[p] = c["display_name"].split(" — ")[0]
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


try:
    from mcf.setup_names import _names
    NAMES = _names()
except Exception:
    NAMES = {}
out = []
for cf in sys.argv[1:]:
    C = json.load(open(cf))
    for cid, v in C.items():
        if v["verdict"] != "PASS": continue
        p = v["parent"]; spec = v["spec"]
        blk = copy.deepcopy(BL[p]["block"])
        trunk_mod = blk["module"].replace("-WIDE.py", ".py")
        src = (WT / trunk_mod).read_text()
        pdir = WT / "research/workbench" / p; (pdir / "modules").mkdir(parents=True, exist_ok=True)
        mp = pdir / "modules" / f"{cid}.py"; yp = pdir / f"{cid}.yaml"
        parts, clauses, layers = [], [], []
        for k, val in spec.items():
            if k == "parent": continue
            if k == "window":
                parts.append(f"window {blk.get('window')} -> {val}"); blk["window"] = list(val)
                src = re.sub(r"^WINDOW = \([^)]*\)", f"WINDOW = {tuple(val)!r}", src, count=1, flags=re.M)
            elif k == "geom":
                parts.append(f"geom -> {val}"); blk["geom"] = val
                src = re.sub(r"^GEOM = .*$", f"GEOM = {val!r}", src, count=1, flags=re.M)
            elif k == "r_frac":
                parts.append(f"r_atr_frac 0.25 -> {val}"); blk["r_atr_frac"] = val
            elif k == "gates":
                for f_, op, x in val:
                    if f_ == "dow":
                        clauses.append(clause_code(f_, op, x)); layers.append(f"dow {op} {x}")
                    else:
                        clauses.append(clause_code(f_, op, x)); layers.append(f"{f_} {op} {x}")
                    if f_ in ("spy_fo", "qqq_fo", "breadth", "breadth_open"):
                        ctx = list(blk.get("context") or [])
                        if f_ not in ctx: blk["context"] = ctx + [f_]
                parts += [f"new layer: {l}" for l in layers]
            else:
                raise KeyError(k)
        if clauses:
            src += HELPERS.format(rid=cid, round=ROUND, clauses="\n".join(f"        m &= {c}" for c in clauses), layers=layers)
        mp.write_text(f"# WORKBENCH VARIANT {cid} (research only, not enabled in any account)\n"
                      f"# parent: {p} ({trunk_mod}); {ROUND} copy, parts: {'; '.join(parts)}; {TODAY}\n"
                      f"# Scored under docs/RESEARCH_RULES.md (split check + 2-year backtest, research/workbench/wb_night_1204). Educational only - not financial advice.\n" + src)
        for k in ("benched", "gen", "tags"): blk.pop(k, None)
        blk["module"] = str(mp.relative_to(WT)); blk["enabled"] = False; blk["tags"] = ["workbench", f"parent:{p}"]
        base = OLDP.get(p) or (NAMES.get(p) or {}).get("name") or p
        disp = f"{base} — {cid.rsplit('-', 1)[1]}: {v['change']}"
        blk["workbench"] = {"parent": p, "round": ROUND, "parts": parts, "date": TODAY, "display_name": disp, "tier": v["tier"],
                            "built_on": v.get("built_on")}
        yp.write_text(f"# Workbench variant stub (research only). NOT an account config: no account loads this file.\n"
                      f"# Parent {p}; {ROUND} copy: {v['change']}. Educational only - not financial advice.\n"
                      + yaml.safe_dump({"strategies": {cid: blk}}, sort_keys=False, allow_unicode=True))
        rec = dict(id=cid, parent=p, param="+".join(k for k in spec if k != "parent"), date=TODAY, round=ROUND, display_name=disp,
                   parts=parts, mechanism=v["mechanism"], files={"module": str(mp.relative_to(WT)), "config": str(yp.relative_to(WT))},
                   status=f"PASS Tier {v['tier']} (wb_night_1204); research only (not enabled in any account); final pass = paired shadow A/B",
                   legs={l: {"parent": v["legs"][l]["parent"], "copy": v["legs"][l]["copy"]} for l in v["legs"]})
        with open(pdir / "variants.jsonl", "a") as f: f.write(json.dumps(rec, default=str) + "\n")
        rd = pdir / "README.md"
        if not rd.exists(): rd.write_text(f"# Workbench: {base} (`{p}`)\n\nTeardown variants of `{p}`.\n\n## Log\n\n")
        with open(rd, "a") as f: f.write(f"- {TODAY} `{cid}`: {v['change']}. PASS Tier {v['tier']} in {ROUND} (research only).\n")
        out.append(dict(id=cid, parent=p, spec=spec, config=str(yp.relative_to(WT)), module=str(mp.relative_to(WT))))
        print("wrote", cid)
json.dump({o["parent"]: {"copies": [x for x in out if x["parent"] == o["parent"]]} for o in out},
          open("/tmp/claude-0/s/804116598332/scratchpad/n1204/verify_pre.json", "w"), indent=1)
