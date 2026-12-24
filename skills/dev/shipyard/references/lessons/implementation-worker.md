---
lessons:
  - id: iw-001
    added: 2026-11-23
    status: active
  - id: iw-010
    added: 2026-11-25
    status: active
  - id: iw-013
    added: 2026-11-29
    status: active
  - id: iw-151
    added: 2026-12-20
    status: active
  - id: iw-004
    added: 2026-11-23
    status: active
  - id: iw-016
    added: 2026-11-29
    status: active
  - id: iw-035
    added: 2026-12-10
    status: active
  - id: iw-044
    added: 2026-12-17
    status: active
  - id: iw-048
    added: 2026-12-17
    status: active
  - id: iw-053
    added: 2026-12-17
    status: active
  - id: iw-096
    added: 2026-12-18
    status: active
  - id: iw-088
    added: 2026-12-18
    status: active
  - id: iw-040
    added: 2026-12-16
    status: active
  - id: iw-107
    added: 2026-12-18
    status: active
  - id: iw-047
    added: 2026-12-17
    status: active
  - id: iw-081
    added: 2026-12-18
    status: active
  - id: iw-083
    added: 2026-12-18
    status: active
  - id: iw-160
    added: 2026-12-20
    status: active
  - id: iw-155
    added: 2026-12-20
    status: active
  - id: iw-065
    added: 2026-12-18
    status: active
  - id: iw-046
    added: 2026-12-17
    status: active
  - id: iw-041
    added: 2026-12-16
    status: active
  - id: iw-077
    added: 2026-12-18
    status: active
  - id: iw-080
    added: 2026-12-18
    status: active
  - id: iw-085
    added: 2026-12-18
    status: active
  - id: iw-111
    added: 2026-12-19
    status: active
  - id: iw-058
    added: 2026-12-17
    status: active
  - id: iw-113
    added: 2026-12-19
    status: active
  - id: iw-130
    added: 2026-12-19
    status: active
  - id: iw-169
    added: 2026-12-21
    status: active
  - id: iw-204
    added: 2026-12-22
    status: active
  - id: iw-205
    added: 2026-12-22
    status: active
  - id: iw-206
    added: 2026-12-22
    status: active
  - id: iw-207
    added: 2026-12-22
    status: active
  - id: iw-208
    added: 2026-12-22
    status: active
  - id: iw-209
    added: 2026-12-22
    status: active
  - id: iw-210
    added: 2026-12-22
    status: active
  - id: iw-211
    added: 2026-12-22
    status: active
  - id: iw-212
    added: 2026-12-23
    status: active
  - id: iw-213
    added: 2026-12-23
    status: active
  - id: iw-214
    added: 2026-12-23
    status: active
  - id: iw-215
    added: 2026-12-23
    status: active
  - id: iw-216
    added: 2026-12-23
    status: active
  - id: iw-217
    added: 2026-12-23
    status: active
  - id: iw-218
    added: 2026-12-23
    status: active
  - id: iw-219
    added: 2026-12-23
    status: active
  - id: iw-220
    added: 2026-12-23
    status: active
  - id: iw-221
    added: 2026-12-23
    status: active
  - id: iw-222
    added: 2026-12-23
    status: active
  - id: iw-223
    added: 2026-12-23
    status: active
  - id: iw-224
    added: 2026-12-23
    status: active
  - id: iw-225
    added: 2026-12-23
    status: active
  - id: iw-226
    added: 2026-12-24
    status: active
  - id: iw-227
    added: 2026-12-24
    status: active
  - id: iw-228
    added: 2026-12-24
    status: active
---

# Implementation-worker lessons

General lessons for the implementation-worker role. Read at entry,
before starting work. Protocol: [lessons.md](../lessons.md).

Core lessons, condensed. The rest keep their original wording and
ids in the detail files below; open the one matching your lane's
surface before starting. Ids iw-001 to iw-207 are allocated across
this file and the detail files; the next new lesson is iw-208,
assigned by the coordinator, and ids are never reused.

Detail files (open with muse.read):

- [evidence-and-harnesses.md](../lessons-detail/evidence-and-harnesses.md) — harnesses, fail-proofs, seams, evidence.
- [redaction-and-secrets.md](../lessons-detail/redaction-and-secrets.md) — scrubbers, masking, echo surfaces.
- [bounds-and-accounting.md](../lessons-detail/bounds-and-accounting.md) — caps, budgets, retention, eviction.
- [concurrency-and-generations.md](../lessons-detail/concurrency-and-generations.md) — races, generations, event sources.
- [pools-caches-and-memos.md](../lessons-detail/pools-caches-and-memos.md) — pool retirement, caches, memo invalidation.
- [parsing-config-and-surfaces.md](../lessons-detail/parsing-config-and-surfaces.md) — parsers, config, diagnostics.
- [protocols-and-transports.md](../lessons-detail/protocols-and-transports.md) — framing, handshakes, close behaviour.

## [iw-001] Check which copy is canonical before asserting a contradiction

