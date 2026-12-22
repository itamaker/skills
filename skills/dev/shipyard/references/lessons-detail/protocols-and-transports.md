# Implementation-worker lessons detail: Protocols and transports

Open before changing framing, handshake phases, reply parsing, stream serving, or refusal/close behaviour. These lessons keep their original wording and ids;
the core file is [implementation-worker.md](../lessons/implementation-worker.md).

## [iw-057] Offering a stronger default algorithm without its handshake mitigation is a downgrade

- Trigger: Adding a modern preferred cipher/protocol mode to a negotiated handshake (new AEAD cipher, new transport security mode) where the spec pairs it with a truncation/downgrade mitigation that must be signalled to take effect.
- Pattern: The new algorithm is implemented correctly in isolation and offered first, but the mitigation signal is left for later because the old default "worked without it". The old mode's integrity construction incidentally detected prefix truncation; the new mode's per-message independence removes that detection, so the upgrade silently opens a truncation hole against peers that would have enabled the mitigation if asked.
- Do instead: When adding a preferred algorithm, read its spec's security-considerations/mitigation section as part of the lane scope: signal support, enforce it when the peer agrees (including retroactively for messages seen before agreement was known), and test the injection-plus-deletion shape, not just round-trip and tamper. If the mitigation cannot ship in the same lane, do not offer the new algorithm first.
- Why: Negotiation preference is a security posture change, not a feature flag; correctness of the primitive does not imply the handshake around it stayed as strong.

## [iw-061] Negotiation offer, selection, and verification must bind to the same algorithm name

- Trigger: Adding algorithm variants to a negotiated handshake (signature hashes, cipher modes) where one key/format name covers several algorithm names.
- Pattern: Three places drift independently: the offer list omits the new variants (modern peers fail negotiation), selection picks by a different rule than the offer order, and verification guesses the variant from context — a default branch that assumes the common hash accepts unknown algorithm names and lets a peer negotiate strong but sign weak.
- Do instead: One shared ordered list drives both offer and selection; verification takes the negotiated name explicitly and rejects any signature whose stated algorithm differs or is unknown; keep the legacy variant last if compatibility requires it, so preference order is the downgrade defence. Test negotiate-strong/sign-weak with cryptographically valid weak signatures — they must fail on binding, not on math.
- Why: Negotiation is only as strong as the binding between what was agreed and what is checked; unbound verification turns preference into decoration.

## [iw-063] A partial-write error on a framed stream desyncs it; close the session

- Trigger: Writing length-prefixed frames over a stream where a write can fail after some bytes landed (deadline, reset, short write).
- Pattern: The write path returns the error but leaves the session open; the peer now parses the next frame starting mid-payload, so every subsequent frame is garbage until the reader hits a terminal error and evicts the session. It self-heals eventually, which is why it survives review, but the window produces corrupt-looking traffic and misleading peer-side errors.
- Do instead: Any write error after the first byte of a frame closes the session (or marks it terminally failed) before returning; only errors provably before any byte landed may keep the session. Pin with a fault-injecting conn that fails mid-frame and assert the next write/read fails terminally instead of emitting a desynced frame.
- Why: Framing state lives in byte offsets; once an offset is uncertain, the stream is unrecoverable and pretending otherwise exports the corruption to the peer.

## [iw-098] Handshake deadlines must be absolute, not per-phase

- Trigger: A multi-phase inbound handshake (greeting, auth, request) where each read/write phase sets its own timeout.
- Pattern: A slow-trickle peer resets the clock at every phase boundary, holding the connection (and its goroutine/buffers) for phases × timeout; each phase looks bounded in isolation.
- Do instead: Set one absolute deadline at handler entry covering all phases including reply writes, never re-arm it, and clear it exactly once when the handshake completes so established sessions are never cut. Pin with a trickle test: consume most of the deadline, complete one phase, stall the next, and assert close by the original deadline — a per-phase reset closes measurably later.
- Why: The resource being bounded is total pre-auth occupancy; only an absolute deadline bounds it.

## [iw-100] Truncated answers need a same-question retry on the reliable transport

- Trigger: A UDP request/response protocol with a truncation signal (DNS TC bit, size-capped replies) where the client serves whatever arrived.
- Pattern: Truncated answers are silently treated as complete: missing records, wrong negative conclusions, and failures that look like the server's fault. Retrying naively can also double-apply or accept a mismatched reply.
- Do instead: On the truncation signal, re-issue the identical question over the reliable transport (TCP), validate the reply against the original question/transaction, and only then serve it; bound the retry (one attempt, same deadline budget) and name the failure if it also fails.
- Why: Truncation is the protocol telling you the answer is incomplete; serving it anyway converts a designed fallback into silent data loss.

## [iw-118] One absolute deadline per handshake, cleared in both directions

