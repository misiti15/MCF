"""GW19 R201AUDIT re-score: re-executes GW7's earngo2.py with ONE switch - the entry price of a restricted (SSR) short.
    python rescore.py OUTDIR {high|open|low} build|score
high = GW7 as written (reproduction check), open = minute open (pre-registered), low = minute low (adverse bound).
ENG1-A: no new simulator; engine = GW7 earngo2.py walk + ULT-28 round-4 cost_R (LR8 basis). Locked block never read
(GW7's no_locked asserts kept). Educational only - not financial advice."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "earngo" / "earngo2.py"
OLD = "e = H[j] if ssr else O[j]"
NEW = {"high": OLD, "open": "e = O[j]", "low": "e = L[j] if ssr else O[j]"}


def load(mode):
    code = SRC.read_text()
    assert code.count(OLD) == 2, "GW7 fill line not found twice"
    code = code.replace(OLD, NEW[mode])
    code = code.replace('.to_csv(HERE / "signal_trades.csv.gz", index=False)', '.to_csv(W / "signal_trades.csv.gz", index=False)')
    g = {"__name__": "earngo2_r201", "__file__": str(SRC)}
    exec(compile(code, str(SRC), "exec"), g)
    return g


if __name__ == "__main__":
    W = Path(sys.argv[1]) / sys.argv[2]; W.mkdir(parents=True, exist_ok=True)
    g = load(sys.argv[2])
    sys.modules["earngo2_r201"] = type(sys)("earngo2_r201"); sys.modules["earngo2_r201"].__dict__.update(g)
    g[sys.argv[3]](W)