- Trigger: The same document exists in two places and they disagree.
- Pattern: Reading the first copy found and asserting the other is wrong.
- Do instead: Verify which copy is canonical (modification time, which copy the work cites) first.
- Why: A stale copy is not evidence of an error; a false correction then has to be undone.

## [iw-010] Search for an existing unwired implementation; build only the seam

- Trigger: A lane to add a capability.
- Pattern: Implementing the capability from scratch.
- Do instead: Search first for an existing implementation behind a missing seam; if one exists, build only the wiring.
- Why: Re-implementing wastes the lane and risks divergence.

## [iw-013] Fix the defect class, not the instance

- Trigger: A review blocks on a defect that is one instance of a wider class.
- Pattern: Fixing only the reported instance, so the next review finds the same flaw in the next shape.
- Do instead: Enumerate every shape the flaw can take in the affected surface, fix the class, test each shape.
- Why: Fixing one instance leaves the rest to be found one review round at a time.

## [iw-151] Audit the twin path that skipped the earlier fix

- Trigger: A bound, rotation, or validation exists on one leg/backend and a sibling shares the mechanism.
- Pattern: Assuming the sibling is covered because the hazard was understood.
- Do instead: Grep every sibling sharing the mechanism; apply the same guard or document why it cannot reach the hazard; share the limit constant.
- Why: The earlier fix proves the threat model, not coverage; siblings are where understood hazards hide.

## [iw-004] An evidence record describes only checks the harness ran

- Trigger: Writing the evidence record for a harness run.
- Pattern: Describing a check the harness never ran as if it passed; claiming fallibility with no archived artifact (iw-032).
- Do instead: Record only checks with an artifact behind them, archive the harness and logs, mark unrun checks not run.
- Why: Reviewers check artifacts, not prose; a claim without one is not evidence.

## [iw-016] Prove a check harness can fail before trusting its pass

- Trigger: A harness pipes a test runner through a formatter/logger and prints a success marker.
- Pattern: Trusting the marker while the pipeline exit status comes from the last command, so failures exit zero.
- Do instead: Use pipefail or capture the runner status; deliberately break one assertion and confirm non-zero exit, no success marker.
- Why: A harness that cannot fail certifies broken work as passing.

## [iw-035] Tests use synthetic credentials and loopback stubs only

- Trigger: A lane's tests need credentials or a remote endpoint.
- Pattern: Using real credentials or live endpoints in tests, fixtures, or logs.
- Do instead: Synthetic credentials against loopback stubs only, never dial out; search the change for the real secret before submitting.
- Why: Synthetic data keeps secrets out of repo, logs, and history; the search proves the rule was followed.

## [iw-044] One recognized-set, shared by completion and validation, or they drift

- Trigger: A config format has recognized keys several surfaces consult: completion, validation, import, docs.
- Pattern: Each surface keeps its own literal list; completion offers dead keys (iw-062) and validation names unsuggested ones.
- Do instead: Define the set once from the code that reads each key; every surface derives from it; test exact-set equality per surface.
- Why: Reader code is the only ground truth for recognized; any second list rots immediately.

## [iw-048] A new validation warning must land on every twin surface

- Trigger: The same check is exposed through several surfaces, often duplicated code.
- Pattern: Adding the diagnostic to touched surfaces and missing a twin, so the same input warns in one place and passes in another.
- Do instead: Enumerate every surface answering the same question, add it to all in one change, test the same verdict per surface; prefer a shared helper.
- Why: Whichever surface a caller uses defines what valid means to them.

## [iw-053] A capability predicate is a routing decision

- Trigger: Adding a refusal for a combination in code with a SupportsX predicate plus a Connect/Open that can fail.
- Pattern: Making SupportsX return false, while callers route false to a fallback and true-plus-open-failure drops fail-closed.
- Do instead: Trace every caller branch for both values; for drop/refuse keep the predicate true and refuse at open with a typed error; pin it for every affected combination.
- Why: Unsupported-use-fallback versus supported-will-refuse is fail-open versus fail-closed.

## [iw-096] Unknown names in routing config must fail closed

- Trigger: A lookup by user-supplied name misses and the code treats the miss as default/direct/no-op.
- Pattern: A typo silently downgrades to the least-safe path and traffic flows, indistinguishable from intended default.
- Do instead: Named refusal at dispatch (error/drop plus counter) and validation at every setter; pin typo, empty, and case-variant names per entry point.
- Why: Defaults are for absent configuration, not unrecognised configuration.

## [iw-088] A redactor duplicated per package drifts; single-source it

- Trigger: Secret-bearing values are echoed from many packages, each with its own redaction helper or key set (iw-068).
- Pattern: Copies diverge on query, path, and authority stripping; some surface always leaks; wrapped errors embed the full value.
- Do instead: One canonical redactor in the lowest shared package; redact at result/trace/error construction; keep internal identity verbatim, redact only at report boundaries; sanitize wrapped errors.
- Why: Redaction completeness is a single-source property; per-surface passes guarantee a missed surface.

## [iw-040] Scrub secrets from structured output before serialization, not after

