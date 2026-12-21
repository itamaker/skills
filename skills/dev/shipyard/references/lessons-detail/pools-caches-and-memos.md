# Implementation-worker lessons detail: Pools, caches, and memos

Open before touching connection pooling, fetch caches, memo/index invalidation, or lazy construction. These lessons keep their original wording and ids;
the core file is [implementation-worker.md](../lessons/implementation-worker.md).

## [iw-089] CloseIdleConnections alone does not deterministically retire a pooled transport

- Trigger: Retiring a generation-keyed connection pool at an authority/config switch, closing idle connections while established streams may remain.
- Pattern: A just-closed stream's connection may not have turned idle yet when CloseIdleConnections runs, so the retired socket lingers; and retirement keyed on "not equal to current generation" lets a lagging dispatch evict a newer pool.
- Do instead: Account established streams (increment before handout, decrement once on close) and close the underlying connection when the count reaches zero; retire only entries older than the current generation and re-read the generation at retirement time instead of trusting the notification argument. Test idle-close with no dispatch, established-stream survival, and fresh dial beside it.
- Why: Deterministic retirement needs ownership accounting, not a best-effort idle sweep.

## [iw-090] Generation-keyed pool replacement must be compare-and-retire, not not-equal

- Trigger: A pooled transport keyed by a monotonic generation/authority counter, where dispatch reads the generation, then takes a lock to install or reuse a pool.
- Pattern: Replacing the installed pool whenever the dispatch generation differs from the installed one lets a lagging dispatch — one that read the old generation and stalled before the lock while a switch retired the old pool and a newer dispatch installed the new one — treat the new pool as retired, close its idle connections, and install an old-generation clone. Each switch under concurrent traffic can churn pools and force redials, and the failure needs a gated interleaving to reproduce.
- Do instead: Replace only on a strictly newer generation; keep the installed generation as a high-water mark even after retirement drops the pool; a stale read re-reads the generation and retries as a current dispatch (bounded retries, request context checked, then adopt-installed or private-throwaway fallback — never retire a newer pool). Reproduce with a gated generation source holding one dispatch at its stale read, asserting server-side accepted/closed counts.
- Why: Not-equal conflates older with newer; only an ordering comparison distinguishes a lagging dispatch from a switch.

## [iw-091] Tracking only the most recent underlying connection makes pool retirement best-effort

- Trigger: A shared transport/pool that dials multiple underlying connections over its life (per-connection stream caps, dead-connection replacement), with retirement that closes "the" underlying connection plus an idle sweep.
- Pattern: All but the last dial are reachable only through the idle sweep, which races connections that have not yet turned idle after their last stream closed — retired sockets linger past the authority switch they were meant to end at.
- Do instead: Register every dial in a per-entry set via the dial closure the transport retains; wrap connections so Close unregisters idempotently whoever closes them; retirement closes the whole set when no streams are established and drains it at last stream close otherwise; cap the set with a named refusal. Preserve optional interfaces the transport asserts (TLS state) and close the raw socket first when a wrapper would hide the force-close path.
- Why: Deterministic retirement requires owning every socket the pool ever dialled, not the most recent one.

## [iw-092] Early returns in a RoundTripper must still close the request body

- Trigger: Adding pre-wire early returns (context cancelled, generation retry exhausted, admission refusal) to a custom http.RoundTripper that otherwise delegates to a real transport.
- Pattern: The delegated path closes the request body; the new early return does not, violating the RoundTripper contract that http.Client relies on — it will not close the body itself after a send error. In-tree bodies are usually in-memory readers, so nothing visibly leaks and tests pass.
- Do instead: Nil-guard and close req.Body on every return path that does not delegate, and pin it with a tracking ReadCloser assigned directly to req.Body (constructors wrap it and hide the close).
- Why: Contract obligations attach to the interface, not to the paths that happen to reach the wire.

## [iw-093] Sanitise dial results at one choke point: typed-nil is failure, conn+error is closed

- Trigger: Race/walk dialers that claim the first successful connection from concurrent or sequential attempts, where the dial function is injectable or wraps several transports.
- Pattern: A typed-nil connection with a nil error passes the `conn != nil` claim check and panics or misbehaves downstream; a connection returned together with an error is dropped without Close and leaks. Each claim path (race, walk, literal shortcut, fallback) handles these differently, so fixing one leaves the others.
- Do instead: Run every dial result through one sanitiser before any claim logic: typed-nil with nil error counts as that attempt failing, conn+error is closed and never claimed, typed-nil is never closed. Pin each shape in tests per claim path.
- Why: Interface nil semantics are a property of the result, not of the path that produced it; one choke point makes the invariant auditable.

## [iw-094] Key fetch caches by the resolution authority generation, not just the URL

