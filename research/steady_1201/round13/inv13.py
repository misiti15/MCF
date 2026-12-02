"""Round 13 inventory: round-5 bench.inventory() on today's assignments (docs/live/assignments.json), written to
round13/out/inventory.csv. Educational only - not financial advice."""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "round5"))
import bench  # noqa: E402
inv = bench.inventory()
inv.to_csv(HERE / "out" / "inventory.csv", index=False)
print(inv.groupby(["active", "covered"]).size())
print(inv[~inv.covered].groupby(["active", "why"]).size())
