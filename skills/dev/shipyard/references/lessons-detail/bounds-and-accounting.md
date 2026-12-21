# Implementation-worker lessons detail: Bounds, budgets, retention, and accounting

Open before adding or changing a cap, cache, queue, store, sampler, or any retained-state accounting. These lessons keep their original wording and ids;
the core file is [implementation-worker.md](../lessons/implementation-worker.md).

## [iw-060] A data table in a heavy package taxes every light binary that reads it

- Trigger: A small binary (CLI, LSP server, helper) needs one lookup table or name list that lives in a package with heavy transitive dependencies (network stacks, crypto suites, embedded assets).
- Pattern: Importing the package for the table links its whole dependency graph into the small binary; size can triple in one release with no functional change, and nothing fails — tests pass, behaviour identical — so the regression ships unnoticed until someone diffs artifact sizes.
- Do instead: Move pure data tables to a leaf package both sides already import, keep a delegating wrapper if the old API must stay, and pin the boundary with an import-graph guard test (dependency listing for every target GOOS, ban list of heavy trees, loud failure with diagnostics). Measure binary size before/after and record both numbers in the lane report.
- Why: In compiled languages the import is the link unit; a table's address determines which binaries pay for its neighbours.

## [iw-067] A per-item refresh interval must not extend cached-failure freshness

- Trigger: Threading a user-configured refresh interval/TTL into a cache that stores both successful loads and load failures (rule sets, remote resources, conditional fetches).
- Pattern: The interval is applied uniformly to every cached entry, so a long interval also pins a cached failure: one transient fetch error then fails open (or closed) for the full user interval instead of the short default retry window. The bug ships silently because success-path tests all pass and failure tests use default intervals.
- Do instead: Split freshness by outcome: successes honour the per-item interval; cached failures cap at the default short window regardless of the configured interval, in every cache layer the value passes through. Pin with a fake-clock test: long interval + failed load, advance just past the default window, assert a refetch reaches the network layer.
- Why: A refresh interval is a statement about how stale good data may be, not permission to remember a failure that long; conflating the two turns a tuning knob into an outage amplifier.

## [iw-071] Recursion caps must cover every recursive construct and every traversal

- Trigger: An evaluator, interpreter, or rule engine with recursive constructs (nested groups, references, includes, self-referential definitions) plus a second traversal such as a linter or validator over the same structure.
- Pattern: Capping depth in the evaluator for the obvious construct only: a self-referential construct of another type recurses past the cap and stack-overflows, and the linter, having no cap at all, hangs or crashes on input the evaluator would have rejected.
- Do instead: Inventory every construct that can recurse and every traversal that walks the structure; apply the same depth budget in all of them, counting every recursive step regardless of construct type. Test each construct self-referentially and mutually, in each traversal, asserting a clean depth error instead of a crash.
- Why: A cap that guards one construct or one traversal is a suggestion; hostile or accidental self-reference will find the unguarded path.

## [iw-073] Per-token lookahead over unbounded raw text needs a linear-time proof or a length cap

- Trigger: A scrubber, parser, or matcher that, for each token in raw input, scans ahead to find a delimiter, stop field, or matching marker.
- Pattern: The lookahead rescans to end-of-line per token, so crafted input (thousands of short colon tokens, header-dense text) makes the pass quadratic; the scrub runs before the message is length-bounded, so one hostile line stalls logging or diagnostics for minutes. A string conversion inside the per-position prefix check is the same bug in disguise.
- Do instead: Precompute next-marker positions in one right-to-left pass (or memoize), compare bytes in place, cap token scans, and pin with a long-input test whose bound the quadratic version would blow by orders of magnitude. Bound raw text before scrubbing where the surface allows it.
- Why: Correctness fixes that add lookahead silently trade a leak for a denial of service on the same untrusted input.

## [iw-074] Floor-at-zero on a shared counter is not fail-closed unless release is gated on the owner's count

