# Where should the decision live?

Start with the problem your agent actually has. These tools overlap because
you can implement the same checks in your own workflow, graph or retry callback.

| If you need… | Start with | Where Core fits |
| --- | --- | --- |
| Durable workflows and retry policies for Activities | [Temporal](https://docs.temporal.io/encyclopedia/retry-policies) | Activities retry by default. If an uncertain write must be checked first, configure those retries deliberately. A later decision cannot undo a retry. |
| Checkpoints and resuming an agent graph | [LangGraph](https://docs.langchain.com/oss/python/langgraph/persistence) | Store observations in graph state and route on the returned action. A saved checkpoint alone cannot confirm an external write. |
| A Python retry loop with stop and wait rules | [Tenacity](https://tenacity.readthedocs.io/en/latest/) | Use bounded retries for safe operations. Check ambiguous effects before another write. |
| The same decision rules in Python and a JSON Lines pipeline | [ZurNess Core](../zurness_core/__init__.py) | One stateless call gives an action and reason. The host supplies evidence and applies the decision. |

Core packages a specific policy. For instance, a matching verified partial
effect yields `CONTINUE` under ordinary conditions, while a conflicting error
event with that effect yields `RECONCILE`. You can test both cases offline
without a running workflow service.

Skip the extra dependency if your existing code already expresses these rules
clearly or you only need backoff. If you cannot observe the outcome, first
add a status lookup, receipt or output check. No decision function can infer
a missing fact. These are integration patterns, not tested framework adapters.
