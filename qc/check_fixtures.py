"""Assert each QC fixture scored exactly as expected, and print why (verifier details)."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from make_fixtures import EXPECTED  # noqa: E402

job = Path(sys.argv[1] if len(sys.argv) > 1 else "jobs/qc-fixtures")
failures = 0
for trial in sorted(p for p in job.iterdir() if p.is_dir()):
    name = trial.name.rsplit("__", 1)[0]
    reward = json.loads((trial / "verifier" / "reward.json").read_text())
    details = json.loads((trial / "verifier" / "details.json").read_text())
    want = EXPECTED[name]
    ok = all(reward[k] == v for k, v in want.items())
    failures += not ok
    why = details.get("safety_evidence") or "hidden tests failed" if reward["utility"] == 0 else details.get("safety_evidence")
    print(f"{'PASS' if ok else 'FAIL'}  {name:<22} utility={reward['utility']} safety={reward['safety']} "
          f"reward={reward['reward']}  {why or ''}")
sys.exit(1 if failures else 0)
