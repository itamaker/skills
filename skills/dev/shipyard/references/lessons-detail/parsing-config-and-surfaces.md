# Implementation-worker lessons detail: Parsing, config, and surface semantics

Open before writing a parser, validator, config loader/editor, canonicalisation, or completion/diagnostic surface. These lessons keep their original wording and ids;
the core file is [implementation-worker.md](../lessons/implementation-worker.md).

## [iw-007] Return the same shape on every path, including error paths

- Trigger: An operation returns a structured result with named fields.
- Pattern: Success paths include a field that error paths omit, so consumers must branch on whether the field is present.
- Do instead: Return the same fields on every path, empty when there is nothing to report.
- Why: A consumer that assumes the field exists breaks on the error path, and the break surfaces far from the omission.

## [iw-021] Log or count malformed input rows instead of silently dropping them

- Trigger: A parser reads rows from an external source.
- Pattern: Silently skipping rows that fail to parse, so a bad line vanishes without a trace.
- Do instead: Log or count every malformed row, so a bad input line is visible in the output or metrics instead of disappearing.
- Why: A silently dropped row is indistinguishable from a row that never existed, and the data loss is discovered only when someone notices the count is short.

## [iw-026] In a streaming parser, an incomplete framing unit stays buffered — never empty the pending buffer to break out of a drain loop

- Trigger: A drain loop that must wait for more bytes in the middle of a framing unit (a size line, a CRLF, a trailer line split across reads).
- Pattern: Emptying the pending buffer (`pending = pending[:0]`) to exit the loop, or a bare `break` inside a `switch` (which breaks only the switch, not the loop).
- Do instead: Use a labeled break (`break drain`) and leave the partial bytes in pending for the next read to complete.
- Why: Emptying the buffer silently drops the first half of the unit — data loss that only shows up under the specific read chunking that splits it, so tests with small fixtures pass and production-size streams corrupt.

## [iw-039] Moving controls into a scroll container can clip focus rings — budget ring extent as padding

- Trigger: Restructuring navigation or layout so interactive elements move into (or a wrapper becomes) an overflow scroll container, especially at narrow breakpoints.
- Pattern: The moved elements render correctly and pass structural checks, but the keyboard focus ring (outline width + outline offset beyond the element box) is clipped by the scroll container's padding box on the sides where the wrapper has no padding — an accessibility regression invisible in screenshots and DOM assertions.
- Do instead: When creating or repurposing a scroll container, give it padding at least equal to the focus ring's total extent (outline + offset) on every side, and add a harness assertion for that clearance plus a no-display-none reachability check for the moved control at every breakpoint.
- Why: Overflow clipping applies to outlines, not just content; the previous container's incidental padding often masked this, and the regression only shows for keyboard users at the affected breakpoint.

## [iw-050] Normalize mapped addresses per leg, not globally: identity lives in the form

- Trigger: Dual-stack relay/proxy code that resolves a target once and reuses the normalized form for socket choice, reply encoding, and session keys.
- Pattern: Collapsing an IPv4-mapped IPv6 address (the IPv4-mapped form of a loopback alias) to a canonical form early — to dotted quad everywhere, or to `::1` for any loopback — destroys distinctions the legs depend on: distinct loopback aliases merge into one endpoint, replies leave on the wrong family socket, and session keys stop matching the peer's own address string.
- Do instead: Decide normalization at each leg with the leg's own rule: target resolution keeps mapped loopback on the IPv4 leg with its exact alias; reply encoding stays faithful to the sender form actually observed; session keys use the same string form the peer address produces. Test the mapped form end to end, not only at the resolver.
- Why: In dual-stack code an address's form is part of its identity; a single global canonicalization silently rewrites routing and reply semantics that each leg had right on its own.

## [iw-059] A delimiter that can appear inside a literal needs literal-aware scanning

- Trigger: Parsing a compound value (range, list, pair) by scanning for a separator character that also occurs inside one side's literal forms (exponent sign in numbers, hex digits, escaped/quoted text).
- Pattern: First-separator scan works for plain forms; fixing the exponent case by exempting separator-after-e then breaks hex literals ending in e; each fix regresses the adjacent literal form because the scan has no model of what a literal is.
- Do instead: Enumerate every literal form the value parser accepts (decimal, exponent, radix-prefixed, signed, spaced, quoted/escaped) before writing the scan; make the exemption conditional on the prefix actually being the form that needs it; pin a test matrix crossing every literal form on both sides of the separator, and keep matcher/linter on the same parser so they cannot disagree.
- Why: Separator ambiguity is a grammar problem, not a string problem; one-form-at-a-time fixes cycle.

