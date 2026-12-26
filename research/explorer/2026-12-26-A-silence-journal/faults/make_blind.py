"""14 output files under random names for the blind checker; the key is kept outside this folder."""
import json, os, random, secrets, shutil
from pathlib import Path
W = Path("/tmp/claude-0/-home-user-MCF/c478fa22-61fc-5bfc-9ed0-90fb08d322a1/scratchpad/faults")
B = Path(__file__).resolve().parent / "blind"
shutil.rmtree(B, ignore_errors=True); B.mkdir()
runs = [*map(str, range(1, 12)), "12b", "13", "14a"]
random.SystemRandom().shuffle(runs)
key = {}
for k in runs:
    n = secrets.token_hex(4)
    p = B / f"{n}.json.gz"
    p.write_bytes((W / "out" / k / "silence/2026-12-07.json.gz").read_bytes()); os.utime(p, (0, 0))
    key[n] = k
shutil.copyfile(W / "out/clean/silence/2026-12-07.json.gz", B / "clean.json.gz"); os.utime(B / "clean.json.gz", (0, 0))
(W / "key.json").write_text(json.dumps(key, indent=1))
print(len(key), sorted(p.name for p in B.iterdir()))