- Trigger: Redacting secrets from output serialized to JSON or another escaping format.
- Pattern: Text-scrubbing the serialized string; escaping (unicode escapes for &, <, >, backslash-escaped quotes) makes the plain secret unmatchable and it survives decodably.
- Do instead: Scrub the decoded structure before marshaling, walking strings, keys, and numbers; if post-scrubbing is unavoidable, scrub every escaped form too; test with a secret containing &, <, >, quote, and backslash, asserting output still parses.
- Why: Escaping is reversible encoding, not redaction.

## [iw-107] Redaction completeness needs a generated probe matrix, not examples

- Trigger: Credential masking over free text: keys, separators, quoting, encodings, nesting.
- Pattern: Example-driven fixes pass each review and leak the next variant: bracket-led values, block scalars, encoded delimiters.
- Do instead: Generate keys x separators x quoting x encoding x nesting x entry points; assert secret and tail absent, innocuous lookalikes unchanged; fix structurally in the shared helper (normalized key matching, value consumed to field delimiter, whole quoted/block values); document indistinguishable residuals.
- Why: The variant space is combinatorial; only a generated matrix explores it faster than reviewers find holes.

## [iw-047] Refuse oversized input before allocating sequence state or encoding

- Trigger: A send path allocates a sequence ID/nonce, encodes, then checks size.
- Pattern: Refusal after expensive work and burned state; gaps, or temptation to retry reusing a nonce.
- Do instead: Compute exact wire length up front with one shared helper and refuse before allocating IDs or touching the payload; test refusal consumes no ID and exact-boundary fits.
- Why: A refused operation should be free and leave no trace, especially where IDs are nonces.

## [iw-081] A size cap checked after reading a whole line is not a bound

- Trigger: Parsers cap message size but read framing lines unbounded until newline, checking after.
- Pattern: A peer streaming bytes with no newline accumulates without limit, especially after deadlines clear; the shape hides in every sibling parser.
- Do instead: Bounded line reader at every framing/head site, per-line limits from remaining budget; grep all parser variants; test endless-line consumption bounded by limit plus one buffer.
- Why: Bounds must hold during accumulation, not after it.

## [iw-083] Caps on records and values do not bound distinct-key map allocation

- Trigger: Bounding parse memory with caps on lines, records, values, and intervals, while a map builds a fresh inner collection per distinct key.
- Pattern: Maximum records each with a distinct key allocate one inner map per key, defeating anti-amplification.
- Do instead: Enumerate every input-controlled allocation count and cap each by name before allocating; test rejection at cap-plus-one distinct keys.
- Why: Amplification lives in whichever dimension is uncapped.

## [iw-160] Never allocate for a declared length; grow with bytes received

- Trigger: A framed reader allocates the peer-declared payload length before reading.
- Pattern: A header alone forces maximum-size allocation; one large chunk exceeds the buffer bound; memory tracks declarations, not data.
- Do instead: Validate the header, refuse violations from it, read in fixed pieces, slice deliver inputs at the high-water mark; state capacity bounds honestly (growth factor, drained prefix); pin declared-maximum-plus-few-bytes.
- Why: Retained memory should be proportional to bytes actually sent.

## [iw-155] Charge the aggregate budget before allocating, release on every path

- Trigger: A global memory budget over buffered bodies many legs allocate.
- Pattern: Charging after read/decode bounds retention not peak; a leg that forgets to charge, or an error path that forgets to release, bypasses or drains the aggregate.
- Do instead: Charge from a size known before allocation and true up after; deferred exactly-once release; atomic true-up under one lock; state whether the budget caps retained bytes, peak, or holding time, and which separately bounded buffers are uncharged.
- Why: An aggregate budget is only as strong as its least-charged leg and leakiest error path.

## [iw-065] A waiter timeout does not bound the work it spawned

- Trigger: Bounding concurrent work with caller deadlines and a semaphore while spawned tasks may ignore cancellation.
- Pattern: Waiters time out and free slots; abandoned workers accumulate holding sockets, and duplicate work multiplies load.
- Do instead: Per-key singleflight retained until the worker returns; joiners wait with own deadlines; the worker stores or discards the result; pin with a cancellation-ignoring fake keeping invocation count at one.
- Why: Deadlines bound waiting, not working; only retaining the in-flight entry bounds the work.

## [iw-046] Linearize revocation against triggering: decide and fire under the same lock

- Trigger: An opt-in/opt-out scheduler where disabling must guarantee no new work starts after revocation returns.
- Pattern: Checking the enabled flag under a lock, unlocking, then firing; a disable lands in the window and work still starts.
- Do instead: Fire under the same lock guarding enabled state in every firing path; document trigger must be non-blocking and never re-enter; trace the production trigger to prove it.
- Why: Off means off is a linearization property, not a flag check. Work already started may complete; it linearized before revocation.

## [iw-041] Epoch-guard async completions after clearing sensitive UI state