- Trigger: A shared budget or semaphore with per-tenant accounting, where release decrements global counters with a zero floor as the defensive guard.
- Pattern: An extra or mismatched release decrements the global counter whenever it is positive, stealing another tenant's slot; the cap is then exceeded with multiple tenants, while the defensive test only double-releases in an empty system and passes.
- Do instead: Gate each global decrement on the releasing owner's own counter being positive, keeping the invariant global == sum of owner counts under any release pattern. Test double release with a second tenant holding state, asserting the cap and the other tenant's accounting survive.
- Why: A floor protects the counter's sign, not its meaning; ownership is what makes release fail-closed.

## [iw-079] Per-finding message rendering is quadratic; render the subject once per entry and per node

- Trigger: A linter/validator that emits many findings against one input line or node, where each finding message re-renders (scrubs, truncates, formats) the whole line or node text.
- Pattern: Correct on ordinary inputs, quadratic on wide ones: N findings x O(line) rendering hangs the check on an imported file with one huge line, and the wide case is exactly the adversarial/untrusted one. Fixing the top-level subject leaves the same quadratic one level down (per-node subject re-rendered per finding on that node).
- Do instead: Render each subject once at the level that owns it (once per entry, once per tree node) and thread the pre-rendered string into message helpers; audit every remaining per-finding render for token-boundedness. Add wide-input tests for both shapes: many findings across many nodes, and many findings on a single node, with a generous time bound.
- Why: Finding count is attacker-controlled via input width; message assembly must be O(1) per finding or the diagnostic tool becomes the denial-of-service.

## [iw-082] An idle-deadline wrapper around a single large Write is a total cap, not a progress bound

- Trigger: Adding a stall/idle timeout to a connection pump by arming a deadline inside a wrapping conn's Read/Write, where the caller writes a whole buffered body in one or two Write calls.
- Pattern: Reads re-arm constantly (small buffer fills), so the bound measures stalls; the single large Write arms once, so a slow-but-progressing drain past the bound is truncated mid-body — the exact transfer the documented "never cut for total duration" contract promised to keep, and a regression versus no deadline. No write-side test exists because the read side was the motivating case.
- Do instead: Chunk inside the wrapper's Write (fixed piece size, re-arm per piece, accumulate partial counts, ErrShortWrite on short nil-error piece) so the bound measures progress on both directions; test slow-drain completion past the bound, stall timeout with partial count, and partial-write semantics. Audit every caller write shape (head+body, 100-continue) against the wrapper contract.
- Why: A deadline armed once per call bounds call duration; only re-arming per unit of progress bounds stalls.

## [iw-084] A cache bound on source length does not bound compiled size; estimators must charge every dispatch copy

