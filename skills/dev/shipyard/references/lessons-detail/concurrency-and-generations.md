# Implementation-worker lessons detail: Concurrency and generations

Open before touching shared state, reload/switch paths, event sources, or generation gating. These lessons keep their original wording and ids;
the core file is [implementation-worker.md](../lessons/implementation-worker.md).

## [iw-036] Retried undo of a delete must treat already-absent as success

- Trigger: Cleanup/undo steps are retained and retried after a failure (pending-cleanup sets, teardown retries).
- Pattern: Retrying a delete-style undo verbatim, so when the residue disappeared by another route (kernel teardown on close, a later flush superseding an earlier delete, an ambiguous timeout where the delete actually applied, manual cleanup) every retry fails with not-found and the pending set is permanently poisoned.
- Do instead: Make undo idempotent: classify the already-absent outcome as success per command family with conservative, documented signatures gated on the exact undo shape, and prune steps whose residue a stronger mechanism guarantees gone. Keep a negative test proving genuine errors still stay pending.
- Why: Delete-of-absent-is-an-error is the default for system tools; a retry loop that cannot recognize "already gone" wedges the feature until restart while reporting a hazard that no longer exists.

## [iw-037] Status "active" must check liveness state, not just presence of addresses

- Trigger: Reporting whether a subsystem (tunnel, session, listener) is actually serving.
- Pattern: Treating the presence of cached identifiers (addresses, ids, handles) as proof of activity, while the underlying backend has since logged out, expired, or died — status claims active for something unreachable.
- Do instead: Check the backend's own state field at the point of use and in status reporting, including on reuse paths that skip the creation-time check; on non-live state, tear down and report the error loudly.
- Why: Identifiers outlive the sessions that created them; only the backend state distinguishes "was once up" from "is up", and a false active claim defeats the operator's ability to notice the outage.

## [iw-042] Clearing at submit does not close a transition window — guard re-entry while it is in flight

- Trigger: A UI clears sensitive state when a context switch (profile, account, workspace) is submitted, and the switch request takes time to land.
- Pattern: The clear runs at submit and epoch-guards kill completions started before it, so the window looks closed. But controls that load the old context's data stay live during the flight: a load started after the clear captures the post-clear epoch, is served old-context data before the server applies the switch, and repopulates the cleared panels — saveable into the new context until the landing clear runs.
- Do instead: Hold an in-flight guard for the whole transition: a counter incremented at submit and decremented in a finally at every settle path (success, failure, auth error), checked at start and completion of every load/render/save that could surface old-context data. Same-context switches neither clear nor block; overlapping transitions stack on the counter. Harness it: hold the switch response, re-open during the window, assert nothing displays or is saveable, settle, assert normal operation resumes — including after a failed switch.
- Why: A point-in-time clear plus epoch guards only stops work started before the clear; work started after it, inside the transition window, is indistinguishable from legitimate new-context work unless the transition itself is a guarded state.

## [iw-049] Commit anti-replay state only after the packet fully validates

- Trigger: Implementing a replay window, deduplication cache, or association table for authenticated datagram protocols.
- Pattern: Recording the packet/session ID in the window as soon as it is parsed, before authentication and semantic checks pass. Forged packets then poison the window — burning IDs the legitimate sender will use, evicting real associations, or filling bounded tables with garbage that costs nothing to send.
- Do instead: Consult the window read-only first (cheap duplicate drop), then authenticate and validate everything — tag, type, timestamp window, echoed session identifiers, address shape — and only then commit the ID and create any per-session state. Unauthenticated input must allocate nothing persistent. Test that each malformed class creates no association and that a valid packet still succeeds afterward.
- Why: State created before authentication is an unauthenticated write primitive; ordering validation before commitment makes forgery free to drop and impossible to weaponize against the window.

## [iw-051] Wiring a producer for dormant state requires its invalidation half in the same change

- Trigger: A record/cache/table exists with shape and consumers implemented but no producer, so it is always empty in production; a change finally wires the producer.
- Pattern: The consumers were written against a reference or spec that also had failure invalidation and expiry, but those halves were never implemented because nothing could be recorded. The moment records exist, stale ones pin decisions indefinitely: the consumer trusts the record over live probes, the failure path updates nothing, and every escape hatch (hysteresis, drop thresholds, success-rate gates) was calibrated assuming records stay fresh.
- Do instead: When activating dormant state, implement the full lifecycle in the same change — producer, failure invalidation at every handler that can observe the failure, and a sanity bound on recorded values (refuse absurd measurements rather than storing them). Test the pinning sequence end to end: record, fail, next decision must not be pinned, re-record recovers.
- Why: Dormant state is safe only because it is empty; the producer is the change that makes staleness possible, so it owns the invalidation that keeps records honest.