- Trigger: A UI clears sensitive state on logout/auth failure/navigation while rendering requests are in flight.
- Pattern: Clearing only rendered panels; a pre-clear request completes after and repopulates them; alternate entry points bypass the clear.
- Do instead: Clear in the single funnel every entry path passes through, bump a generation counter there, and check the captured epoch before rendering on success and error alike, still resetting busy flags; harness a response held mid-flight, released after the clear, asserting nothing renders.
- Why: Without a generation check, in-flight work undoes the clear.

## [iw-077] Config-derived runtime state must be re-derived at the single load choke point

- Trigger: Runtime state derived from configuration is installed at startup while config can switch or reload at runtime.
- Pattern: Patching each switch path while the data path keeps the startup value and caches keep answering.
- Do instead: Re-derive at the single assignment point every load funnels through, atomically with the swap; flush dependent caches; generation-guard in-flight work.
- Why: One choke point holds for paths nobody remembered.

## [iw-080] Cache authority must include every dimension that changes trust

- Trigger: A cache keyed by endpoint display name whose entries are trusted for security decisions, reachable over transports with different trust.
- Pattern: Qualifying hits by name alone, so a weak-transport answer satisfies a later strict lookup.
- Do instead: Store transport kind and every trust dimension; exact match on hit; missing kind is no authority; thread capture-time generation into the store guard; test cross-kind poisoning end to end.
- Why: A cache entry's authority is the weakest path that could have produced it.

## [iw-085] Pool keyed without the resolution authority reuses connections across switches

- Trigger: Long-lived clients resolving through a switchable authority, with idle pooling (iw-121, iw-124).
- Pattern: Dialling is authority-correct but pool reuse never re-dials, so requests ride connections from the previous authority; redirect hops and switch-back resurrect retired pools.
- Do instead: Key pools by monotonic authority generation captured at dispatch; close retired idle connections when in-flight bodies complete; test authority A to B to A with accepted-connection counts; audit sibling clients and document residuals by name.
- Why: Authority must bound reuse, not just dialling; a pool is part of the trust boundary.

## [iw-111] Moving work off the handler goroutine moves it out of panic recovery

- Trigger: Parallelizing per-item work that ran inline in a handler with per-request panic recovery.
- Pattern: A panic in a spawned goroutine crashes the whole process instead of failing one request.
- Do instead: Recover defer in every spawned goroutine, registered last so it runs before semaphore release and WaitGroup done; convert panic to that item's error; guard nil handles.
- Why: Panic containment is a property of the execution context.

## [iw-058] Defined-default spellings are not malformed input

- Trigger: A strict parser where invalid values must refuse by name instead of being silently dropped.
- Pattern: Treating zero/empty as invalid when the format defines them as unknown/disabled and generators emit them for unset.
- Do instead: Check spec semantics for zero/empty/list spellings first; accept and carry defined defaults exactly; pin both directions; record producer-only acceptance as a compatibility decision.
- Why: Strictness against silent drops must not break defined spellings.

## [iw-113] Validate the destination once at entry, in the units every consumer uses

- Trigger: A request target parsed at entry, then matched by rules and re-encoded by downstream dialers.
- Pattern: Loose entry parsing while encoders truncate to a narrower type, so routing decides on one port and the wire dials another.
- Do instead: One unified authority parser at entry refusing by name before routing, plus a dispatch choke-point range check; test rule-versus-wire agreement, zero dials.
- Why: Agreement between decision and action is a cross-component invariant.

## [iw-130] Validate the raw line before any trim

- Trigger: A parser trims whitespace or terminators before validating fields it forwards verbatim.
- Pattern: Trimming eats an embedded control character or repeated terminator, turning a splitting shape into a clean field.
- Do instead: Check controls on the raw line first, strip exactly one terminator, validate at parse and again at write, build before dialing.
- Why: Normalization before validation destroys the evidence validation needs.

## [iw-169] Validate before destroying the live session

- Trigger: A begin/replace operation ends the active session, then validates the new name or options.
- Pattern: A refused begin still destroys the live session; fixing one validation leg leaves the sibling after teardown.
- Do instead: Validate every refusal-causing input before ending the active session; pin active-session-unchanged per invalid class on both legs; bound sibling fields read from on-disk manifests, dropping over-cap enum values rather than truncating them into plausible ones.
- Why: Refusal must be side-effect-free; teardown order is part of the error contract.

## [iw-204] Per-item caps without an aggregate budget are not a bound

- Trigger: Auditing or hardening anything recursive, nested, retried, or counted only on success (includes, nested rule sets, armed timers, expansion walks).
- Pattern: Depth caps, per-file caps, and success-only counters each look bounded, but failures consume no budget, nesting multiplies fan-out, and entry count itself is uncapped — total work stays unbounded under a lock or per request.
- Do instead: Budget the aggregate at the operation level: count attempts not just successes, dedupe identical targets per resolution, cap total evaluations/expansions per decision, cap armed entry count, and set one aggregate deadline shared across nesting and retries. Fail closed past the budget and name the cut in diagnostics/explain.
- Why: The exploitable quantity is total work, not any single item; every cap that does not sum to a total is a shape the attacker multiplies.

