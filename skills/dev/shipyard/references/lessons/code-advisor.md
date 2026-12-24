---
lessons:
  - id: ca-001
    added: 2026-11-23
    status: active
  - id: ca-002
    added: 2026-11-24
    status: active
  - id: ca-003
    added: 2026-11-25
    status: active
  - id: ca-004
    added: 2026-11-29
    status: active
  - id: ca-005
    added: 2026-12-07
    status: active
  - id: ca-006
    added: 2026-12-08
    status: active
  - id: ca-007
    added: 2026-12-08
    status: active
  - id: ca-008
    added: 2026-12-10
    status: active
  - id: ca-009
    added: 2026-12-14
    status: active
  - id: ca-010
    added: 2026-12-14
    status: active
  - id: ca-011
    added: 2026-12-17
    status: active
  - id: ca-012
    added: 2026-12-17
    status: active
  - id: ca-013
    added: 2026-12-17
    status: active
  - id: ca-014
    added: 2026-12-17
    status: active
  - id: ca-015
    added: 2026-12-17
    status: active
  - id: ca-016
    added: 2026-12-18
    status: active
  - id: ca-017
    added: 2026-12-18
    status: active
  - id: ca-018
    added: 2026-12-18
    status: active
  - id: ca-019
    added: 2026-12-18
    status: active
  - id: ca-020
    added: 2026-12-18
    status: active
  - id: ca-021
    added: 2026-12-18
    status: active
  - id: ca-022
    added: 2026-12-18
    status: active
  - id: ca-023
    added: 2026-12-18
    status: active
  - id: ca-024
    added: 2026-12-18
    status: active
  - id: ca-025
    added: 2026-12-18
    status: active
  - id: ca-026
    added: 2026-12-18
    status: active
  - id: ca-027
    added: 2026-12-18
    status: active
  - id: ca-028
    added: 2026-12-19
    status: active
  - id: ca-029
    added: 2026-12-19
    status: active
  - id: ca-030
    added: 2026-12-19
    status: active
  - id: ca-031
    added: 2026-12-19
    status: active
  - id: ca-032
    added: 2026-12-19
    status: active
  - id: ca-033
    added: 2026-12-19
    status: active
  - id: ca-034
    added: 2026-12-19
    status: active
  - id: ca-035
    added: 2026-12-19
    status: active
  - id: ca-036
    added: 2026-12-19
    status: active
  - id: ca-037
    added: 2026-12-19
    status: active
  - id: ca-038
    added: 2026-12-19
    status: active
  - id: ca-039
    added: 2026-12-19
    status: active
  - id: ca-040
    added: 2026-12-19
    status: active
  - id: ca-041
    added: 2026-12-20
    status: active
  - id: ca-042
    added: 2026-12-20
    status: active
  - id: ca-043
    added: 2026-12-20
    status: active
  - id: ca-044
    added: 2026-12-20
    status: active
  - id: ca-045
    added: 2026-12-20
    status: active
  - id: ca-046
    added: 2026-12-20
    status: active
  - id: ca-047
    added: 2026-12-21
    status: active
  - id: ca-048
    added: 2026-12-21
    status: active
  - id: ca-049
    added: 2026-12-21
    status: active
  - id: ca-050
    added: 2026-12-21
    status: active
  - id: ca-051
    added: 2026-12-21
    status: active
  - id: ca-052
    added: 2026-12-21
    status: active
  - id: ca-053
    added: 2026-12-23
    status: active
  - id: ca-054
    added: 2026-12-23
    status: active
  - id: ca-055
    added: 2026-12-24
    status: active
  - id: ca-056
    added: 2026-12-24
    status: active
  - id: ca-057
    added: 2026-12-24
    status: active
  - id: ca-058
    added: 2026-12-24
    status: active
  - id: ca-059
    added: 2026-12-24
    status: active
---

# Code-advisor lessons

General lessons for the code-advisor role. Read at entry, before
starting work. Protocol: [lessons.md](../lessons.md).

## [ca-001] Show the before/after contrast in a narrow re-review

- Trigger: A narrow re-review of a fix.
- Pattern: Re-asserting that the fix was applied.
- Do instead: Show the before/after contrast — quote the exact pre-fix lines that fail the check and the post-fix lines that pass it.
- Why: Without the contrast, a re-review cannot prove the fix changes the outcome — it can only repeat the claim.

## [ca-002] Scope a negative claim to the surface actually searched

- Trigger: A report states "no X exists" for a whole target.
- Pattern: The evidence covers one class or entry point, but the sentence claims the whole target.
- Do instead: Write the negative for the searched surface only ("within class C, no X"), and state what a whole-target search would need to look like for the broader claim.
- Why: A surface-scoped search cannot support a whole-target negative, and the over-claim survives review precisely because it reads like the supported one.

## [ca-003] Reproduce the worker's discriminating evidence yourself

- Trigger: A review whose verdict rests on the worker's test or mutation claims.
- Pattern: Quoting the worker's pass counts as the review's evidence.
- Do instead: Re-run the suite and the mutation or negative controls in a scratch copy and report your own numbers.
- Why: A review that repeats the worker's numbers adds no independent evidence; only a reproduction can catch a harness that passes for the wrong reason.

## [ca-004] Treat a re-review as a fresh adversarial pass

- Trigger: A narrow re-review of a fix for a reported defect.
- Pattern: Checking only the listed fixes, so each round surfaces a new defect of the same class that the previous pass never looked for.
- Do instead: Re-probe the whole affected surface as if reviewing it for the first time, hunting for other instances of the same defect class — not just ticking the listed items.
- Why: A fix list describes what was changed, not what is still wrong; a checklist review can only confirm the list.

## [ca-005] When one quantity appears in two related checks, verify from the source whether it is the same variable