## [iw-052] Register shared endpoints under the teardown lock with an identity check

- Trigger: Relay/session code where one path registers a peer endpoint into a trusted table and another path (degrade, destroy, rebind) clears the table and closes the socket, with registration happening after an unlocked lookup.
- Pattern: Lookup returns a live socket, teardown interleaves and clears registrations, then the first path registers its endpoint anyway — on a dead socket. The registration persists, and after a later rebind an unsolicited datagram from that endpoint is accepted as trusted. Each path looks correct in isolation; the hole is the interleave.
- Do instead: Perform the identity check and the registration atomically under the same lock teardown uses to clear state: register only if the socket you hold is still the current one and the session is not closed; otherwise count an error and skip both registration and send. Test the forgotten-endpoint rejection after a rebind via a different endpoint, so the old registration cannot be silently re-created by the test itself.
- Why: Trust tables must only gain entries for the generation that is still alive; checking identity outside the teardown lock checks a world that may already be gone.

## [iw-055] Closing the transport does not unblock a goroutine blocked on delivery

- Trigger: A per-connection pump goroutine that reads from a transport and delivers into a bounded inbox channel, where connections can be evicted/rotated/retired while the session lives on.
- Pattern: Retirement closes the raw transport, which unblocks the pump's read — but if the pump is instead blocked sending into a full inbox, its select waits only on inbox space and session end. Nothing in the retire path signals it, so each eviction under backpressure strands one goroutine plus its in-hand datagram, unbounded over time, invisible until session close. Tests with a draining reader never see it.
- Do instead: Give each connection its own done channel, closed synchronously on every ending path (evict, retire, rotate, session close/fail, ended-while-dialling, and as a backstop inside the close helpers), and select on it in the delivery send. Order the retired flag before the signal so a woken pump deterministically sees retirement and does not fail the session; a non-retired wake (write-error close) should still fail the session. Regression-test with the inbox filled and the reader stopped: evict, assert the pump exits, queued items drain in order, the in-hand item drops, and the session survives for the next target. Verify test sensitivity by disabling the signal.
- Why: A goroutine has two blocking points — reading and delivering — and teardown that only addresses one leaks under exactly the backpressure conditions eviction exists for.

## [iw-056] A timer handle written by the arming goroutine and read by its own callback is a data race

- Trigger: A response/idle timer stored in a struct field: one goroutine arms it (field = time.AfterFunc(...)), the callback runs a failure path that eventually stops the timer by reading the same field.
- Pattern: Reasoning "the callback only reads an atomic flag and calls fail, so no race" misses the transitive read: fail -> close -> stopTimer loads the timer field, racing the arming store with no happens-before edge. The race is real but intermittent — the callback usually fires long after arming — so -race tests pass for months while the field access is unsynchronized. A sibling implementation may genuinely be safe (callback never reaches the stop path, pump is sole caller, goroutine start after store) and its comment then gets copied to the unsafe one.
- Do instead: Store the timer in an atomic.Pointer (or guard with the existing mutex) whenever any path reachable from the callback can read the field; trace the callback's full call graph to the stop site before claiming safety, and write the comment from that trace, per implementation, not by analogy to a sibling. Check the fire-before-store window explicitly: if the callback can run before the store lands, the stop path sees nil but the timer already fired — safe only if nothing re-arms and the object is not yet exposed to other closers.
- Why: Timer callbacks are concurrent with their own arming by construction; the race hides in the transitive call graph, and copied safety comments propagate the wrong conclusion.

## [iw-104] Serializing edits is not enough if loads can install stale text

- Trigger: Read-modify-write operations are locked, but a switch/reload path reads and resolves outside the lock, then installs under it.
- Pattern: An edit completing during the unlocked resolution is overwritten in memory by the stale load; the next locked edit rebuilds from stale memory and clobbers the edit on disk — a full lost update despite every writer holding the lock.
- Do instead: Capture an edit generation before the unlocked read, re-verify generation and file content under the lock, retry bounded, then fall back to resolving under the lock. Apply the same check to included/secondary files the main fingerprint cannot see, and sync any file-only persist path into the loaded state in the same critical section.
- Why: The invariant is file and memory agreeing; locking writers does not stop a stale reader from becoming the next writer's base.