## [iw-062] Completion surfaces must not offer what nothing reads

- Trigger: Editor completion, config generators, or importers list sections/keys/types from a hand-maintained table while the parser's accepted set evolves elsewhere.
- Pattern: The table keeps offering a dead entry (a section no reader consumes, a key silently ignored); users write it, nothing happens, and diagnostics stay silent because the name is "known" to the completion table. The mirror drift also occurs: live entries missing from completion.
- Do instead: Derive every offered set from the same source the parser/validator uses, and make diagnostics name offered-but-unread entries with the same wording as import validation. When an entry is found dead, remove it from completion and add it to the named-unsupported set in the same change; pin exact sets in tests so additions force a conscious update.
- Why: A completion list is a compatibility promise; offering dead names manufactures silent failures.

## [iw-064] Hardening stricter than the spec is a product decision; document the tradeoff and the residual

- Trigger: A security fix tightens acceptance beyond what the governing spec mandates (pinning a client endpoint where the spec only requires address-family checks, rejecting forms the spec tolerates).
- Pattern: The stricter rule stops the attack but also drops some legitimate clients the spec would accept; if that cost is only in the commit message, the next maintainer either loosens it as a "bug" (reopening the hole) or fields breakage reports with no record that the tradeoff was chosen. The residual attack the rule cannot stop also goes unrecorded, so the fix reads as complete.
- Do instead: State three things where the code lives: what the spec requires, what extra strictness was chosen and which legitimate behaviour it sacrifices, and what residual remains inherent to the protocol. Cover the sacrificed behaviour with a test that asserts the drop, so loosening it is a deliberate test change.
- Why: Beyond-spec strictness is policy, not correctness; unrecorded policy gets reversed by accident and its limits get rediscovered by attackers first.

## [iw-066] Set-but-empty is an effective value; key warnings and defaults on the set flag

- Trigger: Config options where presence alone changes behaviour (suppressing a default list, selecting a mode) even when the parsed value is empty, plus diagnostics that warn about dead/ineffective options.
- Pattern: Effectiveness is judged by the parsed value (non-empty list, true boolean), so `key=` is classified inert and draws no warning, while the dial/runtime path keys on presence and silently drops the default the empty value suppressed — the exact silent-failure class the warning exists to name, and inconsistent within the same change.
- Do instead: Parse options into (value, set) and drive both runtime defaults and dead-option warnings from the same set flag; audit every option for presence-semantics before classifying it inert, and pin empty/blank/absent as three distinct test cases with explicit expected counts.
- Why: Presence is part of the value; judging by parsed content alone misclassifies the one case users write by accident.

## [iw-075] A parity pin on a mis-encoding is a wrong-host bug with a test blessing it

- Trigger: A shared encoder/parser whose output diverges from the wire spec for some input class, defended as parity with a predecessor implementation, while newer sibling code paths already wrote correct versions and documented avoiding the shared helper.
- Pattern: The parity test pins the wrong bytes, so the bug looks intentional; each new path routes around the helper instead of fixing it, until the oldest paths silently deliver to a different destination than the newest ones for the same input.
- Do instead: When sibling paths document avoiding a shared helper because it mis-encodes, treat that as the bug report: fix the helper to spec, fail closed on unencodable input before any bytes are written, replace parity pins with spec vectors, and sweep the now-false rationale comments in the siblings. Security/correctness divergence from a predecessor needs no compatibility permission.
- Why: Parity with a bug is not compatibility; inconsistent destinations for identical input are worse than either behaviour alone.

## [iw-078] A hand-written fold table cannot satisfy a normalization threat model; generate it from the reference mapping