- Trigger: A spec or evidence paraphrase uses one bare quantity name (for example "count") in two places — a gate and a formula.
- Pattern: Implementing both with different variables because the paraphrase leaves the identity ambiguous, then writing a test that pins the wrong outcome.
- Do instead: Resolve the identity from the primary source (the same slot or variable in the underlying artefact, or the same field in the spec) before implementing, and name the quantity explicitly in code and comments.
- Why: Two checks sharing one variable is a common shape, and the paraphrase hides it until a test bakes in the wrong value.

## [ca-006] Diff a stale-based branch against its merge-base, not against the main tip

- Trigger: Reviewing a branch whose base is behind the main tip.
- Pattern: Diffing the branch against the main tip, so a commit that landed on main after the fork reads as a deletion by the branch.
- Do instead: Diff against the true merge-base, state the base in the review, and treat any file in the tip-diff that is not in the merge-base diff as main's own work, not the branch's.
- Why: The tip diff mixes the branch's work with main's later commits, and a phantom deletion can block a merge or, worse, be "fixed" by deleting real work.

## [ca-007] A class deletion needs a live-data test

- Trigger: Deleting UI copy as a class (for example every empty-state string).
- Pattern: Deleting strings that render only when live data exists (server-supplied per-field help, truncation caveats) along with the static filler.
- Do instead: For each string, check its render condition: if it appears only when live data exists, it is information, not filler — restore it and record the distinction.
- Why: A class rule cannot tell static filler from conditional information; the render condition is the discriminator, and deleting live information removes functionality the user never asked to remove.

## [ca-008] Verify an "untouched" claim against the prior state, not the current one