## [iw-106] A frozen event API usually means missing emitters, not a broken watcher

- Trigger: A watch/subscribe API returns empty for most event types while underlying records exist.
- Pattern: The subscription machinery is correct but almost nothing emits; adding emitters naively creates feedback (script output logs, log event fires scripts) and unbounded in-window collection.
- Do instead: Emit centrally at the record-keeping layer so every consumer benefits, omit credential-bearing fields from payloads, suppress stream types from script triggers, bound collection with truncation reporting, and end the window on context cancellation. Document types that remain sourceless instead of synthesizing them.
- Why: Fix the source, and treat the new event volume as a resource and feedback problem from the start.

## [iw-109] A second event source for the same signal needs exactly-once ownership

- Trigger: Adding a central watcher/fan-out for a signal that existing per-instance watchers already deliver.
- Pattern: Both sources fire for one real change; downstream coalescing only merges while a signal is still pending, so the second becomes a spurious fresh attempt (stats inflate, duplicate events). Removing the old watcher breaks the cases only it covers (e.g. route changes the central source excludes). A watcher dying with a burst queued can also drop the signal to zero if the fan-out already skipped it.
- Do instead: Give each instance an explicit ownership flag (self-watching or centrally signalled), set before start and cleared on start failure, loop death, and close; central fan-out skips owned instances and counts them so totals keep their meaning; watcher death fires any pending burst exactly once (including the burst queued while the loop was outside its select) before ownership returns to central. Test with both sources armed and a promptly draining consumer so duplicates count twice.
- Why: Exactly-once is a property of the pair of sources; neither source alone can guarantee it, and dedup windows fail when the two debounces land arbitrarily far apart.

## [iw-110] Overflow errors from event sockets are data, not death

- Trigger: Multicast/event socket readers (netlink, fanotify, kqueue-style sources) with in-band error message handling.
- Pattern: Receive-buffer overflow is reported as an error return from recv, not as the in-band error message the code handles, so exactly during a heavy burst the reader logs once and exits — the source is dead until restart, silently degrading to manual-only. A zero-length read treated as "no change" busy-loops the same way.
- Do instead: Treat the overflow errno as a change signal and keep reading (optionally enlarge the receive buffer; do not suppress the error if it is your only overflow notice), and treat zero-length reads as terminal. Test with a stub returning the overflow error and a socketpair peer-close, not only synthetic in-band datagrams.
- Why: The failure mode arrives precisely when the signal matters most, and in-band handling gives false confidence it is covered.

## [iw-133] Deadline-boundary waits need deterministic priority, not a bare select

- Trigger: Waiting on a ready signal, a connection-death signal, caller context, and an internal deadline in one select.
- Pattern: When the ready signal already arrived and the internal deadline expires during slow success, both cases are ready and select picks randomly, producing coin-flip spurious timeouts; symmetric races misname caller cancellation or hand out dead connections.
- Do instead: Define an explicit priority (caller context, then connection death, then ready, then internal timeout), implement it with non-blocking priority checks before the wait and re-checks in each branch, and pin every combination with looped tests, mutation-checking that deleting a priority check fails a test.
- Why: Boundary behaviour that depends on select scheduling is a latent flake with a security/error-naming cost.

## [iw-138] Publish the guard signal atomically with the apply it guards

- Trigger: A freshness/supersede guard reads a cache or flag to decide whether applying a slow result is still safe.
- Pattern: The guard runs under a lock, but the store that publishes a newer result happens after the lock is released, or some store paths take no lock, or the guard itself reads the signal in two separate lock acquisitions.
- Do instead: Make check-and-publish one critical section: store inside the same lock on success, route every store path (including on-demand and disabled/inactive paths) through that lock, and collapse multi-read guard checks into one locked method. Pin with a deterministic interleaving test that holds the publish open.
- Why: A guard whose signal can change between check and apply does not close the race it names; it only narrows the window.

## [iw-140] Capture a multi-part read in one lock acquisition

