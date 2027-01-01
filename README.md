# ZurNess Core

**Stop spending tokens on the same mistake.**

ZurNess Core helps Python agents decide when to check a result, change
strategy or report success. Pass evidence from one tool call to `decide()`.
It returns an action and a reason. Your agent controls what happens next.

**A tool saved your report. The reply timed out. Would your agent write it again?**

![In the timeout demo, blind retries produce three copies. With ZurNess Core the supervisor stops after one write and checks the original request.](docs/images/timeout.gif)

In this simulation, the supervisor can't see the write. `RECONCILE` tells it
to check the original request before sending another. The [demo](examples/scenarios.py)
counts writes and calls. It doesn't measure token savings.

Python 3.11+ · MIT · no runtime dependencies, model keys or service required.

## Try it in a minute

From a shell with Git and Python 3.11+ (use `python3` if needed):

```sh
git clone https://github.com/Zursulus/ZurNess-Core.git
cd ZurNess-Core
python -m examples.scenarios
```

Already in this checkout? Run just the last line.

### What changes in three local simulations?

| Same tool, different supervisor | Baseline | With Core | Measured result |
| --- | --- | --- | --- |
| Write commits but reply times out | 3 calls | 1 call → `RECONCILE` | Duplicate writes 2 → 0 |
| Same format rejected twice | 3 calls | 2 calls → `REPLAN` | Redundant third call avoided |
| Worker claims success without writing | 1 call → `DONE` | 1 call → `RECONCILE` | False completions 1 → 0 |

The [simulator](examples/scenarios.py) runs each case once per policy with a new
in-memory tool. The baseline trusts “done” and otherwise tries up to three times.
The guarded supervisor allows a second call only after confirming the first
format rejection had no effect. It stops at the decision shown above. A duplicate
is any committed write beyond the first for the same goal. A false completion
is a success report with zero writes.

These are deterministic counts for this fixture. No LLM ran. Token savings,
production reliability and latency are unmeasured. Stopping for a check still
leaves work to do.

## Plug it into a Python agent

```mermaid
flowchart TD
    A[Agent calls tool] --> B[Supervisor reads status and checks output]
    B --> C["decide(observation)"]
    C --> D{Selected outcomes}
    D -->|RECONCILE| E[Look up the original request]
    D -->|REPLAN| F[Choose a different method]
    D -->|DONE| G[Record evidence for this goal]
```

For example, a fresh status lookup identifies the attempt, but its effect is unknown:

```python
from zurness_core import decide

observation = dict(
    target="report", observed_target="report", owner="writer",
    request="r1", observed_request="r1", fresh=True,
    verified=False, effect=None, complete=False, failures=0,
    running=False, events=["TIMEOUT"],
)
result = decide(observation)
assert result["action"] == "RECONCILE"
assert result["retry"] is False
print(result["next"])
```

Keep the request ID. Check a trusted receipt or the actual output before
deciding what to do next. The [agent example](examples/agent.py) runs two
workers that both return “done”. Only the second has a matching, validated
receipt. Run these commands from the repository root in a POSIX shell:

```sh
python -m examples.agent
python -m zurness_core < demo.jsonl
python -m unittest discover -s tests
```

Expect `RECONCILE` then `DONE` from the agent. The JSON Lines CLI separately
returns `WAIT`, `REPLAN`, `DONE` and `HOLD`. Each UTF-8 line is independent.
Malformed JSON or duplicate keys yield `RECONCILE`. Bound input sizes upstream.

**Trust boundary.** Your supervisor must verify evidence, group failures by
method and cause, enforce permissions, and control retries in every layer.
Core has no clock, persistence or network access. It never resubmits work.
Even after `DONE`, respect `await_release` before reassigning the target.
A decision cannot guarantee exactly-once execution.

[All eight actions and input contract](docs/contract.md) ·
[How this fits with Temporal, LangGraph and Tenacity](docs/alternatives.md) ·
[MIT license](LICENSE)

## Why we built it

While coordinating multiple AI workers, we kept running into the same
question during handoffs. If a worker went quiet, could the next worker
safely repeat its last action? A timeout told us when the reply stopped
coming. It told us nothing about what had already changed.

We started checking the original request and its receipt before handing
work over. We also wanted a worker to change course after two identical
failures and to show evidence before claiming success. Core puts those
rules in one small function you can test without calling a model.

## What we want to test next

- **A late receipt.** Walk through a timeout followed by proof of success
  for the original request, with no second write.
- **A real integration.** Work with an external developer to show where
  their agent gathers evidence and how it handles a decision.

These are proposed examples. If your agent already handles either case,
we'd like to hear which part was hardest to get right.

## Share a case

[Open an issue](https://github.com/Zursulus/ZurNess-Core/issues/new) with a
synthetic observation, expected action, actual action and reason. Which check
would you run next? Omit credentials, real payloads and private identifiers.
For a behavior change, include a regression test.