- Trigger: A worker reports a set of items as "untouched" or "unchanged" by its lane.
- Pattern: Accepting the claim from the current state alone — the items look bare or unchanged now, so the claim reads as true.
- Do instead: Check the claim against the prior state (the diff or the previous round's evidence): confirm each item was already in that state before the prior work, and treat an item whose current state was itself produced by an earlier change as changed, not untouched.
- Why: A current state can be the product of an earlier deletion or edit, so "looks untouched now" is not proof nothing changed; only the prior state shows whether the claim holds.

## [ca-009] Re-review the fix diff, not just the original findings

- Trigger: A conditional verdict's blocker fix comes back for the flip-to-GO check.
- Pattern: Verifying only that the named findings are addressed, while the fix itself introduces a new defect in the same guarantee it was repairing (for example a retry mechanism whose retries can never succeed).
- Do instead: Review the fix diff as new code against the original guarantee, hunting for failure modes the fix created; require an injection test for each new path the fix adds, not only for the paths it repairs.
- Why: A fix changes the state space; the most likely new blocker sits inside the mechanism added to close the old one, and a findings checklist cannot see it.

## [ca-010] When exposure widens, fail closed on guessable credentials, not only empty ones

- Trigger: A feature widens a service's network exposure (new listener, remote access, sharing) behind an existing credential check.
- Pattern: The fail-closed guard rejects only the empty/missing credential, while a default, derived, or guessable credential (for example a key that defaults to the bind address itself) passes — harmless on loopback, a full compromise on the wider surface.
- Do instead: Enumerate every credential value the existing configuration can produce, including defaults and derivations, and fail closed on any that an attacker on the new surface can guess; keep the narrower surface's behavior unchanged.
- Why: Exposure changes the threat model for values that were previously safe by locality; the guard must be re-derived for the new surface, not inherited from the old one.

## [ca-011] Recognized-but-unread constructs are silent swallowing — audit the gap between parser and readers

- Trigger: Reviewing a completeness claim that unsupported input is reported by name (import validation, config linting, format compatibility), where the parser recognizes more constructs than any reader consumes.
- Pattern: The report names unknown constructs and known-but-unimplemented ones, but a construct the parser recognizes for validation — a typed/named section, a reserved key, a completion-list entry — has no reader at all, so its contents are accepted, preserved, and silently ignored. It falls between "unknown" (named) and "supported" (honoured), and tests may even assert it is not flagged.
- Do instead: Enumerate three sets from the code — what the parser recognizes, what readers actually consume, what the report names — and diff them. Anything recognized but unread must be named in the report (per construct, without echoing sensitive contents) or explicitly waived with a tracked follow-up; check completion lists and docs for dead entries that advertise the unread construct as live.
- Why: Recognition creates an impression of support; the silent gap is exactly where user data goes to be ignored, and only a set diff across parser, readers, and report finds it.

## [ca-012] When a lane activates dormant state, audit the lifecycle, not just the producer

- Trigger: Reviewing a change that starts populating a record, cache, or table that was previously always empty, with consumers already in place.
- Pattern: The producer mechanics review clean — exactly-once, correct quantity, honest clock — while the system-level effect goes unexamined: consumers now trust records that can go stale, failure paths invalidate nothing, and guard rails calibrated for the empty state (sticky holds, drop thresholds, rate gates) interact to pin wrong decisions forever. The blocker lives in the composition, not in any single function.
- Do instead: Trace one full lifecycle with the state live: record created, world changes, failure observed, next decision. Ask what invalidates, what expires, what bounds recorded values, and which consumer wins when record and live signal disagree. If invalidation is missing, require it or an explicit recorded acceptance with the consequence stated where the gap was previously documented as closed.
- Why: Activating state is a behavior change to every consumer at once; reviewing only the new writer misses the pinning, flapping, and staleness the readers will now exhibit.

## [ca-013] Review predicate flips by tracing the fallback each value selects

- Trigger: A diff changes a SupportsX/capability/feature predicate's return value for some configuration combination.
- Pattern: The change reads as honest capability reporting and reviews clean locally, while the caller treats false as "use the fallback path" and true-plus-refusal as "drop fail-closed". The regression lands on a pre-existing combination the lane was not aimed at, often with no test pinning its old predicate value, so nothing fails.
- Do instead: For each flipped combination, trace caller branches for both predicate values and name the traffic each selects, including partial fallbacks (loopback-only direct, silent drop vs warned refusal). Check sibling precedents in the same code (malformed config, special-case refusals) for the established fail-closed convention, and require test pins for every affected family before GO.
- Why: Capability predicates are routing decisions wearing metadata clothing; only the caller trace reveals whether a flip is honesty or a fail-open regression.

## [ca-014] When a lane adds a preferred algorithm, audit the handshake around it, not just the primitive

- Trigger: Reviewing a lane that adds/offers-first a new cipher, KEX, or transport mode in a negotiated protocol.
- Pattern: Review verifies the construction (key derivation, framing, known-answer vectors, tamper rejection) and approves, while the negotiation layer regressed: mitigation signalling missing, per-direction selection asymmetry, sequence/nonce lifecycle across the handshake boundary, or fallback paths that now select combinations neither peer offered.
- Do instead: For algorithm-addition lanes, explicitly check: (1) spec-mandated mitigation signalling and enforcement, including messages received before agreement; (2) selection symmetry — the chosen algorithm must be the first mutual choice in each direction independently; (3) counter/nonce reset and wrap behaviour at the cleartext-to-encrypted transition; (4) what a peer that offers only the new algorithm (no legacy fallback fields) negotiates. Name the concrete downgrade/truncation scenario if any check fails.
- Why: Primitive correctness is the easy half; downgrade and truncation holes live in negotiation state machines and only appear when preference order changes.

## [ca-015] A type name that promises a security property is a claim to verify at the wire

- Trigger: Reviewing or auditing a connector, transport, or mode whose name implies encryption/authentication/verification (suffixes like -tls, -secure, verified).
- Pattern: The name is trusted; a documented divergence comment ("performs no upgrade, parameter inert") sits in code for rounds while credentials flow in cleartext; sibling types honor the options, so option-parity checks pass.
- Do instead: In audits, list every name-implied security property and verify each at the byte level (first record on the wire, failure mode against a plaintext peer, no fallback); treat a divergence comment about a security property as a bug report, not documentation.
- Why: Names are user-facing security claims; only wire evidence settles them.


## [ca-016] Audit new read-only surfaces by payload field, and check cap tests actually reach the cap

- Trigger: Reviewing a lane that adds diagnostic/status/export commands over existing internal payloads, or a resource cap with a scripted-fixture test.
- Pattern: Redaction is applied per command name while credential-bearing fields (configured parameter maps, full URLs, raw config lines, schema defaults) ride along in payloads the lane did not create, so several surfaces print secrets verbatim despite a redaction commit. Separately, a cap test whose fixture never satisfies the exact-match predicate gating insertion (name mismatch, wrong error shape) stores nothing and passes `size <= cap` vacuously, leaving the cap branch unexercised.
- Do instead: Enumerate every field of every payload a new surface renders and classify it (strip wholesale, redact strings recursively incl. keys/array scalars, explicit-content exception documented); require tests per surface in every rendering mode. For cap tests, verify the fixture satisfies the insertion predicate and assert exact final size/lookup counts, not just an upper bound.
- Why: Secrets leak through inherited payloads, not new code; and an upper-bound assertion over an empty store proves nothing.

## [ca-017] In separator-ambiguity scrubbing, every stop/preserve heuristic is a leak surface

- Trigger: Reviewing a scrubber that must guess where a credential ends in separator-ambiguous text (commas/spaces inside values, nested forms, continuation tails) and keeps some tails visible as legitimate fields.
- Pattern: Each preserve heuristic (closing punctuation ends continuation, equals-sign aborts lookahead, uppercase token reads as a field, known-field stop) protects a legitimate shape at the cost of leaking a credential tail spelled to satisfy it; rounds of review find one heuristic at a time, and undocumented ones read as oversights rather than tradeoffs.
- Do instead: Inventory every stop/preserve heuristic in the diff; for each, demand either removal (over-redact, per the stated preference), narrowing to the legitimate form exactly, or a documented residual with a concrete leaking input pinned in tests. Probe tails crafted to satisfy each heuristic.
- Why: A heuristic that decides "this tail is safe to print" is a security decision; unenumerated, it is an unreviewed one.

## [ca-018] When a fix claims completeness against a named mapping, re-derive the set yourself and diff

- Trigger: Reviewing a fix for an incomplete enumeration (fold table, denylist, encoder coverage) whose correctness claim is "complete against mapping/spec X".
- Pattern: Checking the examples named in the previous round all pass, while un-named members of the same set remain open; the fix converges only when the reviewer stops sampling examples.
- Do instead: Independently generate the full set from the named mapping or spec, parse the committed artifact, and diff for missing/extra/wrong entries; probe compositional loopholes (sequences that vanish or compose into the alphabet) before signing off.
- Why: Example-based re-review certifies the examples; set-based re-derivation certifies the claim.

## [ca-019] Dead-option naming: enumerate the adjacent key cluster and fact-check every exemption premise

- Trigger: A lane that names/refuses silently-inert options (dead keys) for some option cluster, with exemptions for modes where the key is claimed live.
- Pattern: The named keys get handled while adjacent keys carrying the same user-expectation signal (a stronger one, even) stay silent, contradicting the lane's own claim; and an exemption justified by "live in mode X" survives review because the mode name sounds plausible, while the actual dial/read path for mode X never consumes the key.
- Do instead: Enumerate the full adjacent key cluster from the parser's option set, not from the lane description, and demand a refuse/warn/live verdict for each cell of key x mode. For every exemption, trace the concrete code path that supposedly consumes the key in that mode; if no read exists, the exemption is a silent-inert hole and any message claiming the key applies there is factually wrong.
- Why: Users read the presence of any one of these keys as intent; naming only the subset the lane happened to list leaves the strongest signals silent.

## [ca-020] Validate the value the reader will use: duplicate keys and warning-echo redaction shapes

- Trigger: Reviewing a validator/linter lane that checks configuration values and echoes them in warnings.
- Pattern: Two misses recur. (1) The checker validates the first occurrence of a duplicated key while the reader's map makes the last occurrence live — warning on a shadowed value and missing the malformed live one. (2) Warning redaction strips credentials only in URL form (scheme://user:pass@host?token=) while the bare form (user:pass@host, host?token=) and credential-bearing paths echo verbatim into check/import/editor surfaces.
- Do instead: Probe duplicate keys in both orders against the reader's actual precedence (first-wins vs last-wins per section), and probe the echo with every credential shape the value grammar tolerates — bare, URL, path-token, query, fragment. Require redaction to keep only the recognisable non-secret parts (scheme/host/port).
- Why: A validator that checks a different value than the runtime uses, or leaks through its own diagnostics, converts a safety lane into a false-negative and a disclosure channel.

## [ca-021] Fail-closed hardening walks: classify every error site, not just the mutating one

- Trigger: Reviewing a permission-tightening or cleanup walk over a pre-existing tree that skips foreign/unreadable entries at the chmod site so one bad entry cannot brick startup.
- Pattern: The skip is wired only where the fix was motivated (chmod denied), while sibling error sites — open, stat, readdir, lstat — still propagate; an already-correct-but-unreadable directory never reaches chmod, fails to open, and bricks every subsequent start, the exact failure the skip was meant to prevent. A second shape: deterministic bounded selection (smallest-N) implemented by re-sorting on every batch arrival, quadratic-ish on a hostile huge directory.
- Do instead: Enumerate every error return in the walk and demand a skip-vs-fail verdict per site and per entry class (root vs non-root, permission vs other); probe the already-conforming-but-inaccessible entry, not only the non-conforming one. For bounded selection, check sort frequency against arrival batch size and require a watermark or heap so retained memory and sort count stay O(budget).
- Why: Hardening that fails closed on foreign data converts a planted entry into a permanent denial of service; completeness is a property of all error sites, not the one that was patched.

## [ca-022] Silent-truncation fixes need normalization-variant probes, not just the reported spelling

- Trigger: Reviewing a fix for silently truncated security config (list values split by a field separator, stray tokens ignored), where the fix warns on stray-shaped tokens.
- Pattern: The reported spelling warns, but sibling spellings the grammar also accepts — individually quoted items, single quotes, whitespace inside quotes, padding remnants split at '=' — still truncate silently, because shape checks normalize less than the real parser does (quote stripping, per-item trim). Each narrow re-review finds one more spelling.
- Do instead: Probe the full normalization matrix the parser applies (quote forms, inner/outer whitespace, separator remnants, positional-field exclusion) against the warning path in one pass, and require the shape check to normalize exactly as the value parser does. Pin every variant in tests, plus no-false-positive cases (quoted positional secrets, legit quoted values).
- Why: A warning that covers one spelling of a silent downgrade leaves the downgrade; equivalence with parser normalization is the actual invariant.

## [ca-023] Stubbing the socket does not stub the resolution that happens before it

- Trigger: Reviewing tests that stub a packet/connection seam for a hostname-addressed service (STUN, DNS, DoH) to prove they never touch the network.
- Pattern: The code resolves the default hostname with a real resolver before opening the stubbed socket, so the test still emits real DNS queries — hermeticity claims based on the socket stub alone are false, and the leak is invisible in assertions.
- Do instead: Trace the full path from test entry to first packet, including default hostnames and resolver construction; require stubbed sites to also pin IP literals (resolution short-circuits) or inject a resolver seam, and document at the seam that a socket stub alone is insufficient.
- Why: Network contact starts at resolution, not at connect; a stub boundary must cover everything before the first packet.

## [ca-024] Literal-skip shortcuts must match the old resolver's family semantics

- Trigger: Reviewing a seam/stub lane that short-circuits resolution for IP-literal hosts so stubbed tests never resolve for real, claiming nil-default production equivalence.
- Pattern: The skip accepts any parsed IP, but the production resolver it bypasses was family-restricted (for example IPv4-only lookup), so an other-family literal that used to error now succeeds and the probe proceeds over a family the code elsewhere documents as unsupported. Equivalence claims pass because tests only cover the intended family.
- Do instead: Probe literals of every family and form (plain, mapped, zoned) against the old resolver path and require the skip condition to accept exactly the set the old path would have returned; pin the rejected family in a test on both stubbed and nil-default paths. Also check that forwarding of the new seam through delegation layers has a test that would fail if the forwarding line were deleted — literal fixtures can mask a missing forward.
- Why: A shortcut is equivalent only over the input set where both paths agree; family is part of that set.

## [ca-025] Seam-closure claims must enumerate the legs they do not cover

- Trigger: Reviewing a lane that adds an injectable dial/resolver seam to close a hermeticity or authority leak, claiming the path is now stubbed.
- Pattern: The seam covers the direct and one proxy leg, but a sibling leg (another proxy protocol's CONNECT, a fallback dialer, a delegation constructor) still dials outside it; docs say "the dial seam" unqualified, so a later test stubbing only the seam still emits real packets through the uncovered leg.
- Do instead: Enumerate every leg that can reach a socket from the entry point, check each against the seam, and require the seam's documentation to name exactly which legs it carries and which it does not; record uncovered legs as explicit follow-ups rather than letting the claim imply completeness.
- Why: A seam is only as hermetic as its least-covered leg, and unqualified docs turn a scoped fix into a false guarantee.

## [ca-026] Fail-closed fixes must cover setter surfaces, not only the dispatch path

- Trigger: Reviewing a lane that makes an unknown/invalid name fail closed at use time.
- Pattern: Dispatch refuses, but an API/MCP/UI setter still accepts and stores the bad value (or echoes it back unquoted into logs), so the invalid state persists and every later request fails confusingly instead of the configuration being rejected up front.
- Do instead: Enumerate every surface that can set the value (config load, API, MCP tool, UI form, replay/import) and require the same validation on each, with named errors; check echo paths for quoting/redaction of the rejected value.
- Why: Validation at one surface is a partial invariant; stored invalid state outlives the request that created it.

## [ca-027] Audit the twin front door for every fixed surface

- Trigger: A fix lands in one API surface (HTTP handler, CLI, RPC tool set) while a parallel surface implements the same operation with its own copy of the logic.
- Pattern: The twin keeps the original vulnerability (non-atomic write, unbounded cache, raw echo) and users reach it through the other door; the fix report claims the operation is safe unqualified.
- Do instead: Grep for duplicate implementations of the fixed operation across all surfaces before GO; either fix the twin in the same round or record it as an explicit follow-up and qualify the claim.
- Why: Security properties belong to the operation, not to one entry point.

## [ca-028] Probe the fix's own new surface, not only the original inputs

- Trigger: Narrow re-review of a fix commit for a leak/perf/race blocker.
- Pattern: The exact reported inputs pass, but the fix introduces its own residual in the same class: an exemption keyed on charset that a differently-encoded secret satisfies, a chain-walk loop that is quadratic on repeats of the trigger word, a death path that drops a queued signal when the loop is outside its select. Accepting on the original inputs ships the residual.
- Do instead: Generate close variants of the original failing input (encodings, terminators, password bytes, repeat counts, interleavings with the loop busy elsewhere), measure scaling on repeats of the trigger, and require regression tests for the variants found. Confirm test sensitivity by checking the new test fails without the fix.
- Why: Fixes reshape the boundary; the nearest leak is usually adjacent to the new code, not the old.

## [ca-029] Memoized chain walks still rescan the final element per trigger

- Trigger: Reviewing a scanner that memoizes chain-end/lookahead positions to claim linear time.
- Pattern: The walk is memoized but the verdict on the chain-final element (secret-like, valid, expensive predicate) re-runs for every trigger in the chain against the same final element, restoring quadratic behaviour when that element is long; the linear test uses a short final element and misses it.
- Do instead: Probe scaling with repeats of the trigger plus a long final element, and require the verdict memoized per element index alongside the chain memo, with a long-final-element linear test.
- Why: Linearity must hold for every per-trigger cost, not only the traversal.

## [ca-030] When a gate becomes load-bearing, re-audit its predicate's dictionary

- Trigger: A lane adds an exposure gate (bind refusal, auth requirement) keyed on an existing classification predicate (effective credential, loopback host, trusted origin).
- Pattern: The predicate was previously advisory (a warning, a browser-only gate), so its spelling gaps were cosmetic; the new lane makes it the only barrier, and respellings the predicate misses (numeric variants, zones, alternate IP forms) become full bypasses.
- Do instead: Probe the predicate with the full spelling dictionary of the values it classifies, including forms only other parsers accept, and require fixes inside the shared predicate so every consumer inherits them. Check ordering side effects too (warnings that echo the credential firing before the refusal).
- Why: Raising a check's stakes raises the required completeness of everything it depends on.

## [ca-031] Probe new warnings against live-parse shapes and combined paths

- Trigger: Reviewing a lane that adds lint/validation warnings over a tolerant parser.
- Pattern: Tests cover the malformed shapes the lane names, but not shapes that parse live yet look malformed (bracket-prefixed names, directive comments), nor paths where two reporters' warnings combine — false positives and double naming ship while every lane test passes.
- Do instead: Probe with entries that are valid but visually malformed, directive variants the parser skips, and the combined load path (resolver plus scan) asserting exactly-once naming; require regression tests at the combine site, not only the unit scan.
- Why: Warning accuracy is only observable where parser, scan, and combiner meet.

## [ca-032] Per-item caps do not bound aggregate accumulation

- Trigger: Reviewing a lane that caps each file/record/name read or accepted, in a walk or store that accumulates many items in memory or state.
- Pattern: Every individual item passes its cap while the aggregate (directory walk, repeated capped requests, never-pruned state entries) grows without bound; lane tests assert per-item refusal and miss the sum.
- Do instead: Ask what bounds the total at every accumulation site the lane touches, require a running-total cap or a documented residual with a named follow-up, and probe with many at-cap items rather than one over-cap item.
- Why: Resource bounds compose multiplicatively; the exploitable quantity is the sum, not the item.

## [ca-033] Probe redaction parity across every echo surface

- Trigger: Reviewing credential redaction that exists in text scanning, structured option maps, and JSON walkers at once.
- Pattern: Each surface implements the key grammar separately, so a spelling masked in text leaks in JSON (or the reverse): separator variants, suffixed keys, nested objects resetting walker context, multi-segment keys.
- Do instead: Probe the same blob through every surface with spelling matrices (separator classes, suffixes, nesting shapes) and require identical masking, or a documented bounded-grammar residual; check walker context propagates through objects as well as arrays.
- Why: Attackers and accidents pick the weakest echo; parity is the security property, not any single surface.

## [ca-034] When a lane sanitizes one error path, audit its neighbours

- Trigger: Reviewing a lane that strips secrets or session identifiers from one error return (handshake, connect, fetch).
- Pattern: Adjacent return points in the same function return the same recorded error raw, so the leak class survives one branch over; the lane's tests only cover the sanitized path.
- Do instead: Grep every return of the shared error value and every wrapper type that can carry the secret (URL errors, recorded upload errors), classify each as sanitized or residual, and require the residuals be named with a follow-up even when pre-existing.
- Why: The fix proves the class matters; leaving sibling paths unnamed reopens it silently.

## [ca-035] Probe refusal accounting separately from completion accounting

- Trigger: Reviewing a concurrency cap with a bounded pending queue for completions and refusals.
- Pattern: Refusals share the completion queue counter, so undelivered completions let later calls past the cap (or throw instead of refusing via callback) on the synchronous path while the async path looks correct.
- Do instead: Require separate counters, exactly-once slot release on every exit (delivery, expiry, panic, double callback), and tests that saturate with undelivered completions before probing the next refusal on each transport shape.
- Why: Caps fail at the accounting seams between delivery modes, not in the happy path.

## [ca-036] Enumerating a credential key is not enough: probe every derived matcher and sibling

- Trigger: Adding a credential-bearing key whose name contains no credential-shaped segment to a shared redaction key list.
- Pattern: Derived matchers (segment, joined, camel, dot, substring) may not match the enumerated key on some surfaces while matching sibling keys that must stay visible, so the secret leaks on the weakest surface (often the shareable diagnostics bundle).
- Do instead: Probe each surface with every spelling and echo form (assignment, colon, quoted, JSON with escapes, inline, space-carrying values) and assert siblings stay untouched; also check the new scan itself for quadratic rescans on single-line many-pair input.
- Why: Redaction coverage is per-surface and per-spelling; the least-covered sink decides the leak.

## [ca-037] A behaviour change in a shared decoder breaks stale pins in other packages

- Trigger: Tightening trust/validation in a shared codec or parser that other packages consume.
- Pattern: Distant tests pin the old lenient divergence (truncated data still trusted, malformed input still accepted), so the lane's own package is green while the full suite fails at release time.
- Do instead: Grep all consumers and their tests for the old behaviour when reviewing, update stale pins to the new named rule with the rationale in the test comment, and treat a full-suite run as part of the lane's evidence, not only targeted tests.
- Why: Divergence pins are documentation of the old contract; changing the contract without updating them defers the failure to the most expensive gate.

## [ca-038] A GO verdict should still name the residuals it accepted

- Trigger: Reviewing a lane that closes one instance of a class (echo surface, unbounded field, quadratic scan) while siblings remain.
- Pattern: The verdict says GO with no record of the accepted siblings, so the next round rediscovers them by accident or assumes the class is closed.
- Do instead: List non-blocking should-fixes with file:line and severity reasoning, distinguish deliberate design (documented rationale) from deferred work, and hand the coordinator candidate wording for the alignment record. Verify the lane's own residual list against a grep of the class, not only the diff.
- Why: Accepted residuals are next round's scope; unnamed, they become silent gaps.

## [ca-039] Atomicity claims in comments are reviewable assertions

- Trigger: A diff documents that a check-and-apply is atomic, or that no concurrent writer can slip between steps.
- Pattern: Reviewing the code paths the diff touched and accepting the comment, while a writer outside the diff (a flag toggle, an on-demand store) takes a different lock or none.
- Do instead: Grep every writer of the guarded state and verify each takes the claimed lock; where one does not, require either wrapping it or qualifying the claim with the actual convergence argument. Flag stale comments the fix made false in the same pass.
- Why: The next reader trusts the comment instead of re-deriving the locking; a false atomicity claim is a latent race with documentation cover.

## [ca-040] Verify performance claims in comments against compiler evidence

- Trigger: A diff claims zero/low allocation, stack buffers, linear time, or no copies in comments or commit messages.
- Pattern: Reviewing the logic and accepting the claim, while the compiler (escape analysis, inlining limits) or a count-only test quietly contradicts it.
- Do instead: Check escape analysis or benchmarks yourself, and require the pinning test to measure the claimed quantity (bytes for allocation claims, scaling for complexity claims) with thresholds the old code would fail.
- Why: A false performance claim with a green test is worse than no claim: the next reader optimizes around a property that does not hold.

## [ca-041] Audit value-keyed memo validation for ABA poisoning

- Trigger: A diff memoizes an index/map built from shared state and validates captures by source-value equality (text, hash) sampled before and after the build.
- Pattern: Reviewing single-switch and equal-value-reload cases, which pass, while a double switch A-B-A inside the capture window validates a B-built structure under A's key indefinitely.
- Do instead: Ask what distinguishes two visits to the same value; require a monotonic load generation bumped inside the swap itself in every key/hit/validation, verify counter-vs-value ordering under the lock (never new value with old generation), and check hit paths and fold/update paths carry the stale generation so they self-reject.
- Why: Indefinite poisoning from a millisecond window is exactly the failure value-equality validation cannot see; severity is set by persistence, not window size.

## [ca-042] A warm-up comment in a test is a filed-but-unfixed race

- Trigger: Reviewing concurrency, or a test that initializes/warms a lazy member before the concurrent phase "to avoid" a first-use race.
- Pattern: The comment documents a real unsynchronized lazy initialization that production callers can still hit concurrently; fixing only the named member leaves identical lazy members on the same struct (state, registries, caches) racy.
- Do instead: Grep tests and code for warm-up/pre-initialize comments as race reports, audit every lazy member of the struct, require a barrier-release stress test that fails under the race detector on the base, and check read paths capture one pointer per snapshot instead of re-reading the field per key.
- Why: The workaround proves the race was known and reachable; scope is the pattern, not the one member someone happened to warm up.

## [ca-043] A settle sleep before a negative assertion is a flake surface, name it

- Trigger: A concurrency test sleeps a fixed interval, then asserts something did not happen (a waiter cap held, a caller stayed blocked, no extra build ran).
- Pattern: Passing locally and under race, while a goroutine delayed past the sleep under load arrives after the state moved and the assertion fails spuriously; the sleep duration becomes an unowned timing assumption.
- Do instead: Prefer hook-held deterministic pins (hold the leader/build open, signal arrival, assert while held). Where a negative assertion cannot be made deterministic, record it as an accepted residual with the exact interleaving that flakes, so a future failure is triaged as known instead of re-investigated.
- Why: Negative timing assertions fail in the direction of false alarms; naming the interleaving up front keeps CI signal trustworthy.

## [ca-044] Check the sibling surface the lane did not touch

- Trigger: A lane bounds or validates one implementation of an interface (one store, one leg, one twin) and claims the surface is covered.
- Pattern: A second implementation reachable through a fallback (empty config root, alternate backend, direct construction) keeps the old unbounded or unvalidated behavior; the claim holds only on the path the tests exercise.
- Do instead: Enumerate every production implementation and every construction path of the interface, including fallback/default branches, and verify each carries the bound or is documented as caller-owned. Require a test through the fallback path, not just the primary.
- Why: Fallback paths are production paths with worse testing; a bound that stops at the primary implementation is a claim, not a property.

## [ca-045] Ask which one-line mutation the new tests would miss

- Trigger: A lane adds an invariant (charge/release pairing, charge-before-allocation, allowance-vs-wire accounting) with a large new test suite.
- Pattern: Tests exercise helpers in isolation and assert end-state amounts, so deleting the release defer, dropping the lease hand-off, or charging after allocation passes the whole suite; coverage looks thorough while the headline invariant is unpinned.
- Do instead: For each headline invariant, name the smallest mutation that breaks it and check a test fails: end-to-end through the real pump/handler rather than the helper, baseline-return assertions after each cycle, a recording seam that observes state at allocation time, and budget sizing where double-charging refuses. Require mutation results in the fix report.
- Why: Invariants die by one-line deletions during later refactors; only mutation-pinned tests notice.

## [ca-046] Review the fix commit as new code, including its callers' contract

- Trigger: A narrow re-review of a blocker fix that introduces a helper with a documented caller contract (escape before embedding, bound before storing, validate before use).
- Pattern: The helper is correct in isolation, but a caller added in the same commit violates the contract (embeds unescaped, stores unbounded), or the helper's guarantee fails on inputs shaped by the surface's own language (grouped syntax, encoded forms) that the original probe did not try.
- Do instead: In narrow re-review, enumerate every caller of the new helper and check each against the stated contract; re-probe the original bypass class with surface-native variants, not just the exact failing inputs. Treat a false doc claim about a same-commit caller as a blocker.
- Why: Fixes relocate trust to a contract; the contract is only as good as its least careful caller.

## [ca-047] When a lane closes a stale-work window, probe the entry side, not just the queue side

- Trigger: Reviewing a lane that adds generation/epoch gating to queued or in-flight work (abort on generation death, latest-wins coalescing, restart safety).
- Pattern: The queue-side abort is correct and well tested, so review passes — while the entry point still accepts work from a dead generation because callers never present their generation and the gate reads current state. The documented invariant fails through the front door.
- Do instead: Enumerate every production call site of the gated entry point and check what generation evidence each one presents; construct the deschedule-across-restart interleaving explicitly (timer fires, caller stalls, Stop+Start, caller resumes) and the in-flight callback-from-old-subscription variant. Require a dead-token test, not only queued-abort tests.
- Why: Generation machinery is only as strong as its weakest entry point; fixing where work waits does not fix where work enters.

## [ca-048] Guards that match one spelling fail when a later stage canonicalizes variants

- Trigger: A pipeline deletes or validates a sensitive field by exact spelling (lowercase header name, exact key form) before hooks/rewrites run, and a later stage accepts or canonicalizes case/format variants of the same field.
- Pattern: The guard looks complete and its tests pass on the canonical spelling, while a variant set after the guard is neatly canonicalized and forwarded — credentials and hop-by-hop fields leak through the spelling the guard never saw.
- Do instead: Probe every casing/format variant at every stage boundary, especially fields introduced after the guard; require the drop/validation at the final synthesis point under a fold-insensitive match, with a wire test where the variant is set by the post-guard stage.
- Why: A guard is only as strong as the last stage that can reintroduce the field.

## [ca-049] Charge the retained form, not the wire form

- Trigger: A budget charges bytes as they arrive on the wire, but the retained representation is a parsed map/slice whose per-entry overhead multiplies small entries, or a slice whose capacity exceeds its length.
- Pattern: Many tiny fields retain several times their wire bytes with zero growth charge, and a capped list retains a full-size backing array behind a handful of entries; the arithmetic claim is true of the wire and false of memory.
- Do instead: Compute growth against the retained-form size (map-form bytes minus wire baseline, clipped slice capacity), state the per-entry allowance, and pin with a many-tiny-entries test plus a capacity assertion on retained slices.
- Why: Budgets bound memory, and memory holds the parsed form, not the bytes that produced it.

## [ca-050] Flag sibling-lane grammar merges that hardcode a context parameter

- Trigger: Two parallel lanes edit the same parser/validator, one unifying the grammar, the other parameterising it for a second context (different default port, scheme, or mode).
- Pattern: Each lane is correct alone; a naive textual merge keeps the unified wrapper with the first context's hardcoded parameter, silently breaking valid inputs in the second context.
- Do instead: In review, name the merge resolution explicitly: parameterise the context value through the shared grammar at every return site, and require tests pinning both contexts' defaults after the merge.
- Why: Merge conflicts are visible; semantic parameter loss is not — it passes the first context's tests while breaking the second.

## [ca-051] Probe delimiter order: structural suffix before userinfo strip

- Trigger: A display/matching helper strips userinfo at the last '@' and cuts path/query/fragment suffixes, in some order, to avoid echoing credentials.
- Pattern: Stripping userinfo first lets an '@' inside the suffix win, so the suffix credential becomes the displayed host — and if the classifier shares the order, suffix content decides matching. Encoded, semicolon, and fullwidth delimiters, delimiters inside the userinfo itself, recursion after the delimiter, and fullwidth colons each reopen the echo.
- Do instead: Require structural-delimiter cut before userinfo strip in both classifier and display, probe '@' before/after every delimiter class (encoded and fullwidth included), delimiter-in-userinfo password shapes, and terminal/recursive results; validate the recursion result and recurse after the first '@', never the last.
- Why: Order of cuts is the security property; each fix that only handles the probed shape leaves the next delimiter class open.

## [ca-052] Probe bounded-prefix scrubs against the full-scrub oracle, deciding tail past the cut

- Trigger: A lane bounds display/lint scrubbing to a prefix for performance, with straddle checks for constructs crossing the cut.
- Pattern: Each review round closes the probed shapes and the next construct class leaks — encoded heads, skeleton-delimiter interleaving, cross-delimiter scanners, synthetic-tail suppression, scheme-colon spans with no trigger byte — because the check enumerates shapes instead of proving the prefix trigger-free.
- Do instead: Oracle-probe bounded vs full-scrub-then-truncate with heads in the kept window and deciding tails past the cut across encoding, delimiter, and filler classes; require a construction argument (any trigger in prefix falls back) rather than accepting shape lists.
- Why: The deciding context is unbounded; only a trigger argument bounds it.

## [ca-053] Mutation-prove a regression test pins the shape it claims

- Trigger: A fix adds a regression test for a concurrency/timing shape (blocked writer, stalled peer, gated queue) and the narrow re-review must confirm the test actually exercises that shape.
- Pattern: The test passes both with and without the fix because a neighbouring mechanism (an older deadline arm, a rendezvous pipe blocking the other direction, a queue position one step earlier) releases the wait anyway; the claimed interleaving never occurs, so the regression can return undetected.
- Do instead: In re-review, mutate the fix away in a throwaway copy and require the new test to fail; if it still passes, identify which mechanism actually released the wait and demand the test be reshaped (block the correct direction/queue) until the mutation discriminates.
- Why: A regression test that cannot fail is documentation, not protection; mutation is the cheapest proof it pins the shape.

## [ca-054] Trace a computed value to the wire, not just to the handler result

- Trigger: A lane adds reporting fields (bounds, counters, gap flags) to a handler/tool result and claims consumers can now detect loss or turnover.
- Pattern: The handler computes the fields and unit tests assert them on the internal result, but the renderer/dispatcher that serialises the actual wire response drops unknown fields, so the feature is dead code for every real consumer while all tests pass.
- Do instead: In review, follow the value through rendering/dispatch to the exact bytes a consumer receives; require a wire-level test asserting the field (or notice) is present with correct values, absent/byte-identical in the clean case, and not duplicated on sibling surfaces that already carry it.
- Why: Internal-result assertions prove computation, not delivery; only the wire is the contract.

## [ca-055] When test execution is blocked for the advisor, split the verdict: code GO, test evidence owed

- Trigger: The advisor's environment refuses to run tests (risk check, sandbox policy, missing toolchain) in the review worktree.
- Pattern: The advisor either stalls the lane waiting for execution it cannot get, or issues an unqualified GO that silently implies tests passed.
- Do instead: Issue the code verdict on inspection and mutation reasoning, state explicitly that test execution was blocked and which targeted runs are owed, and have the coordinator run exactly those on the lane tip before merging, recording who ran what. A conditional whose only condition is green targeted tests is mergeable once the coordinator evidences them.
- Why: Review quality and test evidence are separate claims; conflating them either blocks good lanes or launders unrun tests into a GO.

## [ca-056] Scope widened matching to records the legacy writer could produce

- Trigger: A fix widens match/claim semantics to accommodate a legacy record form (an old writer stored an edge form current readers strip), normalizing the lookup key for every record.
- Pattern: Normalizing for all records silently changes behaviour for inputs no writer ever produces -- a record form that should claim nothing suddenly claims an operator-owned variant -- and per-lane tests stay green because they only probe the legacy shape. A differential reference with an adversarial input pool catches it at integration time.
- Do instead: Characterize exactly which record forms the legacy writer could emit, scope the widened matching to that predicate, and keep every other input on the exact prior semantics. Treat a differential failure after a "targeted" fix as evidence the fix's scope, not the reference, is wrong until adjudicated; pin both the legacy claim and the non-legacy no-claim.
- Why: Compatibility widening is a claim about a specific historical writer; unscoped, it becomes a silent semantics change for the whole input space.

## [ca-057] Calibrate rate budgets against the peer stack's real grant granularity

- Trigger: A flood/rate budget is sized from protocol arithmetic (window size, frame counts) and reviewed for whether legitimate traffic can trip it.
- Pattern: The arithmetic assumes the peer replenishes in large units (e.g. half-window grants), but the actual peer library replenishes at a small fixed threshold, so legitimate throughput emits far more frames per byte than assumed and the budget kills healthy connections at a fraction of the intended rate.
- Do instead: Read the peer implementation's actual refresh threshold (vendored dependency source, not the RFC) and redo the math at that granularity; pin the derived throughput (refill/frames-per-unit x unit size) in a test so changing a constant forces re-deriving the claim.
- Why: A budget is only as safe as its worst-case legitimate cadence, and that cadence is a property of the peer code, not the protocol.

## [ca-058] Redaction matching must be at least as wide as every reader fold

- Trigger: A display/redaction layer masks credential-shaped names while other readers (parsers, dispatch, config loaders) fold case or Unicode variants when accepting those same names.
- Pattern: A spelling a reader accepts (e.g. a Unicode case-fold variant that lowercases to the credential name) is not recognized by the narrower redactor, so the value echoes in cleartext exactly where masking was promised; each layer looks correct in isolation.
- Do instead: Enumerate every fold/normalization any reader applies to the name space and make the redactor's matching a superset, judging by the exact post-fold name rather than prefix shape; probe the exotic spellings against both reader acceptance and redactor masking.
- Why: Masking that is narrower than acceptance is a leak with extra steps; the safe direction is over-masking display, never under-masking.

## [ca-059] A redaction fix needs a parent-version differential, not only new probes

- Trigger: Reviewing a fix that masks a newly found secret spelling or surface, where fresh adversarial probes for the reported shape all pass.
- Pattern: Fixing one surface/spelling exposes neighbour forms on other surfaces, and the fix itself can unmask values the parent version masked; new probes only check shapes the reviewer imagined. In a segmented scan, a clean segment judged by name alone or value alone can stop or skip the scan, letting later secrets leak behind clean segments.
- Do instead: Adversarially probe every output surface, and compare against the parent version over the same corpus to catch fix-introduced unmasking -- any value masked before and clear now is a blocker until adjudicated. Require the scan to judge each segment by both name class and value region and to continue past clean segments rather than terminating or skipping the rest.
- Why: Redaction regressions are silent leaks; only a parent differential distinguishes a still-leaking old shape from a leak the fix created, and segmented input hides secrets behind the first clean segment.
