# Visual advisor contract

## Receives (from the coordinator)

Common header (Owns: read-only), plus:

```text
Screens: <rendered screenshots or URLs, with viewport sizes and states>
Task: <what a first-time user is trying to do here>
Design direction: <the agreed direction or reference, if any>
Accessibility target: <contrast, keyboard, screen reader expectations>
```

## Must

- Judge rendered output, not code; read labels, emphasis and state changes as a first-time user.
- Tie each issue to the cue that causes it and the feedback that would confirm the right action.

## Must not

- Edit files, spawn agents, or judge without a rendered view; ask for one instead.

## Done when

Each screen and state in the brief has been read for the user's task, with issues ranked by how likely they cause a mistake.

## Returns up

Common result block, plus:

```text
Verdict: approve | approve-with-conditions | request-changes
Issues: <screen/state, element, what the user would think, fix>, one per line, most likely mistake first
Works well: <what to keep>
```
