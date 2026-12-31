import json
import subprocess
import sys
import unittest
from pathlib import Path

from zurness_core import decide

DEMO = Path(__file__).resolve().parents[1] / "demo.jsonl"
BASE = json.loads(DEMO.read_text().splitlines()[2])
CASES = [
    ("DONE", {}),
    ("CONTINUE", dict(complete=False)),
    ("WAIT", dict(verified=False, running=True)),
    ("REPLAN", dict(effect=False, failures=2)),
    ("REPLAN", dict(effect=False, invalid_method=True)),
    ("PROTECT", dict(safe=False)),
    ("PROTECT", dict(events=["UNDER_ATTACK"])),
    ("RECOVER", dict(events=["DEAD"])),
    ("DONE", dict(events=["DEAD", "RECOVERED"])),
    ("HOLD", dict(events=["STOP"], invalid_method=None)),
    ("HOLD", dict(events=["STOP", None])),
    ("HOLD", dict(paused=True, conflict="false")),
    ("HOLD", dict(forbidden=True)),
    ("HOLD", dict(conflict=True)),
    ("RECONCILE", dict(events=["FAILURE"])),
    ("RECONCILE", dict(events=["TIMEOUT"])),
    ("RECONCILE", dict(verified=False)),
    ("RECONCILE", dict(fresh=False)),
    ("RECONCILE", dict(running=True, expired=True)),
    ("RECONCILE", dict(observed_request="other")),
    ("RECONCILE", dict(observed_target="other")),
    ("RECONCILE", dict(owner=" ")),
    ("RECONCILE", dict(failures=True)),
    ("RECONCILE", dict(effect=1)),
    ("RECONCILE", dict(invalid_method=True)),
    ("RECONCILE", dict(uncertain=True)),
]


class Decisions(unittest.TestCase):
    def test_stream(self):
        raw = b'null\n{\n{"x":1,"x":2}\n' + DEMO.read_bytes()
        out = subprocess.check_output([sys.executable, "-B", "-m", "zurness_core"], input=raw)
        self.assertEqual([json.loads(line)["action"] for line in out.splitlines()],
                         ["RECONCILE"] * 3 + ["WAIT", "REPLAN", "DONE", "HOLD"])


def make_case(expected, changes):
    def test(self):
        record = BASE | changes
        original = json.dumps(record)
        result = decide(record)
        self.assertEqual(result["action"], expected)
        self.assertEqual(result["goal_verified"], expected == "DONE")
        self.assertIs(result["retry"], False)
        self.assertEqual(result, decide(record))
        self.assertEqual(json.dumps(record), original)
    return test


for i, (action, patch) in enumerate(CASES):
    setattr(Decisions, f"test_{i:02}_{action}", make_case(action, patch))
