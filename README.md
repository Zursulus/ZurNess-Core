# ZurNess Core

A small Python decision engine for supervisors of background jobs and AI agents.
When a worker times out, a second submission can duplicate the job. Give the
engine an observation and it returns a next step with a reason. The caller
keeps the evidence, checks permissions and performs any action.

## Try it in a minute

Use Python 3.11 or later from the extracted folder. No runtime dependencies.

    python -m zurness_core < demo.jsonl
    python -m unittest discover -s tests

The four independent examples yield WAIT, REPLAN, DONE and HOLD.
Each UTF-8 line produces one JSON object. Malformed JSON or duplicate keys
produce RECONCILE. Bound input sizes in the calling application.

## Python API

```python
from zurness_core import decide

job = dict(target="report", observed_target="report", owner="worker",
           request="attempt-1", observed_request="attempt-1", fresh=True,
           failures=0, events=[], verified=False, effect=None,
           complete=False, running=True)
assert decide(job)["action"] == "WAIT"
job.update(verified=True, effect=True, complete=True, running=False)
assert decide(job)["goal_verified"]
```

## Contract

Supply the fields above. The optional running flag defaults to false.
Use nonblank string identifiers and a nonnegative integer failure count.
The observer sets fresh and verified using independently obtained evidence.
Effect means the expected change was observed. Use null while unknown.
Complete means all requirements for this goal have been met.
Boolean flags must be real booleans. Additional fields are ignored.

* HOLD respects paused, forbidden, conflict or a stop event.
* RECONCILE asks for the status of the same attempt if the evidence is
  stale, uncertain, contradictory or missing. An expired running job also needs reconciliation.
* RECOVER requests a recovery check for a confirmed dead worker.
* PROTECT flags unresolved risk, unsafe or safe=false.
* WAIT watches an attempt in progress.
* REPLAN suggests another approach after two failures with no effect
  or an invalid method. A running changed method may still need time.
* CONTINUE records a verified intermediate effect.
* DONE marks a verified complete effect for this goal only.

Events are ordered and case-sensitive. Stop events are STOP_REQUESTED, PAUSED,
STOP, OWNER_HOLD, WRONG_SOURCE_SCOPE and SHA_MISMATCH. ID_CHANGED forces
reconciliation. UNDER_ATTACK raises a risk, DEFENSE_RESUME clears it only
with fresh verified evidence and safe=true. DEAD and DEATH flag a lost
worker, RECOVERED clears that event with fresh verified evidence.
The dead flag can also report loss, with fresh death_verified evidence.
Error events FAIL, TIMEOUT, ABORT, NO_PROGRESS, PASS_0, LINK_MISSING,
LOAD_XML_FAIL, WALK_FAIL, NPC_MISSING, BUY_FAIL and SELL_FAIL conflict with
success. Unknown events require reconciliation. Use [] for ordinary success.

Every result includes version, action, reason, next, retry, goal_verified
and await_release. Retry is always false. Respect await_release before
reassigning even a completed goal. Never treat the decision as authorization.
The function trusts caller-supplied facts and has no clock, storage,
network access or identity verification. Do not pass untrusted worker
claims directly as verified observations.

## Contributing

Include a synthetic reproducer, expected action and a regression test.
Avoid real task payloads. This project uses the [MIT License](LICENSE).