- Trigger: Multi-phase handshakes (greeting, auth, connect, channel-open) where each read arms its own timeout.
- Pattern: Per-read timers let a trickling peer hold the handshake indefinitely by sending one byte per interval; write-side expiry surfaces as an unnamed generic error; clearing only the read deadline leaves the established stream to die at the handshake instant.
- Do instead: Arm one deadline for the whole handshake before the first phase, map write expiry to the same named timeout as read expiry, and clear both directions on every established path. Pin with phase-spanning trickle tests and established-stream idle-past-deadline tests for each protocol leg.
- Why: A handshake bound is a total budget, not a per-read courtesy; progress must not buy more time.

## [iw-126] Seal at one choke point, report the handshake error not the teardown

- Trigger: Adding an encryption layer over a multi-mode transport where setup runs concurrently with upload/download plumbing.
- Pattern: Per-mode sealing branches leave one mode or header placement plaintext; on handshake failure, cleanup races produce cancellation/closed-pipe errors that mask the real cause, and wrapped URL errors leak session identifiers into connect errors.
- Do instead: Run the handshake at a single choke point before any header byte, carry sealed bytes opaquely through every mode, validate before sending, and sanitize the reportable error: drop teardown cancellation, strip URL wrappers to the inner cause, prefer a genuine early transport failure over the closed-pipe it caused. Prove sealing on raw bytes as received by the peer, not by round-tripping own code.
- Why: Plaintext fallback and error masking are both silent; only wire-level assertions and error-shape tests catch them.

## [iw-163] Serving a stream incrementally changes failure semantics; state them

- Trigger: Replacing a reassembling framed reader (read whole message, then deliver) with a streaming state machine that serves payload pieces into the caller buffer as they arrive.
- Pattern: The refactor is treated as pure allocation/latency work, but three semantics silently change: a prefix already served stays served when a later fragment fails (the old reader discarded the whole message), a deadline expiry mid-frame can leave the stream resumable instead of poisoned, and error sealing must cover the partially served state.
- Do instead: Decide each changed semantic deliberately, document it at the type, and pin with tests: prefix-served-then-error, deadline expiry at each frame phase followed by successful resume, interleaved control frames, and first-error sealing. Keep declared-length caps as validation only; retained state stays scalars plus fixed arrays.
- Why: Callers observe partial delivery; an undocumented semantic change in a "performance" refactor is a behaviour break waiting for its first incident.

## [iw-178] Audit every branch consuming a buffered reader's leftover bytes

- Trigger: A buffered reader extracts leftover/pipelined bytes past a parsed head, and multiple branches (tunnel, intercept, replay) consume the connection afterwards.
- Pattern: One branch replays the leftover correctly while another tunnels the raw connection and silently discards the extracted bytes; well-behaved peers wait for the reply before sending, so the loss only hits peers that pipeline.
- Do instead: Give the leftover a single ownership contract every branch honours (prefix-replay wrapper inside accounting), and pin it with a peer that pipelines the next flight in the same write as the head, plus the split-write form.
- Why: Bytes already read from the socket exist only in the buffer; any branch that forgets them corrupts the stream for exactly the peers that pipeline.

## [iw-198] Refusal replies need a lingering close, not just a single write

- Trigger: A server writes a refusal/error reply then closes, while the client may have pipelined bytes the server never read.
- Pattern: Closing a socket with unread received bytes makes the kernel send RST instead of FIN, which can discard the reply in the client's receive buffer; making the reply a single write does not fix the close.
- Do instead: Write once under a deadline, half-close so FIN queues behind the reply, then drain pipelined bytes under byte and time bounds before the final close; guard deadline-setter errors with a timer-close so wrapped conns cannot pin the handler.
- Why: The reply's deliverability is decided by close ordering, not write atomicity.

## [iw-203] Judge SSRF targets by the connected IP, not the requested spelling

- Trigger: Untrusted code (scripts, plugins, user-supplied URLs) can make outbound HTTP requests, and loopback/link-local/metadata targets must be refused.
- Pattern: Validating the URL hostname spelling alone is an unbounded enumeration: inet_aton forms, mapped/compatible IPv6, trailing dots, zones, ideographic dots, and DNS rebinding each bypass a spelling list, and check-then-resolve leaves a TOCTOU window between the judged answer and the dialed address.
- Do instead: Layer it — validate the request host and every redirect hop for early, named refusal, but make the boundary the dial itself: a dial control hook judges the concrete IP being connected, and strict resolver answers containing any blocked address fail whole. Then audit the seams where the spelling check is the only check (host-supplied dialers/transports) separately, and document deliberately-reachable ranges (private LAN) and residuals instead of claiming total closure.
- Why: The connected IP is the one representation the attacker cannot respell; everything upstream is defense in depth.
