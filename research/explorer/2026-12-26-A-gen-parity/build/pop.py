"""Seated non-Graveyard setup-days 12-02..12-24 with their frozen blocks (A11's POP). Educational only — not financial advice.
d columns: date, account, setup, seated, trades, r, family, arena, signals, active, nosig (no journal row of any status and no trade), type, module, b (frozen block dict), gen, wb."""
import json, os; from pathlib import Path; import pandas as pd
_S = Path(os.environ.get("A11_S", str(Path(__file__).resolve().parent))); _T = "/home/user/mcf-research/research/explorer/2026-12-24-A-seat-use/data/setup_sessions.csv.gz"
d = pd.read_csv(_T); d = d[(d.date >= "2026-12-02") & (d.date <= "2026-12-24") & (d.account != "graveyard") & (d.seated == 1) & (d.seat_inferred == 0)].reset_index(drop=True)
_c = {}
def _b(r):
    k = (r.account, r.date)
    if k not in _c: _c[k] = json.load(open(_S / f"live/{r.account}/setups/{r.date}.json"))["strategies"]
    return _c[k].get(r.setup)
d["b"] = [_b(r) for r in d.itertuples()]; d["in_frozen"] = [b is not None for b in d.b]; d["enabled"] = [bool(b and b.get("enabled")) for b in d.b]; d["b"] = [b or {} for b in d.b]
d["type"] = [b.get("type") or "coded" for b in d.b]; d["module"] = [b.get("module") or "" for b in d.b]
d["nosig"] = (d.signals == 0) & (d.trades == 0); d["gen"] = d.setup.str.startswith("GEN-"); d["wb"] = d.setup.str.contains(r"-WB\d", regex=True)
if __name__ == "__main__":
    print(len(d), d.groupby("type").nosig.agg(["size", "sum"]), "not in frozen", (~d.in_frozen).sum(), "not enabled", (~d.enabled).sum(), "nosig by signals only", (d.signals == 0).sum())
    g = d[d.gen & (d.date <= "2026-12-22")].assign(home=lambda x: x.account.eq("gen")); print(g.groupby("home").nosig.agg(["size", "sum"]), 1 - g.groupby("home").nosig.mean())