## [iw-205] Guard the destination transition, not only the destination

- Trigger: A less-trusted party (module, plugin, script, rewrite rule) can change where a user-initiated request goes, while the user legitimately reaching local/private targets must keep working.
- Pattern: Blocking local destinations outright breaks legitimate local use; checking only the final spelling misses names that resolve local, redirect forms the client follows, and metadata spellings — the steering party needs only one unjudged form.
- Do instead: Refuse the transition: if the original target was outside the blocked set and the rewritten target enters it, refuse at every layer the destination materializes — spelling, resolved answers (whole-answer), and the connected IP at dial time — plus client-followed forms (redirect/refresh headers) judged with browser URL normalization, not the server parser's. Scope the dial layer to locally-dialed legs so proxied resolution is not judged.
- Why: Trust attaches to who chose the destination; the same address is legitimate when the user chose it and an attack when a third party steered the request there.

## [iw-206] A default substituted before the guard is an exemption the guard never granted

- Trigger: Hardening endpoint parsing where an empty or missing host field is defaulted (to localhost, a system resolver, a well-known port host) somewhere in the call chain.
- Pattern: The guard correctly refuses the empty value, but a caller or transport leg rewrites empty to a trusted spelling before the guard runs, so the refusal is unreachable on that leg; sibling transports each have their own defaulting site, and fixing the one the review named leaves the identical bypass on the next.
- Do instead: Judge the original value; refuse empty at every transport leg (one-shot and pooled paths separately), grep the whole surface for the substitution spelling, and pin zero-dial refusal per leg. Treat a review finding on one leg as a class and audit siblings before reporting fixed.
- Why: Defaults are trust decisions; a default applied upstream of a guard silently converts an untrusted absence into a trusted presence.

## [iw-207] A new guard breaks fixtures in packages the lane never touched

- Trigger: Merging a lane that adds a refusal (rebinding, spelling, budget) whose fixtures in other packages relied on the previously-allowed shape.
- Pattern: Lane-scoped and touched-package tests stay green; the full-suite gate then fails in unrelated packages whose stub fixtures used the now-refused shape, discovered only at ship time.
- Do instead: Before shipping, run the full suite once on the merged tree; when a fixture breaks, adapt the fixture to the guard's intended exemption spelling at full assertion strength, never weaken the guard, and get the fixture-only fix reviewed like any lane.
- Why: The guard's blast radius is every fixture that encoded the old permissive behaviour, not the packages the lane edited.

## [iw-208] An env barrier the fetch path ignores is not a barrier

- Trigger: Tests or CI keep reaching a real external fetch (dataset refresh, update check) despite dead-proxy or offline env discipline, and each attempt costs a human approval or a flaky run.
- Pattern: The fetch transport deliberately ignores proxy env (direct dial, Proxy nil), so env-level isolation silently does nothing; meanwhile any test construction that leaves the refresher seam nil inherits the process-wide real fetcher, and one call-through test downloads the dataset every suite run.
- Do instead: Stub the seam at every test construction that can invoke the op, and add a code-level kill switch checked at fetch time in the lowest fetch layer (named sentinel error, strict value, recorded as an error run, never silent success), baked into CI/package scripts. Prove it: run the full gate under normal egress env and show zero target hostnames plus the named refusal surfacing.
- Why: Isolation must live where the network call is made; discipline in tickets and proxy env cannot stop a transport designed to bypass both.

## [iw-209] Deny the namespace, not only the keys

- Trigger: A merge/extension system already denies less-trusted fragments from setting operator keys, but fragments can still define named entities (policies, groups, sets) in shared sections.
- Pattern: Duplicate definitions resolve last-wins or cross-kind shadowing, so a fragment redefining the operator's name hijacks every operator reference to it while names and UI look unchanged; nested extension declarations persist after the parent is disabled.
- Do instead: At merge time, deny fragment definitions whose name collides with any pre-existing definition across kinds (reserved built-ins included), deny nested extension declarations outright, report every skip without echoing values, and re-judge recorded lines on same-body refresh so pre-existing plants are removed instead of short-circuiting past the guard.
- Why: Whoever controls name resolution controls the operator's intent; key denylists protect settings, namespace denial protects references.

## [iw-210] Widening a refusal predicate also widens every privilege keyed on it

- Trigger: A guard predicate (blocked host, trusted origin, internal address) is widened to catch disguised spellings, while other call sites use the same predicate to grant an allowance ("original was already local, so disarm").
- Pattern: The disguised spelling now both gets refused as a target and buys the operator-intent privilege as an origin, contradicting the fail-closed exemption design; even an empty/zero-width original can disarm downstream checks.
- Do instead: Split the predicates: refusal side judges the widest folded form; privilege side requires the plain, canonical spelling an operator would deliberately write. Grep every caller of the widened predicate and classify refuse vs allow before merging; pin disguised-original cases at each allowance site.
- Why: A predicate used in both directions is two policies sharing one name; strengthening one silently weakens the other.

## [iw-211] A store-only deadline is defeated by the concurrent writer already in flight

