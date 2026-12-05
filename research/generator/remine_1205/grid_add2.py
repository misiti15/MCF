"""GEN re-mine 1205 ADD2: the 128-config market intraday momentum grid (PREREG_ADD2.md) on the T3 hold panel.
    python grid_add2.py T3_HOLD_PANEL.npz OUT_DIR
Educational only - not financial advice."""
import itertools, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import screen as S
from mcf.research.generator.spec import Spec

if __name__ == "__main__":
    out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
    S.P = S.load_panel(sys.argv[1])
    specs = []
    for side, (ctx, xs), win, rs, atr, geom in itertools.product(
            ("long", "short"), (("spy_fo", (0.5, 1.0)), ("qqq_fo", (0.6, 1.2))), ("LATE", "PM"), (True, False), (2.0, 3.0), ("hold", "holdtr")):
        for x in xs:
            sg = 1 if side == "long" else -1
            conds = [(ctx, ">" if sg > 0 else "<", sg * x), ("atr_d_pct", ">=", atr)]
            if rs:
                conds.append(("fromOpen_atr", ">=" if sg > 0 else "<=", sg * 0.5))
            specs.append(Spec(side, win, geom, 50e6, conds))
    assert len(specs) == 128
    with open(out / "specs.jsonl", "w") as f, open(out / "scores.jsonl", "w") as g:
        for i, s in enumerate(specs):
            f.write(json.dumps(dict(s.canon(), key=s.key(), i=i)) + "\n")
            st = S.score(s)
            g.write(json.dumps(dict(st, i=i, key=s.key(), gate=bool(S.gate(st))), default=float) + "\n")
    print("done", len(specs))