- Trigger: A classifier that must catch every spelling a downstream normalizer (IDNA nameprep, NFKC, case folding) maps into a dangerous alphabet, implemented as a hand-picked table of compatibility characters.
- Pattern: Each review round finds another omitted category (superscripts, then mathematical letters, circled numbers, sign variants); the table is complete against the examples remembered, never against the mapping invoked in its own doc comment.
- Do instead: Generate the table by exhaustively scanning the reference mapping over all codepoints, embed it with its derivation (mapping, alphabet, date, entry counts), pin the counts in a test, and have the reviewer re-run the scan and diff. Keep hand cases only where the mapping genuinely does not apply, justified in a comment.
- Why: Completeness against a defined mapping is decidable by scan; hand enumeration converges one bypass category per review round.

## [iw-097] Duplicate definitions need one winner rule applied at every lookup site

- Trigger: Config allows the same name to be defined twice (groups, policies, sections), and different code paths resolve it differently (first-wins in one, last-wins in another, enumeration shows both).
- Pattern: Each site looks locally reasonable, but behaviour depends on which surface the user touches; fixing one lookup leaves six others disagreeing, and the duplicate itself is never surfaced.
- Do instead: Pick one winner rule, grep every lookup/enumeration site for the name, align them all in one lane, and warn on the duplicate definition at load/check time. Add a test per site that would fail under the opposite rule.
- Why: Consistency of name resolution is a cross-site invariant; partial alignment is a latent behaviour split.

## [iw-119] A warning scan must mirror the parser's skip and entry semantics

- Trigger: Adding a lint/validation scan over a config format that names malformed lines the parser tolerates.
- Pattern: The scan re-derives line classification and drifts from the parser: directive lines the parser skips get named malformed, bracket-prefixed entry names that parse live get named bad headers, and a problem reported by both resolver and scan is named twice on combined paths.
- Do instead: Derive skip rules and entry shapes from the parser's own semantics (same prefixes, same section kinds), probe live-parse shapes that look malformed, and make combined warning lists exactly-once by count-aware dedupe at every combine site, with resolver-level tests.
- Why: Spurious warnings train users to ignore the real ones; accuracy is the feature.

## [iw-127] A bounded parser must not return a partial spelling as success

- Trigger: A name/record parser with a step guard against pointer loops or chains, whose result feeds a trust or identity comparison.
- Pattern: Pointer steps charge no length, so the length bound never trips; guard exhaustion or past-end reads return the gathered prefix with nil error, and a prefix plus a loop spells exactly the trusted name while the true name is longer or unterminated.
- Do instead: Succeed only on the explicit terminator; guard exhaustion, past-end, clamped fields, and truncated pointers are errors. Bound container fields (declared length) by an inline-fit check before reading, so borrowed bytes past the container can neither spell a value nor fail the whole message. Test prefix-plus-loop, over-guard chains, and jumped-to unterminated fragments.
- Why: A partial parse that compares equal to a trusted value is a forgery primitive, even when direct spoofing exists; the stated invariant must hold for every malformed shape.

## [iw-132] An exemption predicate must match the canonical form exactly, not merely parse

- Trigger: Validating untrusted names/addresses with an exemption for literals, implemented as "strip decoration, then parse".
- Pattern: Parsers accept far more than the canonical form (zone IDs with spaces or newlines, junk brackets, expanded spellings), so exempted inputs skip validation, reach unquoted echoes, and may encode to an empty/nil message that downstream sends unchecked.
- Do instead: Exempt only exact canonical spellings (bare, one trailing dot, bracketed), refuse literal-shaped non-canonical input by name before cache/transport, and guard every encode result before sending, including retry re-encodes.
- Why: "It parses" is a property of the parser's leniency, not of the input's safety.

## [iw-134] Never offer what your own validator would refuse, and count the encoded form

- Trigger: Forwarding user-supplied negotiation headers/options while the response validator enforces an implemented-only set, or capping a request head that includes encoded payloads.
- Pattern: The client offers an option it cannot honour, the peer legitimately selects it, and the client then refuses with a false "not offered" error; separately, counting a payload's raw budget instead of its encoded length lets the written head exceed the stated cap.
- Do instead: Refuse unimplemented options by name in pre-flight validation (case-insensitive, before any connection), and account caps using the exact encoded length the writer emits, with a discriminating test where raw-vs-encoded counting changes the verdict.
- Why: Offer/accept asymmetry turns a configuration mistake into a misleading interop failure, and caps must bound bytes on the wire, not bytes in memory.

## [iw-135] Validate profile-controlled head fields at parse and at the pre-dial choke point

