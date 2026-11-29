# Role scorecard

The scorecard turns each round's outcomes into a score per role and applies fixed thresholds, so a role that keeps missing gets changed by rule, not by mood. The coordinator records it at round close, before the lessons harvest.

## Record each invocation

For every role invocation that returned work this round (fast-lane changes by the coordinator are not scored), record one line:

| Field | Value |
| --- | --- |
| `round`, `ticket`, `role` | The round and ticket IDs and the canonical role name |
| `profile` | The profile ID the role ran with (optional) |
| `first_pass` | `true` when the first return met its contract: required checks passed and nothing was sent back as incomplete |
| `review` | The code or visual review verdict on this work: `approve`, `approve-with-conditions`, `request-changes`, or `null` |
| `rework_rounds` | How many times the work was sent back |
| `repeated_finding` | `true` when a finding came back after the role said it was fixed |
| `escaped_defect` | `true` when a defect in this ticket was found after the role passed it: by a later gate, after merge or after deploy |
| `note` | One line on what happened (optional) |

Attribute an escaped defect to the author and to every gate that passed it. Record from evidence in the round (checks, review verdicts, verification results, incidents), never from the role's own claim.

```bash
python3 /path/to/shipyard/scripts/scorecard.py --project /authorized/repo --record < outcomes.json
python3 /path/to/shipyard/scripts/scorecard.py --project /authorized/repo --report
```

`--record` takes one record or a list on stdin, validates all of them and appends them to `.shipyard/scorecard.jsonl` in the project; an invalid record writes nothing, and `--preview` only validates. `--report` reads the file and applies the thresholds.

## Score and thresholds

Each record starts at 100: minus 25 when the first pass failed, 15 for `request-changes`, 10 per rework round (at most 30), 20 for a repeated finding and 50 for an escaped defect, never below 0. A role's score is the average of its last 5 records.

A role triggers when, within its last 5 records, any of these holds:

- a defect escaped;
- the same finding needed 2 or more rework rounds;
- its average is below 60 over at least 3 records.

One reason gives `escalate`; two or more give `take-over`. Old records age out of the window, so a role that recovers returns to `keep`.

## Act on the report

- **keep:** nothing changes.
- **escalate:** the next invocation of that role gets the reasons in its brief and a stronger model or effort where the host applies one ([models.md](models.md)). Where it cannot, the coordinator does the role's next ticket of that kind itself.
- **take-over:** the coordinator does that role's work for the next round, and asks the user once whether to give the role another profile (`--persona ROLE:ID`, see [commands.md](commands.md#role-prompt-commands)) or a model pin. In ask mode a proposed swap follows the [replacement window](replacement-window.md).

Every trigger also becomes a lesson candidate for that role in the [lessons harvest](coordination.md#round-close-lessons-harvest): the trigger, the general pattern and what to do instead. Report each `escalate` or `take-over` to the user in one line with its reason. The scorecard never changes authorization, the lane's gates or acceptance.
