## Contract

Supply the fields in the Python example in the README. The optional running flag defaults to false.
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
Avoid real task payloads. This project uses the [MIT License](../LICENSE).