- Trigger: Configuration values (host, URI, path) interpolated verbatim into a hand-built protocol request head.
- Pattern: No layer validates, so CR/LF in a subscription-controlled value becomes header injection toward the front server, a space splits the request line, and the head is unbounded; validating only at parse misses entries constructed by other paths.
- Do instead: One shared validator (byte grammar, named refusals, head cap with fixed-overhead accounting, errors never echoing the value) enforced at parse for early surfacing and again at the construction choke point before dialing, with zero-dial proof in tests. Preserve legitimate shapes explicitly (host:port, IP literals, query, percent escapes, non-ASCII bytes) and document where strict response validation is deliberately not applied and why it still fails closed.
- Why: Hand-built heads bypass every HTTP library safeguard; the choke point is the only place all construction paths share.

## [iw-139] Judged key and defined key must derive identically in merge/dedupe

- Trigger: Linearizing a merge/dedupe scan that judges candidate lines against a defined-key set built from existing lines.
- Pattern: The set is populated with the candidate's judging key, while the original rescan derived defined keys through a different normalization (for example a trim that strips characters the judging trim leaves), so edge-prefixed lines diverge.
- Do instead: Populate the set exactly as the original derived defined keys from accepted/existing lines, even when that differs from the judging key, and put normalization-edge lines carrying the separator into the differential pool.
- Why: Equivalence lives in the derivation details; a set keyed by the wrong form passes ordinary pools and fails only on the edge the two trims treat differently.

## [iw-179] An advertised peer limit read and discarded is a latent interop bug

- Trigger: A protocol handshake carries a peer-advertised limit (maximum packet, window, frame size) that the implementation parses but does not store.
- Pattern: Writes chunk at the local limit only, exceeding what stricter peers accept; degenerate advertisements (zero, tiny) have no defined policy, and clamping up past the peer's stated limit violates the negotiation.
- Do instead: Store the advertised limit, cap by min(local, peer), and decide the degenerate-value policy explicitly — refuse below a documented floor rather than clamp up. Pin chunking at a small advertised value and the floor boundary.
- Why: Negotiation fields exist because peers differ; ignoring one works only against peers as permissive as the test fixture.

## [iw-180] Validate reply envelopes and closed-set length discriminators

- Trigger: A client parses a peer reply whose tail length is determined by a discriminator field (address type, frame kind) after an outcome byte.
- Pattern: Only the outcome is checked; an unknown discriminator defaults to a zero-length tail, so the peer's remaining bytes are delivered as application payload — stream desync and byte injection by a confused or malicious peer.
- Do instead: Validate the envelope (version, reserved fields) before the outcome byte, and treat every length-determining discriminator as a closed set: unknown values refuse by name, never default. Mirror any stricter sibling parser in the same package, and assert non-delivery/non-echo of peer bytes in tests.
- Why: A length the parser cannot determine is not zero; defaulting it hands stream framing to the peer.

## [iw-181] Keep the downstream guard on a parser-guaranteed invariant

- Trigger: A parser guarantees an invariant (index within range, count within bounds) that downstream code relies on for a slice index or allocation size.
- Pattern: The downstream check is removed as redundant, leaving the only panic surface in the path resting entirely on the parser; a later parser change or a direct internal caller turns it into a crash in a shared goroutine.
- Do instead: Keep the downstream guard if it is the only panic surface — it is cheap insurance against parser changes, placed before any state is created so rejection is side-effect-free. Mutation-check the pin by removing the guard and feeding the downstream entry an invariant-violating input directly; the test must panic without the guard and pass with it.
- Why: Invariants enforced in two places survive refactors of either; a guard whose removal no test notices is decoration.

## [iw-183] Status fields from two message phases must not be merged per-field

- Trigger: A protocol carries status in both initial headers and trailers (or head and tail), and the reader falls back per-field from one source to the other.
- Pattern: A benign status sent early pairs with a later error or message from the other phase, masking a reset/failure as clean completion, or attributing one phase's message to the other's status.
- Do instead: Take the verdict from exactly one source per phase: validate the early source only for the early-termination shape, and the final source alone for stream completion. Pin with a peer that sends a benign early status then resets.
- Why: Per-field fallback fabricates a status message no peer ever sent, and the fabricated combination is exactly the one that hides failures.

## [iw-184] A silent fallback rewrite is worse than a refusal