- Trigger: Adding a write deadline to a session whose underlying connection wrapper only stores the deadline and applies it when a new write starts, while another goroutine (heartbeat, pong, pump) can already be blocked in a raw write holding the write mutex.
- Pattern: The new writer arms the stored deadline, then blocks acquiring the mutex past any bound; the in-flight writer keeps the zero deadline it started with. Fake-connection tests pass because they model the session, not the wrapper's store-only semantics.
- Do instead: Propagate deadline changes to the raw connection immediately (respecting close state under the same lock), audit every other user of the wrapper for stale-deadline effects, and regression-test with the real wrapper plus a genuinely in-flight competing writer.
- Why: Deadlines only bound work they can interrupt; arming a value nobody reads until the blocked work finishes bounds nothing.

## [iw-212] A dial-time verdict does not cover pooled-connection reuse

- Trigger: A fetch/redirect guard judges targets at dial time (answer and concrete-address checks) while transports are shared and keep-alive pooling is on.
- Pattern: A legitimate original fetch to a name resolving to a blocked address leaves an idle pooled connection; a later armed redirect to the same authority reuses it with no dial, so no verdict ever runs. Disabling keep-alives closes idle reuse but not concurrent HTTP/2 sharing before first stream assignment, so "every hop dials" overclaims.
- Do instead: Disable keep-alives on shared fetch transports, mark armed hops Close, enumerate every shared pool (including fresh-per-fetch twins and why they are safe), and document the concurrent-sharing residual instead of claiming elimination. Regression-test the pooled-reuse sequence, not only the flag.
- Why: The guard's state is per-fetch; a pooled connection carries no record of the verdict it was dialled under.

## [iw-213] A truncation cap must judge fragments against the truncated tail

- Trigger: Adding an input cap with overlap to a scrubber/redactor whose fragment decisions use unbounded lookahead (a proving delimiter far past the secret).
- Pattern: The retained window is scrubbed in isolation, so a credential whose proving delimiter sits past the overlap is emitted in clear even though the uncapped scrubber masks it; crossing tests that only place the secret across the cap all pass.
- Do instead: Pass the truncated tail into the scrub decision (scan only to the first proving delimiter or stop token and seed the lookahead ranks), or over-redact fragment tokens when truncating. Pin regressions with the proving delimiter past the overlap, plus a plain-text control that keeps its fast path.
- Why: Redaction correctness is a property of the whole text; a cap that changes what the scrubber can see changes what it decides.

## [iw-214] A cache key that omits the judging authority serves stale verdicts

- Trigger: Caching fetched/validated content keyed by URL or name while the authority that judged it (resolver generation, caller identity, allow-local policy, operator) can change between stores and hits.
- Pattern: Content admitted under a permissive context is later served to a stricter caller with no re-judging; a validator that only runs on the final hop cannot retroactively bind entries admitted earlier under different rules.
- Do instead: Bind every cache entry to the full judging context, capture that binding atomically with the fetch and thread it through nested loads, and treat validators as final-authority checks only. Document any sibling cache left unbound as an accepted deferral, not an oversight.
- Why: A cache hit is a verdict replay; if the key does not name who judged it, the replay silently inherits the weakest past judge.

## [iw-215] Incremental delimiter search must remember the searched length

- Trigger: A streaming decoder rescans the whole accumulated buffer for a delimiter on every chunk, making trickle input quadratic.
- Pattern: Restarting the scan from the previous length misses a delimiter that starts in the tail bytes of the previous buffer; resetting state on cap/overflow paths is easy to forget, so a retained over-cap buffer gets rescanned from a stale offset and stops reporting overflow.
- Do instead: Record the proven delimiter-free length on the not-found path, resume the next scan at previous-length minus (delimiter-length minus one), and reset the record on every terminal path (found, overflow, dropped input). Pin chunking-equivalence tests: byte-at-a-time output must equal whole-buffer output.
- Why: The induction only holds if every exit path maintains the invariant; one missed reset turns a performance fix into a correctness bug.

## [iw-216] Atomic file replace needs O_EXCL temp, exact chmod, and both fsyncs

- Trigger: Several writers each hand-roll temp-file-plus-rename for user data files, with plain write-then-rename and no durability ordering.
- Pattern: A predictable temp name written with truncation follows a planted symlink; create-mode permissions are widened by umask; without file fsync before rename and directory fsync after, a crash can leave a renamed but empty or missing file while the save reported success.
- Do instead: Create the temp with O_CREATE|O_EXCL and a random name (retry on collision), chmod to the exact target mode before writing bytes, write fully, fsync, close with error checked, rename (or link for no-overwrite), then fsync the directory best-effort. Dedupe all writers through the one helper so the ordering cannot drift.
- Why: Rename gives atomic visibility, not durability or symlink safety; those come from the create flags, the chmod timing, and the two fsyncs.

## [iw-217] Half-close must exist at every layer or propagation is a no-op

