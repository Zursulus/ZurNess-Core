"""Run paired, deterministic simulations. No model or external services."""
from collections import Counter
from dataclasses import dataclass

from zurness_core import decide

CASES = ("timeout", "failure", "claim")


@dataclass
class Tool:
    calls: int = 0
    writes: int = 0

    def submit(self, case):
        self.calls += 1
        if case == "timeout":
            self.writes += 1  # The write commits before the reply is lost.
            raise TimeoutError
        if case == "failure":
            return "invalid format"
        if case == "claim":
            return "done"  # No report actually exists.
        raise ValueError(case)


def simulate(case, guarded):
    tool = Tool()
    failures = Counter()
    reported = False
    action = "LIMIT"
    for attempt in range(1, 4):
        request = f"r{attempt}"
        try:
            reply = tool.submit(case)
        except TimeoutError:
            reply = "timeout"
        if not guarded:
            if reply == "done":
                reported = True
                action = "DONE"
                break
            continue

        # The timeout hides the outcome from the observer, even though the
        # evaluator can count committed writes after the simulation.
        unknown = reply == "timeout"
        effect = None if unknown else tool.writes > 0
        if reply == "invalid format":
            failures[reply] += 1
        decision = decide(dict(
            target="report", observed_target="report", owner="writer",
            request=request, observed_request=request, fresh=True,
            verified=not unknown, effect=effect, complete=effect is True,
            failures=failures[reply], events=["TIMEOUT"] if unknown else [],
        ))
        action = decision["action"]
        reported = decision["goal_verified"]
        # A separate local policy allows one more attempt ONLY after a
        # confirmed rejection with no write. Core never schedules retries.
        if not (reply == "invalid format" and failures[reply] == 1
                and action == "RECONCILE" and decision["reason"] == "effect_absent"
                and tool.writes == 0):
            break
    return action, tool.calls, max(0, tool.writes - 1), int(reported and not tool.writes)


def main():
    print("case policy action calls duplicate_writes false_done")
    for case in CASES:
        for guarded in (False, True):
            print(case, "core" if guarded else "baseline", *simulate(case, guarded))


if __name__ == "__main__":
    main()