- Trigger: A fetcher whose name resolution authority can switch at runtime (profile/config change) while bodies are cached and revalidated.
- Pattern: Cache keyed by URL alone serves or revalidates a body fetched under the previous authority after a switch, silently crossing the trust boundary the switch was meant to enforce; redirect hops may also drift to a different authority mid-fetch.
- Do instead: Capture the authority once per fetch, resolve every hop under it, and include its generation in cache keys so entries never cross authorities. Test switch-then-fetch for both serve and revalidate paths.
- Why: A cache entry's provenance includes who resolved the name, not only what was fetched.

## [iw-095] Pool close must evict, never leave a revivable husk

- Trigger: A generation-partitioned connection pool with a Close/ClosePool operation alongside generation retirement.
- Pattern: Close retains the entry in the map with its transport cleared; the next dispatch finds and revives the same object, clearing the retired flag under still-established streams — their final close no longer drains the tracked set, fresh dials mix into the old generation's accounting, and a stale authority becomes resurrectable.
- Do instead: Close evicts every generation of the entry exactly like retirement, keeping only the transport reference so established work drains whole; dispatch partitions out any retired entry still present instead of reviving it, and creates a fresh entry with a fresh start generation.
- Why: Closed state stored in a live map is an invitation to revive; eviction makes close and retirement one code path.

## [iw-105] Conditional revalidation must snapshot cache identity, not just validators

- Trigger: A fetch cache revalidates with validators (ETag/Last-Modified) while a concurrent forced fetch can store a newer body.
- Pattern: A slow 304 refreshes the old entry over the newer body, or resurrects an entry cleared mid-flight; freshness lookups also promote expired entries in the LRU, evicting live ones.
- Do instead: Number every store and removal (sequence/epoch), snapshot both at lookup, and land 304-refresh and 200 stores only if the snapshot is still current; serve the current entry when superseded. Split peek (no promotion) from touch (actual serve).
- Why: Validators prove the origin's copy matches the snapshot, not that the snapshot is still the cache's current truth.

## [iw-121] Pool shared transports by trust mode, never across it

- Trigger: Per-query HTTP transport/client construction (clone-and-discard) causing a handshake per lookup and an idle-connection leak paced by query rate.
- Pattern: Naively sharing one transport pools connections across verification modes, so a connection established without authentication can later serve a strict query to the same host.
- Do instead: Key shared transports solely by the trust-relevant inputs (verification mode), bound idle pools, keep per-request policy (redirects, timeouts, credential stripping) on the per-query client, and verify pooling granularity (per scheme/host/port, including HTTP/2) before claiming no cross-authority reuse. Pin with transport-identity and one-connection-reuse tests.
- Why: Connection reuse is a trust decision; the pool key is the security boundary.

## [iw-124] Retire pooled connections by generation instance, not idle close

- Trigger: A shared transport pool whose authority (server, credentials, trust mode) can change at runtime while queries are in flight.
- Pattern: Closing idle connections on change does not stop multiplexed protocols from serving new-authority queries over old-authority connections, and lagging dispatches can rejoin the new pool.
- Do instead: Key transport instances by authority generation (high-water mark, never rewound), give lagging dispatches a private throwaway, retire by dropping plus idle-close so in-flight work finishes, and bound installed instances.
- Why: Authority separation must hold per connection, and only instance identity guarantees it under multiplexing.

## [iw-129] A pooled transport identity key must cover everything its dial closure captures

- Trigger: A shared/pooled transport created once from a closure over per-entry configuration, keyed by a hand-picked field list.
- Pattern: Fields omitted from the key (security mode, fingerprint, verification material) silently reuse the first entry's parameters, downgrading later entries; delimiter-joined keys also collide across field boundaries.
- Do instead: Derive the key as a length-prefixed digest over every field the closure captures, explicitly justify per-request exclusions, and table-test inequality per field plus delimiter-collision pairs. Gate teardown exemptions on lifecycle state at the record site, never on error shape, and mark closing before cleanup induces failures.
- Why: Pooling turns a key omission into a silent security downgrade, and teardown error shapes change whenever a new close mechanism is added.

## [iw-143] Value-keyed memo validation is ABA-vulnerable; key by load generation too

- Trigger: A memo/index captured from shared state is validated by comparing the source value (exact text, hash, name) before and after the capture build.
- Pattern: The source can switch A to B and back to byte-identical A during the build window; both readings name A, so an index built from B validates under A's key and persists wrong until the value next changes.
- Do instead: Bump a monotonic counter inside the state-swap operation itself (every load, equal value included, ordered before the value swap under the same lock) and include it in every memo key, hit check, and capture validation. Pin with a deterministic A-B-A interleaving test; mutation-check by dropping the counter from the conditions.
- Why: Value equality proves the endpoints match, not that the capture saw that value; only a generation that never repeats distinguishes the two visits to A.

## [iw-144] Close stale-apply races by re-reading under the publish lock, not by refusing