- Trigger: Adding end-of-input propagation to a relay whose legs are wrapped transports (framed protocols, websocket/grpc-style pipes, counting/replay wrappers around sockets).
- Pattern: The relay calls CloseWrite through a type assertion; every wrapper that embeds the connection interface without delegating CloseWrite, and every framed transport with no end-of-input frame, silently swallows the signal. The relay still drains, so tests pass while the peer never learns input ended and waits out the drain bound. Changing teardown semantics also breaks distant tests that assumed first-EOF destroys both legs and never close their client.
- Do instead: Inventory every leg type the relay can receive, give each a real end-of-input signal (protocol FIN/empty chunk/END_STREAM/close frame) or an explicit exported unsupported error with state clearing, and delegate through every wrapper under the same lock that guards writes. State honestly which transports only seal locally. After the semantics change, grep the whole tree for tests asserting post-EOF settlement and close their client legs.
- Why: A half-close signal is only as real as the weakest wrapper; a silent no-op converts a correctness feature into a bounded hang.

## [iw-218] Cap conversion before materialisation, not after

- Trigger: Converting untrusted structured input (key/value pairs, nested values, string fragments) into maps, joined strings, or encoded forms with a size cap checked on the result.
- Pattern: The expansion happens during conversion: duplicate keys, per-pair overhead, or repeated concatenation blow memory quadratically or worse before the post-hoc cap ever runs, so the cap documents a bound the code does not enforce.
- Do instead: Charge the budget as each pair/fragment is consumed, stop at cap-plus-one so truncation stays detectable, flatten iteratively instead of recursively concatenating, and apply byte caps to values at admission. Pin a test whose input is small on the wire but expands past the cap only if materialised first.
- Why: A limit checked after allocation is an assertion about the past; the resource cost was already paid.

## [iw-219] An optional-in-schema argument that starts filtering breaks existing callers

- Trigger: A query tool gains filtering on a parameter the schema declares optional, while the runtime historically required or ignored it.
- Pattern: Callers that omit the parameter (valid per schema) suddenly get empty results, a hard error, or unfiltered output depending on which layer wins; substring/token matching hides the breakage until exact-match tightening exposes it.
- Do instead: Decide the omitted-parameter semantics explicitly (no filter), keep schema and runtime in agreement, refuse only genuinely invalid values (such as an empty name) with a named error, and pin tests for omitted, empty, exact, and substring cases separately.
- Why: Optional in the schema is a compatibility promise; making the runtime stricter than the schema breaks callers who followed the contract.

## [iw-220] An aggregate budget must charge every retention path, fallbacks included

- Trigger: Bounding retained memory/CPU across many converted items (pairs, entries, expansions) with per-item caps plus an aggregate budget, where some paths substitute a canonical/shared value once the budget is spent.
- Pattern: The budget covers the main path but a fallback path (exact value when no canonical verifies, uncached search per distinct key, memo copy before budget check) retains or burns per item again, so an adversary spends the budget with a few items then replays the fallback shape a thousand times and the aggregate bound is fictional. Each fix round closes the probed fallback and the next one reopens it.
- Do instead: Enumerate every return path of the converter and charge each against the aggregate budget or return a shared constant; cap searches/caches converter-wide across distinct keys, not per key; check budget before copying keys/values into memos. Pin an aggregate regression test: budget-spender items first, then many fallback-shape items, asserting retained bytes and elapsed stay bounded.
- Why: Adversaries route around budgets through the least-charged path; a bound that exempts fallbacks bounds only honest inputs.

## [iw-221] A skip/short-circuit gate must be at least as wide as the check it skips

- Trigger: A relevance gate decides whether a full validation/guard re-run is needed (same-body refresh, unchanged-input short-circuit, cache-hit skip), using a cheap predicate such as a case-folded substring search.
- Pattern: The gate folds or normalises more narrowly than the guard/matcher it protects — e.g. gate lowercases while the matcher uppercases, and Unicode fold is asymmetric (some letters fold up but not down) — so a legacy/hostile input spelled in the wider fold is evaluated by the matcher, would be denied by the guard, yet never triggers re-judging and survives every refresh.
- Do instead: Derive the gate predicate from the guard's own classification (same fold direction, same tokenisation), or drop the gate for the whole class; pin legacy-plant tests in every twin implementation, including nested/combinator spellings, and mutation-prove by reverting the gate.
- Why: A short-circuit is only sound if its trigger set is a superset of the full check's; any width gap is a permanent bypass for inputs already inside.

## [iw-222] Single-sourcing a helper means enumerating every twin call site

- Trigger: Replacing duplicated per-surface logic (redaction, validation, formatting) with one shared helper across parallel implementations (HTTP + MCP, controller + CLI).
- Pattern: Most call sites migrate, one twin keeps the old weaker variant, and the existing test for that twin passes under both because its fixture only exercises the shape the old variant already handled — recreating exactly the drift the refactor claimed to remove.
- Do instead: Grep the tree for the old helper and every echo/consumer of the value, list each site as migrated or explicitly residual with a reason, and add a fixture in the shape only the new helper handles (positional vs URL-shaped, nested vs flat) at each migrated twin.
- Why: Drift survives in the twin nobody re-checked; a shape-discriminating fixture is what makes the miss fail loudly.

