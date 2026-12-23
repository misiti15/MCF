"""TIMEMACHINE: FASTSIG v1.1 (r2) run on capsule inputs. Patches (scratchpad only, the repo is untouched):
universe + shortable flags from the as-traded universe.csv (capsule), config_at from the capsule for sessions the
shallow local clone lacks, optional ablation switches via env:
  TM_UNI=capsule|pack   TM_QUOTES=1|0   TM_CFG=asof|today
Educational only - not financial advice."""
import gzip, json, os, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import fs_lib as F  # noqa: E402  (sets store env, chdir to wt)
import pandas as pd  # noqa: E402
from mcf.replay import store, livecal, harness as H  # noqa: E402

CAP = F.HERE / "capsule"
UIDX = json.loads((CAP / "universe_index.json").read_text()) if (CAP / "universe_index.json").exists() else {}
CIDX = json.loads((CAP / "config_index.json").read_text())
BR2ACC = {}
for a in ("primary", "testing", "testing2", "gen", "graveyard", "livelab", "explore1", "testingd", "testinge", "testingf"):
    BR2ACC[H.data_branch(a)] = a
_U = {}


def cap_universe(branch, day):
    k = f"{BR2ACC.get(branch)}|{pd.Timestamp(str(day)).date()}"
    if k not in _U:
        v = UIDX.get(k)
        _U[k] = pd.read_csv(CAP / "universe" / v["file"]) if v else None
    return _U[k]


MODE_U = os.environ.get("TM_UNI", "capsule")


def live_universe(d, branch="origin/mcf-data"):
    if MODE_U != "capsule":
        return None
    u = cap_universe(branch, d)
    return None if u is None else set(u.symbol.astype(str))


def shortable_on(branch, day):
    if MODE_U != "capsule":
        return None
    u = cap_universe(branch, day)
    if u is None:
        return None
    return {str(s): (bool(a), bool(b)) for s, a, b in zip(u.symbol, u.shortable, u.easy_to_borrow)}


store.live_universe = live_universe
livecal.shortable_on = shortable_on
if os.environ.get("TM_QUOTES", "1") == "0":
    F.PARAMS["recorded_quotes"] = False

_orig_config_at = H.config_at


def config_at(account, day):
    import yaml
    from mcf.config import _merge
    d = str(pd.Timestamp(str(day)).date())
    if os.environ.get("TM_CFG") == "today":
        d = "2026-12-22"
        return _orig_config_at(account, d)
    if d in CIDX:
        p = CAP / "config" / CIDX[d]["commit"][:10]
        cfg = yaml.safe_load((p / "default.yaml").read_text())
        if account != "primary" and (p / f"account_{account}.yaml").exists():
            cfg = _merge(cfg, yaml.safe_load((p / f"account_{account}.yaml").read_text()) or {})
        cfg["_commit"] = CIDX[d]["commit"][:10]
        return cfg
    return _orig_config_at(account, day)


H.config_at = config_at
run_one = F.run_one
