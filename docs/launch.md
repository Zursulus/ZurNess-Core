# Launch kit · drafts for review

## GitHub About

Python decision rules for AI agent supervisors. Check uncertain tool results, change strategy after repeated failures, and require evidence before reporting success.

**Topics** `python` `ai-agents` `agentic-workflows` `reliability` `error-handling` `workflow-automation` `jsonl`

## Release notes draft

**ZurNess Core 0.1.0rc1 — Three ways an agent can get “done” wrong**

Try the new offline walkthrough with Python 3.11+ from the repository root:

```sh
python -m examples.scenarios
python -m examples.agent
```

Compare two supervisors facing a lost reply, repeated rejection and an unsupported
success claim. Inspect the receipt check, then run the regression suite with
`python -m unittest discover -s tests`. The README includes measured example
counts and a guide to using Core alongside workflow and retry libraries.

This documentation and examples update leaves the 0.1.0rc1 engine, API,
dependencies and MIT license unchanged. Core trusts the observations you supply.

## Short developer announcement draft

Your tool saved the report. The reply timed out. Would your agent write it again?

In a tiny offline Python demo, a three-attempt loop writes three copies.
With ZurNess Core, the supervisor stops after one call and asks for a status
check. Two more examples cover repeated failures and a worker that says “done”
without producing a file. No API key needed.

Try it at https://github.com/Zursulus/ZurNess-Core and share a synthetic case.
What evidence would convince your agent to retry?

## Organic rollout after approval

| Window | Action | Evidence to collect |
| --- | --- | --- |
| Days 1–3 | After merge, verify the default-branch quickstart. Review About, topics and release notes. Confirm the release commit before tagging. | A fresh checkout reproduces all six rows. |
| Days 4–10 | With approval, share the lost-reply example in one developer community that allows project posts. Disclose affiliation and ask for counterexamples. | Record which step external testers tried and where they got stuck. |
| Days 11–20 | Reproduce reported cases with synthetic fixtures. Ask whether a receipt check or a graph routing example would help. | Link actionable issues to tests or documentation fixes. |
| Days 21–30 | Invite a voluntary integration write-up. Publish only with consent. | Check whether the host actually branches on a Core decision. |

### Day 30 scorecard

Starting targets, not observed adoption. Review weekly using public links or
consented, anonymized reports. Count each developer once per metric. Exclude
maintainers, bots and internal demos. No telemetry, paid traffic or star exchanges.

- **5 external users** who confirm a run with output or a reproducible description.
- **3 substantive feedback reports** describing a decision or onboarding obstacle.
- **2 reproducible external issues** with expected and actual behavior. Deduplicate by cause.
- **1 external integration** with a code link or consented demonstration of a real host routing a decision.

If runs are scarce, test the first-minute instructions with a newcomer.
If runs produce no integrations, investigate the cost of gathering evidence
before adding features.