## [iw-223] A terminal error must join the close it announces

- Trigger: A session/stream type signals failure by broadcasting an error to blocked readers and closing the underlying connection, with the broadcast and the close as separate steps (often under a once-guard).
- Pattern: A reader woken by the broadcast returns the terminal error before the closer thread runs the actual close, so callers observe "session dead" while the connection, goroutines, and buffers are still alive; cleanup that assumes the error implies closed leaks or races.
- Do instead: Have every terminal return path join the close (block until the once-guarded close completes, performing it itself if it wins the once) before surfacing the error, without holding the session lock during the join; keep drain-queued-data-first semantics ahead of the terminal check. Pin a test where the broadcast wins the race and the connection is already closed when the error returns.
- Why: An error is a promise about state; if the close lags the announcement, every consumer's cleanup reasoning is built on a race.

## [iw-224] Timing assertions must start the clock before arming the timer

- Trigger: A test arms a short deadline/timeout, then measures elapsed from a later point (after setup or goroutine launch) and asserts most of the duration was waited out.
- Pattern: Under CI load the gap between arming and measuring eats most of a short deadline, so the operation correctly expires "too early" relative to the measurement start and the test flakes only in full-suite runs.
- Do instead: Start the clock before arming, size the deadline well above plausible scheduling gaps, and assert a lower bound with real margin; keep the upper bound generous. Reproduce by running the full package, not just the single test.
- Why: The deadline is absolute wall-clock; a measurement that starts late tests scheduler latency, not the code.

## [iw-225] A new refusal must surface at every entry surface

- Trigger: Adding a guard that can refuse an operation (cooldown, quota, kill switch) reachable from several surfaces: API, dashboard/UI, CLI, MCP/tool layer.
- Pattern: The core refuses correctly and the API returns a named error, but one surface swallows it — a UI handler that ignores the error and re-renders success state, a CLI that prints the message but exits zero — so users on that surface see silent no-ops and retry into the guard.
- Do instead: Enumerate every entry surface when adding a refusal; each must render the refusal distinctly (visible message, disabled control with reason, nonzero exit) and pin a test per surface asserting the refusal is observable there, not just returned by the core.
- Why: A guard users cannot see reads as a broken button; the refusal is part of the feature, not an error path to wire later.

## [iw-226] Git stash is repo-wide across worktrees; never bare-pop in parallel lanes

- Trigger: Multiple workers run in separate git worktrees of one repository and a worker stashes WIP, later running a bare `git stash pop`.
- Pattern: The stash stack is shared by the whole repository, not per-worktree, so the pop applies whichever lane stashed most recently -- another worker's uncommitted changes land in this tree, and both lanes lose track of their WIP.
- Do instead: Avoid stash in parallel-lane work; commit WIP on the lane branch instead. If a stash must be used, record its hash at creation and apply by hash (`git stash apply <hash>`), verifying the diff belongs to your lane before continuing.
- Why: Worktrees isolate working directories and indexes, not the stash reflog; assuming otherwise silently cross-contaminates lanes.

## [iw-227] A truncation marker must track truncation, not redaction shrinkage

- Trigger: A bounded echo/display truncates long values and also redacts secret-shaped values, deciding whether to append a truncation marker from the pre-redaction length or from whether redaction changed the text.
- Pattern: Redaction can shrink a value below the bound without cutting anything, yet marker logic keyed on redaction or original length still appends a truncation marker, falsely claiming bytes were dropped; meanwhile tests in untouched packages pin the old marker/placeholder shape, so fixing one package leaves distant expectations asserting the false marker.
- Do instead: Append the marker only when bytes were actually cut by the bound, tracking that as an explicit flag through redaction; no marker when redaction alone brings the value under the bound. When changing a message-shape contract, grep the whole repo for tests pinning the old marker/placeholder shape across untouched packages, classify each expectation as genuinely truncated versus redaction-shrunk before updating it, and pin the new contract explicitly for both cases.
- Why: A truncation marker is a claim about information loss; tying it to redaction makes the output lie about completeness and trains consumers and tests to ignore it when truncation really happened.

## [iw-228] HTML numeric character references do not round-trip C1 controls

- Trigger: Generating HTML with quoted attributes (or text) and escaping control/non-ASCII characters as numeric character references, assuming the parser inverts the escape exactly.
- Pattern: The HTML tokenizer remaps numeric references for C1 controls (U+0080-U+009F) through the Windows-1252 table, so parsing the generated markup yields different characters than the source value; output-shape tests pinning the escaped text pass while the value silently changes on round-trip.
- Do instead: Leave C1 controls raw in quoted attributes, where they parse back as themselves, instead of numeric-escaping them; assert parser-level round-trip by parsing the generated markup back with a real HTML parser and comparing exact attribute/text values, including the C1 range boundaries.
- Why: An escape is only correct if the target parser inverts it; a spec-mandated remapping makes a plausible-looking escape a lossy encoding that snapshot tests cannot see.
