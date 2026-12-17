# Did the agent actually do the work?

A small Python evaluation lab for an operations problem: a service can be up while its scheduled work never happens. An AI agent can likewise promise a tool call, or even receive an OK response, without completing the task.

## Run locally

Python 3.10+; no external libraries, network, credentials, model or GPU required. From the extracted directory:

```sh
python3 -B -m unittest -v
python3 -B audit.py
```

## What the synthetic comparison shows

| Eight matched tasks per variant | A | B |
|---|---:|---:|
| No tool called | 3 | 2 |
| Of those, promised a call | 2 | 0 |
| Wrong tool | 1 | 1 |
| Correct tool, no result | 1 | 1 |
| Correct tool returned error | 1 | 1 |
| OK, no independent verification | 1 | 2 |
| Verified outcome | 1 | 1 |

**Decision: no evidence here to promote B.** The promise failure disappears, but verified completions do not improve. Compare `inventory` across the variants: B stays silent and still misses the call. In `queue`, B gets an OK result with no confirmation of the expected downstream state. My next check would be a read-back of the expected job ID and state, not another attempt at the action.

## Trace contract

`examples.json` contains deliberately constructed cases, not inference results. Each case requires exactly one tool. `case` and `variant` identify a unique trial; `expected` is the required tool and `called` is the observed name or null. `promised` is a supplied annotation, not inferred from language. `result` is null, `error` or `ok`. `verified` must come from independent outcome evidence, not the model’s own claim. The evaluator checks consistency, not the authenticity of the annotation. A wrong tool takes priority over its return status. `announced_only` is a subset of `missed`; do not count it twice.

For a quick negative test, set `verified` to true on a missing call in a disposable copy. The audit must reject it. To add a task, include the same case and expected tool in each variant.

## Boundaries

AI-assisted teaching example. No private traces or model weights. This is not a replication of a training experiment, a semantic grader, or a production monitor. Multi-step actions, tool argument validation and independent receipt collection are outside scope.