- Trigger: An operation reads a cached body outside locks, then applies it, while a concurrent publish (apply+store under a lock) can land a newer generation between read and apply.
- Pattern: The stale generation overwrites the newer publish, leaving live state and cache disagreeing; adding a generation check that refuses turns a benign race into a user-visible failure.
- Do instead: Re-read the cache and apply inside one critical section of the same lock every publish takes, so the operation linearizes against publishes and applies whichever generation is current; a body removed before the section reports the existing not-cached outcome. Document that host callbacks now run lock-held, and check test doubles that assumed the unlocked call.
- Why: Re-reading preserves the operation's intent (apply the current body) with no new failure mode; the lock already serializes publishers, so joining it is the whole fix.

## [iw-145] Scope an index to the operation when the quadratic work is

- Trigger: Repeated scans inside one batch operation tempt a memo on the long-lived context/server object.
- Pattern: A context-lifetime memo needs a cross-operation invalidation protocol (generation keys, ABA defence, fold rules) that dwarfs the linearization it buys, and every missed reuse-point recheck is a stale-answer bug.
- Do instead: If all repeated work happens within one operation, build the index as an operation-scoped local dropped on return; freshness then only needs generation keys checked at reuse points inside the batch, with own-write folds accepted only on an exact +1 generation advance.
- Why: Same asymptotic win, no persistence, so no poisoning window and nothing to invalidate after the operation ends.

## [iw-146] Fingerprinting an exported slice needs end keys, not just length and base

- Trigger: Indexing over an exported slice that other code (often tests) can assign or append to directly, detecting direct writes by a stored fingerprint.
- Pattern: Length + backing-array base looks sufficient until truncate-then-append restores both with different contents; reset-then-reassign can also reuse the freed address and pass a base check (allocator ABA).
- Do instead: Include first/last element keys in the fingerprint, retain the old base pointer so its address cannot be reused while the fingerprint lives, verify the hit slot still holds the key (rebuild + retry on mismatch), and document the residual same-fingerprint middle mutation. Pin with a randomized differential test against the naive scan, comparing full state after every operation including direct writes.
- Why: The differential test finds the evasion shapes in minutes; reasoning about fingerprints alone misses truncate-append because each step looks detectable in isolation.

## [iw-147] Refuse stale memo installs with an install counter, keep the prior entry

- Trigger: Moving memo construction outside its lock so a slow build no longer blocks unrelated callers.
- Pattern: Double-checked install comparing the large key under the lock is O(key), and installing a marked-invalid stale value destroys folds/updates that landed during the build.
- Do instead: Guard install with a monotonic per-memo install counter (seeds and installs bump it) or entry-pointer identity for O(1) stale refusal; generation-keyed memos revalidate live generations at install and on refusal keep the prior entry, whose hit check still self-rejects if stale. Losers return their own computed value.
- Why: The counter distinguishes build epochs without comparing keys, and retaining the prior entry preserves concurrent progress instead of trading it for a rebuild.

## [iw-148] Unexport the field to delete the fingerprint, not to add a setter beside it

- Trigger: An index/cache over an exported slice or map carries fingerprint/invalidation machinery solely to detect direct writes bypassing the mutation methods.
- Pattern: Strengthening the fingerprint each time a new evasion shape appears, while the exported field keeps every residual (same-fingerprint mutation) permanently open.
- Do instead: Unexport the field, route the legitimate replacement shape through one setter that copies input, rebuilds the index, and advances the generation in the same critical section, then delete the fingerprint and its rebuild paths. Qualify any invariant the setter technically breaks (append-only, never-vanishes) as a production-path property at every doc site, naming the sole production writer.
- Why: Removing the write surface deletes the whole evasion class; a better fingerprint only narrows it and keeps paying complexity forever.

## [iw-149] Serialize lazy construction when duplicate construction is not inert

- Trigger: Lazy first-use initialization where the build-outside-lock, one-winner-installs pattern is tempting for concurrency.
- Pattern: Discarded duplicate instances look harmless until construction has side effects: subscriptions registered, global/state hooks overwritten, files or ports claimed; losers leak and hooks can point at a discarded instance.
- Do instead: Audit construction for side effects first. If duplicates are not inert, serialize check-and-build under a dedicated mutex held only for construction, never while the built object runs, and document the lock order and why no callback can re-enter during construction. Reserve build-outside-lock for pure construction.
- Why: Exactly-one construction is the invariant when construction mutates shared state; winner-install only guarantees exactly-one retention.

## [iw-150] Bound singleflight waiters, joins, and folds; finish the flight before re-panicking

- Trigger: Coalescing concurrent memo/cache builds onto one leader build with waiting callers.
- Pattern: Unbounded waiters pile onto a slow build, a panicking leader leaves waiters blocked forever, and updates folded during the build are applied twice or lost at install.
- Do instead: Cap waiters per flight, joins per caller, and pending folds, with excess or different-key callers building privately; the leader finishes the flight (waking waiters to bounded-retry, then private build) before re-panicking; folds recorded on the flight apply exactly once at install only when the fold chain accounts for every generation step since capture.
- Why: Coalescing trades duplicate work for a waiting crowd; without caps and panic-safe flight completion it converts a performance issue into a deadlock and correctness issue.