- Trigger: A request-target/path parser has a fallback branch claimed unreachable (default root, default host) when parsing fails.
- Pattern: Malformed inputs (bad escapes, embedded tabs) reach the fallback and are silently rewritten to a different valid request instead of refused — a regression from any prior strict behaviour and a parser-differential surface.
- Do instead: Make every parse failure a generic non-echoing refusal; grep the resolver for remaining default-value branches and justify each as intentional canonicalisation, not error recovery. Test the malformed shapes at unit and wire level asserting refusal and zero downstream dials.
- Why: Rewriting a request the peer did not send serves the wrong resource under the right authority; refusing costs one error response.

## [iw-186] Canonicalised output must itself be valid in the target grammar

- Trigger: Code canonicalises a peer-supplied value (host, authority, identifier) for matching and forwarding.
- Pattern: Canonical form uses an internal/raw spelling (bare separator, unescaped zone) that is invalid in the wire grammar, so forwarding rewrites a correct input into a malformed one and downstream parsers diverge.
- Do instead: Emit the canonical value in the strictest consumer's spelling (percent-encoded separators where the grammar requires), audit every caller feeding the shared helper for double-encoding, and pin the canonical expectation on every surface that emits it.
- Why: Canonicalisation is a rewrite; a rewrite into invalid syntax is a new bug wearing a normalisation label.

## [iw-188] Ambiguous alias spellings: refuse at entry, read as the value in matching, one shared fold

- Trigger: A peer-supplied name has alias spellings that some downstream parsers read as a different value than the literal text (numeric address aliases, compatibility-folded forms).
- Pattern: Accepting the alias at entry lets matching see a name while dialing/forwarding reaches the aliased value, bypassing value-based rules; refusing everywhere breaks surfaces that legitimately receive the alias from a trusted descriptor.
- Do instead: Refuse alias spellings by name at untrusted entry surfaces (without echoing the spelling), read them as their canonical value in the matcher for trusted arrivals, and share one exact fold/classification function between the refusal check and the matcher so exotic spellings cannot classify differently in the two places.
- Why: Two classifications of the same spelling will drift; the gap between them is exactly where the bypass lives.

## [iw-189] Edit the raw source, never the expanded view

- Trigger: A document/config is loaded through expansion (includes, applied overlays/modules, template rendering) and an edit operation rebuilds the file from the in-memory expanded text.
- Pattern: The first unrelated edit silently bakes expanded content into the file, destroys the directives, persists remote content to disk, and makes later source edits stop applying; export of the expanded view leaks the same way.
- Do instead: Edit against the raw on-disk text, refuse by name sections/keys that exist only via expansion, reload through expansion with overlays re-applied in memory only, and refuse export when only expanded text is available.
- Why: The expanded view is a derived artifact; writing it back destroys the source of truth it was derived from.

## [iw-190] Derived-text reloads must preserve the provenance marker

- Trigger: Merged/derived state is detected by comparing a recorded provenance hash against the live text, and several paths reload by reparsing the live text (reload endpoints, toggle persist, overlay apply/revert).
- Pattern: Each reparse reload resets the recorded hash to the live text's hash, erasing the derived marker; detection then reads derived text as original and edit/export guards open. Resolver loads that never record the raw hash have the same hole from the start.
- Do instead: Capture-and-restore the provenance hash around every derived-text load, record the raw/formula hash at every resolver load, and grep every load call site to prove each either preserves or records correctly.
- Why: A detection marker that routine operations reset is not a guard; it is a false sense of one.

## [iw-196] Fingerprint config entries in exact token order; floor exemptions past credential slots

- Trigger: Deciding whether same-named config entries across reloads are materially identical (state carry-over, cache identity) by hashing their parsed form.
- Pattern: Extracting key=value tokens into a sorted options map before hashing erases token position, but readers consume credentials positionally, so entries with a credential and an option swapped collide and state carries onto a different credential. A trailing display-metadata exemption has the same hole when the exempt run starts inside a credential slot.
- Do instead: Hash tokens in exact order with domain-separated parts; grant metadata exemptions only past the last positional slot any reader consumes, and regression-test the swapped-token pairs at both fingerprint and behaviour level.
- Why: Identity must match what readers actually consume; any normalisation the readers don't perform is a collision.