- Trigger: Caching compiled artifacts of untrusted patterns/programs (regexes, templates, queries) with entry-count and source-byte caps, claiming a retained-memory bound.
- Pattern: Compilers expand compact source superlinearly (counted repeats unroll, dispatch/first-set tables copy per trailing instruction, loop-back edges copy the body first-set into every trailing pass-through). A few hundred source bytes can retain megabytes per entry, so entry cap times source cap understates worst case by orders of magnitude — and merely linting/checking an imported config populates the cache. Hand-rolled size estimators miss whichever copy site is not charged: repeat expansion, alternation prefix merges, loop-back edges, and wrappers (capture groups) that truncate the trailing-instruction count they propagate.
- Do instead: Gate caching on an estimated expanded size computed from the parsed tree (repeats multiply subtree, concat/alternation sum, trailing pass-through instructions charged per following/loop-back first-set, every wrapper propagates its body's trailing count), saturating arithmetic, over-estimate compiles uncached with unchanged semantics. Calibrate against measured retained heap for adversarial shapes, including wrapper-wrapped variants of each shape, and state the bound math (entries times per-entry budget) in the header only once probes back it.
- Why: Retention is a property of the compiled form; a bound that does not model expansion and dispatch copies is documentation, not enforcement.

## [iw-086] When per-item scan costs differ by orders of magnitude, bound a weighted aggregate at parse time

- Trigger: A verification scan over an untrusted file/collection where most items are cheap comparisons but some items cost a hash/HMAC/regex/compile each, already bounded by file-size and line-count caps.
- Pattern: Size caps still admit tens of thousands of the expensive item kind, so worst-case verification cost is set by packing density of the expensive form, not by any named budget; per-item caps alone do not bound the sum.
- Do instead: Charge each item a weight proportional to its scan cost into one aggregate budget enforced at parse/load time, so every later verification inherits the bound and refusal semantics stay uniform with existing size caps. State the admitted counts of each form and the worst-case cost in the header; test exactly-at-budget (full scan, match last) and budget+1 refusal with no content echo.
- Why: The bound that matters is total work per verification; only a weighted sum over heterogeneous items expresses it.

## [iw-099] Connection caps belong at accept time, before the handler exists

- Trigger: Capping concurrent inbound connections on a listener whose handler spawns a goroutine per connection.
- Pattern: Counting inside the handler lets a flood create unbounded goroutines before any check runs; counting in two places (accept + handler) leaks or double-releases on error paths, silently shrinking or inflating the cap.
- Do instead: Claim the slot in the accept loop with a non-blocking semaphore before spawning; refuse over-cap by closing before any protocol bytes; exactly one release per acquire, owned by either the handler's defer or the shutdown-raced-accept branch, never both. Fresh limiter per listener generation so a restart cannot be stranded below cap by the previous generation's accounting. Count and log-sample refusals so a flood cannot flood the log.
- Why: The cap must bound the resources the flood consumes — goroutines first — and single-owner release keeps the accounting exact.

## [iw-101] Cache byte accounting must clone substrings or charge the backing store

- Trigger: A bounded cache measures retained size by summing len() of parsed string fields that are substrings of a large input body.
- Pattern: Dropped lines (comments, blanks) stay alive in the shared backing string, so measured bytes undercount real retention by orders of magnitude and the cap is defeatable with padding.
- Do instead: Clone every retained field at parse/store time (or charge the full source length), and regression-test with a padded body asserting both measured bytes and heap growth stay bounded.
- Why: A cap that measures views instead of ownership bounds nothing.

## [iw-115] Pre-checks before materializing keys must not trust script-visible length

- Trigger: Bounding a host-side walk of script values (decode, serialize) where enumerating keys is superlinear and uninterruptible.
- Pattern: Checking a length property before enumerating looks bounded, but subclasses/getters/own properties can lie about length, and wrappers/proxies route around the check into the same enumeration — the amplification returns through the nearest exotic shape.
- Do instead: Read length through captured intrinsics (brand-checked getters captured before script runs), pre-check every exotic shape that can present many keys (string wrappers, typed arrays, proxies of both), and document the residual that cannot be pre-checked (trap-returned key lists) with its proportionality argument. Test spoofed lengths at sizes that would visibly spin.
- Why: A bound is only as strong as the least trustworthy value it reads; script-visible properties are attacker-controlled.

## [iw-120] Normalize cap sentinels at construction, not at every branch

- Trigger: A size/budget parameter where zero means one mode (live/unlimited-with-wire-bound) and positive means capped, with branches keying variously on `== 0`, `<= 0`, and `> 0`.
- Pattern: One outlier branch treats negative as capped-mode or skips the wire bound entirely, so an untested negative input buffers without bound while every existing caller (0 or positive) behaves.
- Do instead: Normalize the sentinel once in the constructor (negative to the single live value), make every branch key on the normalized form, audit adjacent caps for the same mismatch class, and pin equivalence of {0, -1, -cap} across all modes in tests.
- Why: Sentinel semantics enforced at one choke point cannot drift branch by branch.

## [iw-122] Clone substrings on store, or byte caps account fiction

- Trigger: Storing parsed lines, keys, or names that are substrings of a large joined body into a byte-capped store, copying only string headers.
- Pattern: A tiny stored line pins the whole backing body while accounting charges its own length; many such entries retain gigabytes at megabytes accounted. Map overwrite assignment also replaces the stored key header, so even pre-seeded entries get re-pinned by a substring overwrite.
- Do instead: Clone every stored string (fields, section names, key on first insert and on pre-seeded overwrite) once on store, share the one clone across map/index/queue, keep reads sharing the stored clone, and pin with backing-pointer inequality tests against substrings of a large body.
- Why: Retained memory is the backing array, not the slice length; caps must bound what is actually held.

## [iw-123] Resume failed scans at the end of the maximal run

- Trigger: A text scanner that matches a name plus a suffix run, then requires a terminator; on failure it retries one byte later inside the run.
- Pattern: Every embedded name rescans the same run to the same terminator, giving quadratic time on repeats of name-plus-separator, and each grammar extension (spaced, multi-segment suffixes) reopens the hole.
- Do instead: Scan one maximal run, commit only on the terminator check, and on failure resume at the run's end — any name inside shares the terminator and fails identically, so successive runs are disjoint and total work is linear. Pin with scale repeats of every failure shape.
- Why: Linearity follows from disjoint scanned regions, not from bounding each attempt.

## [iw-131] State queue bounds over the stale-drain path, not one entry

- Trigger: A bounded pending-callback queue whose slots release on entry expiry while queued callbacks survive into later entries.
- Pattern: A bound proven within one entry breaks across entries: late cancellation callbacks from successive expired entries stack behind a fresh queue, unbounded in generation count, even though each entry respected its cap.
- Do instead: Hard-cap the total at every append site, drop only already-expired callbacks under overflow, let live completions evict the oldest stale entry, state the guarantee as exactly-once queueing (not delivery), and test multi-generation late callbacks plus the drain peak.
- Why: Caps that ignore cross-entry residue are arithmetic, not bounds.

## [iw-137] Check allocation bounds before splitting or decoding, and clone retained substrings

- Trigger: Parsing an untrusted bounded file by splitting lines/fields and base64-decoding values, then checking counts and lengths.
- Pattern: Split/decode allocate proportional to hostile input before any bound trips, field scans split comment tails the grammar never reads, and retained substrings pin the whole file text in memory for the entry's lifetime.
- Do instead: Count separators and check encoded lengths before split/decode, cap field scanning at the fields the grammar reads, derive encoded-length bounds exactly from decoded caps (no off-by-one rejecting valid maxima), and clone or literalize retained substrings. Probe exact-max valid values alongside over-max refusals.
- Why: A size cap on the file is not a bound on transient allocation or retention; order of operations decides both.

## [iw-142] Length-prefix fields in dedup/hash keys instead of separator joins

- Trigger: Building a dedup or cache key by hashing separator-joined fields, some attacker-controlled.
- Pattern: Separator bytes inside a field shift the boundary, so distinct tuples hash identically and a distinct event is silently suppressed as a duplicate.
- Do instead: Hash each field length-prefixed (fixed-width length, then bytes) and numeric fields fixed-width, streaming large fields in chunks so no concatenation copy is needed. Pin chunk boundaries against an independent reference stream.
- Why: A separator join is not an injective encoding when fields can contain the separator; length prefixes make collisions require breaking the hash itself.

## [iw-154] Evict when refusal would lie, refuse when eviction would surprise

- Trigger: Adding a cumulative cap to a store whose write path reports success/timestamps to callers, or whose entries users explicitly created.
- Pattern: Refusing a record-store write after the work already applied makes the reported state false and lets stale entries block fresh ones; evicting user-created entries silently destroys intent.
- Do instead: For derived/record stores, evict oldest-first in batches (amortized, generation-advancing, folds/memos invalidated rather than folded across the eviction) and refuse only oversize inputs before any work. For user-authored entries, refuse by name before mutating, identical on every twin surface. Document which class each store is.
- Why: The cap semantics must match who owns the entry: records degrade and recreate, authored state must never vanish silently.

## [iw-157] Batch fan-out needs a total budget, and budget cuts are not cancellations

- Trigger: An update-all/refresh-all batch that fetches many resources serially or with bounded concurrency, each with its own per-item timeout.
- Pattern: Per-item timeouts multiply by item count, so the batch handler freezes for count times timeout; when a total deadline is added naively, cut-off items are reported as caller cancellations or generic failures and partial progress is misreported.
- Do instead: Give the batch one total budget that each item inherits as remaining time; report budget-cut items with a named budget-exceeded code distinct from caller cancellation, keep already-applied items applied, and leave single-item operations unbudgeted if that was their contract. Apply identically on twin surfaces.
- Why: The batch is the unit the caller waits on; its bound and its failure vocabulary must both be batch-shaped.

## [iw-158] A retained event copy needs its own bound, separate from the exact result

- Trigger: An operation returns an exact result to the caller and also stores a copy in a bounded ring/buffer (event log, history, audit trail), where each entry can carry many long keys or labels.
- Pattern: The ring caps entry count, so retention looks bounded, but each entry retains caller-sized strings (and aliases caller memory); count cap times per-entry bytes is the real bound and can be orders of magnitude larger than the accounting claims.
- Do instead: Build the retained copy separately with each key/label truncated and cloned at the label cap; keep the caller-facing result exact. Write the worst-case arithmetic (entries x per-entry cap) into the accounting comment, and pin total retained bytes for a max-size call in a test, including non-aliasing by backing pointer.
- Why: Count-bounded is not byte-bounded; the copy nobody reads is the one that accumulates.

## [iw-164] A truncated measurement is a lower bound; exact deltas must not drain it

- Trigger: Accounting charges a store/directory from a scan that stops early at a cap (truncated lower bound), while later shrink/delete operations subtract exact deltas from the charged figure.
- Pattern: Repeated exact subtractions drain the lower bound to zero while real data remains, so the aggregate admits a full new budget on top of the residue; the invariant comment still claims admission rests on exact figures.
- Do instead: Mark truncated entries, make delta adjustments a no-op on them, and floor the scan stop at the aggregate cap so a truncated charge itself refuses growth until a refusal-path rescan can measure exactly. Pin with a truncated-charge-plus-deletes test that ends in an exact rescan and exact-cap admission.
- Why: A lower bound minus exact deltas is neither a bound nor exact; accounting must know which kind of number it holds.

## [iw-165] A capacity switch must sync on growth, not on the next new lease

- Trigger: A tunable aggregate budget whose capacity is re-resolved when a new lease/handle is created, while existing leases grow through a direct charge path.
- Pattern: After an operator shrinks capacity to relieve pressure, a long in-flight holder keeps growing against the old cap indefinitely if no new lease intervenes (and a grow does not admit in-flight growth); the doc claim "switch applies to new charges" is false for growth, which is a new charge.
- Do instead: Sync capacity on every growth charge before claiming, with a cheap generation check on the fast path and lock ordering that releases the config lock before taking the budget lock. Pin with a test that switches, then grows an in-flight lease with no intervening new-lease call, in both shrink and grow directions.
- Why: The operator intent behind a capacity change is about the next byte charged, whoever charges it.

## [iw-166] Count caps do not bound bytes when the key is client-controlled

- Trigger: A retained map (traffic by host, DNS cache, site keying) caps entry count, but keys come from client input whose ingress limit is a large head/frame cap.
- Pattern: Count cap times maximum key length is the real bound and can reach gigabytes of key text while the accounting claims the count cap; truncating keys with a prefix also merges distinct clients and can echo credential-shaped input.
- Do instead: Bound at the retention point: keys within the legitimate length key byte-identically, longer keys retain under a deterministic hashed marker with no input bytes echoed. Make the marker form canonical and length-capped so a spoofed marker cannot itself exceed the bound, and make bounding idempotent so double-bounding paths agree. Audit count x max-key-length for every retained map.
- Why: Retention bounds must be stated in bytes; a count cap over attacker-sized keys is not a memory bound.

## [iw-167] Bound eviction work by evictions, not rounds

- Trigger: An aggregate budget evicts globally-oldest entries across several caches, with a per-store round limit to bound work under contention.
- Pattern: When entries were inserted alternately across caches, stamps interleave and each round frees only one or two entries, so a large legitimate store exhausts the round limit and is refused despite ample evictable room and zero contention; repeated stores churn entries before one lands.
- Do instead: Bound total evictions per store (per-call bound plus one full cache), counting every eviction path including busy-victim fallbacks, and check admission before the bound so landing exactly at the bound succeeds. Every round evicts at least one entry or returns, so the eviction bound also bounds rounds. Pin with interleaved stamps and entry size far below the shortfall.
- Why: Rounds are not work; bounding the wrong unit refuses progress-making operations deterministically.

## [iw-168] Growth-only refusal keeps an over-budget store drainable

- Trigger: Adding an aggregate byte budget over a family of user/API state stores, where refusal semantics must not trap existing state.
- Pattern: Refusing any store operation while over budget blocks the shrinks and deletes that would drain it, and auditing only the named stores misses a sibling store in the same struct with no cap and no key cloning.
- Do instead: Refuse only growth (positive delta past the budget, named error, checked before mutation under the lock); shrink, equal replacement, delete and read never refuse, even from an over-budget total. Audit sibling stores in the same struct and bring the uncapped variant into the aggregate with entry/count caps and cloned keys.
- Why: A budget that cannot be drained is a lockout; the named stores are rarely the whole family.

## [iw-170] A bound's trim must cover every creation path, including empty-result ones

- Trigger: A capped store creates an entry early in an operation, but the trim/evict call sits inside a later conditional that only runs when the operation produced a result (non-empty ordering, a match, a success).
- Pattern: The no-result path (empty member list, no match, fallback) still retains the freshly created entry per distinct client key, so spraying keys grows the store past both its count cap and its byte aggregate forever; tests only exercise the result-producing path.
- Do instead: Hoist the trim to cover creation itself: whenever an entry was stored and (created or grew), trim, outside result gates. Audit every creation call site for its trim, and pin with a spray test through the empty-result path asserting count and charged total stay at cap.
- Why: Creation is the growth event; gating the bound on the operation's outcome leaves the outcome-free path unbounded.

## [iw-171] Thread in-flight protection through nested trims, not just the outer one

- Trigger: An operation updates entry A, then a nested helper (statistics, counters) creates entry B and runs the shared budget trim protecting only B.
- Pattern: When A dominates the budget and B was absent (evicted earlier, or cleared by a reset that spares A), B's creation trim evicts A whole — including the update just written to the now-detached struct — instead of evicting A's oldest sub-entries last as the outer path intended. Seeding helpers that pre-create B mask it in tests.
- Do instead: Pass a protection ref (outer entry plus helper entry) through every nested count/create helper so all trims in the operation protect the in-flight entry: sub-entries evictable last, shell never. Pin with the helper-entry-absent variant of the full-budget test, and verify the test fails on the pre-fix code.
- Why: Protection that stops at the first helper boundary is defeated by the helper's own growth.

## [iw-172] Copied fields unpin the backing buffer; substrings retain the whole input

- Trigger: A parser stores string fields sliced from a large decompressed/read buffer, then caps retained entries and name bytes.
- Pattern: Each retained substring pins the entire backing array, so the real retained memory is the input size (tens of MiB) regardless of the entry/name caps; the arithmetic in the bounds comment describes slots, not what is actually held.
- Do instead: Copy stored fields at the retention point (string([]byte) or strings.Clone) so retained memory matches the charged arithmetic, and pin with a test that retained strings lie outside the input backing array. State worst-case retained and parse-peak figures separately, labelled as mutually exclusive maxima when they are.
- Why: A bound computed on logical sizes is fiction while substrings pin physical buffers.

## [iw-173] Exempt completing operations from eviction, after duplicate checks

- Trigger: A fragment/partial-state reassembler gains an aggregate byte or count cap enforced by evicting other in-flight sets when a new fragment arrives.
- Pattern: The fragment that completes a set can itself trigger eviction of unrelated sets (or its own) even though completion immediately frees the whole set; likewise a fragment class that carries no payload/address yet can destroy an existing set via per-set caps meant for retained data.
- Do instead: Run duplicate/inconsistency checks first, then exempt genuinely-completing arrivals from eviction (the transient over-budget state exists only under the lock and is bounded by the per-set cap), and exempt no-payload arrivals from per-set data caps while still charging/counting the empty set so it expires. Pin completing-at-full-budget and no-payload-against-existing-set tests.
- Why: Eviction exists to bound retained state; an arrival that frees state, or retains none, should never destroy other state.

## [iw-174] Amortize steady-state trim with a watermark below the cap

- Trigger: A byte-budgeted store trims back to exactly the cap on every write once full, and trimming requires sorting or scanning all entries.
- Pattern: At steady state every write pays the full sort/scan to evict one entry, turning a memory bound into a per-write CPU tax proportional to store size.
- Do instead: When over cap, trim down to a watermark below the cap (e.g. seven-eighths) in one batch, so the sort cost amortizes over the writes that refill the gap. Keep the protected/in-flight entry rules identical, and pin exact charged totals after batch eviction.
- Why: Bounds should cost O(1) amortized at steady state, not O(n log n) per write.

## [iw-175] Route every removal through one charge-releasing helper

- Trigger: A store gains aggregate charged-byte accounting with many removal paths: completion, expiry, eviction, error, replacement, per-entry-cap drop.
- Pattern: One path deletes from the map directly without releasing its charge (or releases twice), so the charged total drifts from reality and the cap either leaks headroom forever or admits unbounded growth; grep-level review misses it among many delete sites.
- Do instead: Funnel all removals through a single helper that deletes and releases exactly once, charge each component at exactly one point (e.g. address only on the fragment that first carries it), and audit with a grep that no other delete on the map exists. Pin charge-unchanged tests for duplicate/inconsistent arrivals and exact totals after each removal path.
- Why: Accounting invariants survive only when there is one place that can break them.

## [iw-176] A semaphore bounds running work, not the queue behind it

- Trigger: Expensive shared work (issuance, fetch, compile) is singleflighted behind a semaphore, with callers carrying their own deadlines.
- Pattern: The semaphore caps concurrent execution while distinct-key flights, per-flight waiters, and queue-wait time grow without bound; a setup deadline abandons the caller but the queued work keeps accumulating, and a comment claims the bound comes from the work's own timeouts.
- Do instead: Cap in-flight-plus-queued flights, waiters, and queue-wait time as separate dimensions, failing fast with a named error past the caps. When a caller — including the flight's leader — hits its deadline, detach the shared flight from that caller's cancellation so remaining waiters and still-valid cache population survive; detached executions count against the flight cap, never spawn uncapped replacements.
- Why: Every queue dimension needs its own bound; bounding execution alone leaves the queue as the unbounded resource.

## [iw-182] A cap enforced only on creation is not a bound

- Trigger: A pool/cache cap is enforced when a new entry is created or when an entry idles, but entries can also settle idle via failure paths (dial error, abandoned open) that skip both.
- Pattern: Concurrent creations whose operations all fail leave the pool over cap; later traffic to existing entries never re-enforces, and rotating use keeps idle timers fresh, so the excess is permanent.
- Do instead: Enforce the cap at every settle point — each dispatch, each pending-release, each close including retired entries — with the current operation's key protected. Test the failure-settle shape explicitly: N concurrent distinct operations that all fail must leave the pool at cap.
- Why: A bound that only some paths enforce is a bound on the paths you remembered; failure paths are where entries accumulate unobserved.

## [iw-191] Unauthenticated plaintext records inside an encrypted stream need a lifetime cap

- Trigger: A record layer tolerates stray plaintext records (compatibility/change-cipher-spec style) inside an otherwise authenticated encrypted stream, skipping them in the read loop.
- Pattern: Per-stage handshake caps look complete while the post-handshake read loop skips plaintext records with no counter and no payload validation, so an on-path injector who cannot break the AEAD can still starve the connection forever under the read lock.
- Do instead: Cap tolerated plaintext records over the connection lifetime (not per read), validate their payload exactly, and test the flood at the Read level with the peer holding the connection open.
- Why: Anything unauthenticated that the read loop consumes unboundedly is a starvation channel, however harmless each record looks.