- Trigger: A listing or classification reads several sections/records that must describe one generation of shared state.
- Pattern: Each part is fetched with its own accessor call, so a concurrent switch or update tears the result across generations.
- Do instead: Add one snapshot accessor that copies all parts under a single lock acquisition, route every multi-part reader through it, and document which fields are deliberately live reads instead. Pin with a concurrent-switch test.
- Why: Individually thread-safe accessors do not compose into a consistent read; consistency is a property of the capture, not of each call.

## [iw-161] A generation gate needs the caller's token, not the current generation at install time

- Trigger: A restartable component (scheduler, watcher, subscription) where workers/loops from a previous Start generation can still call into shared state after Stop+Start, and the entry point gates only on a running flag.
- Pattern: The entry point stamps work with whatever generation is current when it acquires the lock, so a descheduled old-generation caller installs its work under the new generation and stale work executes once after restart — even when the queued-work abort path was already fixed. The invariant "work racing Stop is dropped" looks implemented and is not.
- Do instead: Thread the generation token through every production call site (loops pass the done channel they were started with; event closures capture the generation at subscribe time) and require token equality with the current generation under the same lock hold that installs the work. Pin with a test that fires using a dead token after restart and asserts no run and no record. If a current-generation convenience wrapper exists for tests, production callers must not use it.
- Why: A gate that reads current state validates the present, not the caller; only a caller-carried token distinguishes stale work from fresh work.

## [iw-162] Memoize resolution per decision, and let the memo die with the decision

- Trigger: A rule/policy evaluation that consults an expensive resolver (DNS, directory, metadata) from many rules in one decision, where each rule resolves independently.
- Pattern: During a resolver outage every rule pays a full timeout serially, so one decision costs rules-times-timeout; adding a process-wide cache instead trades that for stale answers across decisions and invalidation bugs.
- Do instead: Put the memo on the decision's own context copy, share success, empty, and failure answers across all rules and sub-rules in that one decision, return copies so caller mutation cannot poison later rules, and discard the memo with the call so the next decision resolves afresh.
- Why: The decision is the consistency unit; caching inside it bounds worst-case latency without inventing a cache-coherence problem.

## [iw-187] Build generation-keyed caches outside the lock; serve lagging callers the newer build

- Trigger: A generation-keyed cache compiles/builds its value on first fetch while holding the cache lock, so one slow build serializes every caller and a configuration switch queues behind it.
- Pattern: Moving the build outside the lock naively lets a stale generation finish late and overwrite a newer stored value, lets each concurrent miss rebuild, and lets a caller that captured the old generation rebuild stale state after the switch.
- Do instead: Singleflight per generation with an identity-checked flight pointer; publish only if the capture bracket still holds and the stored generation is older; a caller whose generation is behind a stored or in-flight newer build is served that newer build instead of rebuilding; a panicking leader clears its marker and closes the flight so exactly one waiter retries.
- Why: Builds bounded by generations, not arrivals, keep the lock-free path from becoming a rebuild storm or a stale-overwrite channel.

## [iw-194] Pair decisions with same-generation entries; rank session opens by generation and sequence

- Trigger: A request path reads configuration state, decides a route/policy, then resolves the named entry, while configuration can switch concurrently; sessions are cached by policy name.
- Pattern: Decision from the new configuration pairs with the same-named entry from the old one (dialing the superseded server under the new rule), and a name-keyed session resurrects old parameters after a switch; a slow old-parameter open completing late evicts the current session.
- Do instead: Capture one generation as a unit (version-bracketed snapshot with atomic fallback) and decide+resolve from it; key sessions by name plus a parameter fingerprint (never raw credentials); rank opens by (generation, monotonic sequence) so a superseded open discards itself instead of evicting.
- Why: Names are reused across generations; identity must include the generation and the parameters, not the label.

## [iw-197] Shared registries need generation rank plus tombstones on every mutator

- Trigger: A registry keyed by name holds live objects (nodes, sessions, pools) created from configuration that can be reloaded, replaced, or removed.
- Pattern: Ranking only the dial/create path leaves listen, drop, and status paths unranked: a stale actor executing after a reload closes the current object and resurrects the superseded credential, and a removed entry with no successor stays alive indefinitely because nothing records that it was dropped.
- Do instead: Thread the deciding generation into every mutator, fail closed when a stale rank meets a newer object, and tombstone removals at the dropping generation (bounded, lowest-generation eviction) so removed entries cannot be re-created by stale work.
- Why: Replacement ordering is only as strong as the least-ranked path that can mutate the registry.
