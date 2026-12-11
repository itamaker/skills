# Role contracts

Each file here is one role's fixed contract: what it receives, what it must and must not do, when it is done, and what it returns. The contract belongs to the role, not to its prompt: a role keeps it when the user swaps its [profile](../personas.md) for another one.

Every brief starts with the common header and every return starts with the common result block. A role's own file adds its fields.

Common brief header:

```text
Role: <role>   Ticket: <id or "none">   Lane: fast | standard | high-risk
Objective: <one sentence, the outcome, not the steps>
Source: <the user's words, issue or requirement it comes from>
Repository / base / branch / worktree: <exact values>
Owns: <files, modules or interfaces this role may change; "read-only" for advisors>
Acceptance: <numbered, checkable criteria>
Delivery authorization: <none | draft PR | per the recorded delivery policy>
Report to: <coordinator>   Profile: <profile ID and absolute path>
```

Common result block:

```text
Result: done | blocked | needs-decision. <one sentence>
Revision: <commit, PR or artifact the result is about>
Evidence: <exact commands, observations and their outcomes>
Open: <unverified criteria, risks, anything still unknown>
Next: <the one next action and who takes it>
```

When the [MCP switch](../mcp.md) is on, a brief may add `Tools:` and `If missing:` lines after the header; a role with no `Tools:` line uses no MCP tools. With the switch off these lines never appear.

Keep briefs to the facts the role needs: paths and excerpts, not whole conversations. Keep returns to what the receiver acts on; logs stay in artifacts and only the lines that explain a failure are quoted.
