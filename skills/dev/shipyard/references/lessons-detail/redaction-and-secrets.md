# Implementation-worker lessons detail: Redaction, secrets, and echo surfaces

Open before touching a scrubber, masking, credential classification, log/error echo, or redirect/forwarding credential handling. These lessons keep their original wording and ids;
the core file is [implementation-worker.md](../lessons/implementation-worker.md).

## [iw-006] A content ban covers comments and strings, not just executable code

- Trigger: A standing rule bans certain content from code.
- Pattern: Writing the banned content into comments or string literals, assuming the ban covers only executable code.
- Do instead: Treat comments, strings, and docs-in-code as code for the ban's scope.
- Why: Reviewers and checkers read comments too; a ban that leaks into comments is not a ban.

## [iw-045] Bounding server strings: error wrappers re-embed the whole value

- Trigger: Quoting and truncating server-controlled strings before they reach logs or status fields.
- Pattern: Truncating at the obvious format sites, while wrapped errors re-embed the full value: HTTP client errors carry the whole server-chosen redirect URL, time-parse errors embed the full input, inner parse errors quote the whole token. The bound looks enforced and is defeatable through any wrapper.
- Do instead: Audit the full wrap chain into the log/status sink. Unwrap transport errors to report a bounded form plus the inner error; drop wrapping of errors that embed the value when no caller matches on them; truncate inside inner parsers too. Test with oversized values on every path, asserting the full string is absent and total length bounded.
- Why: A length bound is only as strong as the least-audited wrapper; server-controlled length otherwise flows straight into logs and status payloads despite quoting.

## [iw-068] A duplicated redaction key set fails open; single-source it and pin the exact composition

- Trigger: Two surfaces mask credential-bearing keys (diagnostics, exports, status, logs) and each keeps its own list of which key names count as sensitive.
- Pattern: The lists drift as new credential keys are added to one surface; the weaker copy silently prints values the stronger copy masks, and no test compares the lists, so the leak is invisible until someone reads the weaker surface's output. Unlike iw-044's recognized-set drift, which misleads users, this drift leaks.
- Do instead: Define the sensitive-key set once in the canonical package both surfaces already depend on; a surface needing extra keys declares them as documented extras layered on the canonical set, never as a forked copy. Pin with a parity test asserting each surface's effective set equals canonical-plus-its-documented-extras exactly, so adding a key anywhere without updating the pin fails loudly.
- Why: For a security list, the weakest copy is the real policy; duplication guarantees eventual divergence, and divergence here is a leak, not a cosmetic mismatch.

## [iw-069] Enumerate a scrubber's full boundary character class up front; probe every character

- Trigger: Writing or fixing a text scrubber that masks credential values in free-form text (URLs, query strings, config lines, log lines) by matching key names at token boundaries.
- Pattern: Fixing only the leak class the reviewer just demonstrated — quoted values, then suffix boundaries, then escaped quotes, then one delimiter at a time — so each review round probes the same boundary principle against the next character and finds another leak.
- Do instead: Before fixing, enumerate the full class of characters that can precede, follow, or delimit a credential token in the formats you accept (whitespace, quotes and escaped quotes, separators, brackets, parentheses, punctuation), decide the boundary rule for the whole class, and write a probe test crossing every character in the class with a credential tail, asserting the value never survives.
- Why: Boundary rules are a property of a character class, not of individual characters; instance-by-instance fixes just schedule the next review round.

## [iw-070] A summary embedding raw input needs scrubbing of the embedded text, not just its metadata

- Trigger: A log line, lint summary, or diagnostic that interpolates raw user-supplied text (a config line, a query, an expression) into its message, alongside structured fields that are already redacted.
- Pattern: Redacting the named source field and trusting the summary: credentials embedded inside the summarized text itself ride through verbatim, because the summary is derived from the raw input, not from the redacted field.
- Do instead: Treat every interpolated value as untrusted content: run embedded raw text through the same scrubber as any other output surface, and bound its length before interpolation. Test with a credential placed inside the summarized text (not in the structured field) and assert it is absent from the rendered message.
- Why: Redaction follows data flow, not field names; a derived string inherits the sensitivity of whatever it was derived from.

## [iw-072] Whole-value masking must be uniform across scheme, separator, and quoting variants

- Trigger: Masking a credential-bearing field whose value has structure (an auth scheme word, a parameter list, quoted forms, two separator spellings).
- Pattern: Special-casing the common form to mask less (scheme word kept, one token consumed; colon form masked whole but equals form single-token; quoted value bypassing whole-list masking; comma stopping the value). Every variant that masks less reopens the tail, and review rounds find them one at a time. The same applies to key spellings: a key matched as sensitive but not dispatched to the whole-value family masks the scheme word as its value and prints the credential after it.
- Do instead: Decide masking by value class, not by surface form: if any form of the field needs whole-value consumption, all forms (scheme, separator, quoting, key spelling) consume whole, with only a closed, enumerated set of safe prefixes (e.g. a known scheme word from the full registry) kept visible. Probe the cross product of key spellings x separators x quoting x value shapes in one table test.
- Why: Variants are not separate features; they are the same secret wearing different syntax, and the weakest variant is the real policy.

## [iw-076] A credential anyone can guess from the listen address is no credential

- Trigger: An auth gate that turns on when a key is configured, where the key can be set by a config form whose value doubles as an address, port, or other public parameter.
- Pattern: Treating any non-empty key as a credential: the address-as-key misconfiguration disables the browser-origin/rebinding gate, and the attacker reads the key off the address they connected to. Bare-port and alternate-spelling forms are the same dictionary.
- Do instead: Define effective credential as non-empty AND not derivable from public parameters (listen address, its loopback spellings, bare port forms); apply the same predicate to startup warnings and exposure refusals so all surfaces agree. Auth itself stays unchanged so legitimate same-origin use keeps working.
- Why: Gate activation must key on secrecy, not on the presence of a string.

## [iw-102] Overlapping redaction pieces must be cut as a union, not sequentially

- Trigger: Two scrubbing passes where one removes sub-pieces of a credential and another removes the whole credential in an alternate (encoded/equivalence-class) form.
- Pattern: Whichever pass runs first fragments the other pass's match: sub-piece-first breaks the whole-form match, whole-first breaks pieces that contain the credential as a substring; the remainder leaks either way.
- Do instead: Put every piece and whole form into one canonical set and cut the union of all matched spans in a single sweep; add overlap regressions in both containment directions.
- Why: Sequential removal is order-sensitive exactly where forms overlap; union cutting is not.

## [iw-103] Bounded diagnostic text must account for growth during sanitizing

- Trigger: Untrusted text (panic values, error strings) is pre-capped, then transformed by decoders/redactors before a final length cap.
- Pattern: Transformations can grow the text past the pre-cap and assemble a sensitive fragment longer than any bound keyed to the input size; a fragment split at the cap also survives because it no longer matches the full secret.
- Do instead: Bound work at every stage, strip cap-boundary fragments after each stage, and check suffixes against secrets without assuming post-transform length equals input length; test removable-filler splits and growth-assembled fragments.
- Why: Caps keyed to input size do not bound what intermediate stages can assemble.

## [iw-108] Mask unless positively benign, not unless terminator is whitelisted

- Trigger: Redacting opaque blobs (share URIs, tokens) embedded in free text, where a benign lookalike form must stay visible.
- Pattern: A terminator whitelist (mask only before space/comma/quote...) rejects the blob entirely before any unlisted terminator — markdown bold, `!`, `~`, brackets, `:port`, `@host` — leaking it verbatim at every entry point. Each review round adds terminators and the next one leaks.
- Do instead: Invert the check: mask unless the form is positively benign (e.g. a hostname-shaped label opening an authority), and when charset alone cannot distinguish blob from label, decode-check the structure (base64 decoding to a `method:password` shape, testing only the method prefix so arbitrary password bytes still mask). Pin the benign forms as visible tests.
- Why: The set of things that can follow a secret in prose is unbounded; the set of benign forms is small and enumerable.

## [iw-112] A weakened variant path must be at least as strong as the baseline it varies

- Trigger: Adding a tolerant variant to a matcher/redactor (extra whitespace, alternate separators, joined spellings) beside the strict baseline form.
- Pattern: The variant path re-implements the checks with extra gates (host shape, blank count, charset run) and ends up weaker than the baseline: inputs the strict form catches leak through the tolerant form, and each review round finds another gate.
- Do instead: When context proves the shape (e.g. a scheme authority precedes), drop the variant-only gates and judge by the baseline criteria; generate a parity matrix (variant × baseline dimensions) asserting the variant never masks less than the baseline, while prose/lookalike guards stay pinned visible.
- Why: Tolerance should only widen acceptance of the shape, never narrow the protection.

## [iw-114] A guessable-credential predicate must cover the whole spelling dictionary

- Trigger: Treating a credential as ineffective when it is derivable from public data (listen address, hostname, port) and gating exposure on that predicate.
- Pattern: The predicate compares strings, so trivial respellings — leading-zero or signed ports, bare-port forms, zone suffixes, alternate numeric IP forms of the same host — classify as a real credential and open the gate the predicate exists to close.
- Do instead: Compare parsed values, not spellings: numeric port equality, zone stripping for classification, alternate-form IP equality against the actual bind host as well as loopback/unspecified. Share one predicate across every gate (startup, request, secondary listener) and table-test the dictionary plus near-miss controls that must stay effective.
- Why: Attackers guess from the dictionary of accepted spellings, not from the canonical string.

## [iw-116] Remove the raw-HTML opt-out instead of escaping call sites one by one

- Trigger: A rendering helper with an escape-by-default path plus a raw-HTML flag some callers pass for data values.
- Pattern: Fixing the known data sinks leaves the flag armed for the next caller; auditing callers one by one misses the one added next round.
- Do instead: Delete the opt-out so the helper always escapes, move genuinely-owned markup construction outside the helper (with its dynamic text escaped), and pin the absence of the flag in a static test. Sweep remaining raw sinks for data-fed interpolations in the same lane.
- Why: Removing the dangerous capability is a structural fix; escaping instances is a list that decays.

## [iw-117] Stripping credentials on redirect does not stop body replay

- Trigger: A CLI/client redirect policy that strips auth headers on cross-origin hops while requests carry sensitive bodies (profile content, secrets) in a replayable reader.
- Pattern: 307/308 preserve method and body; a body built from an in-memory reader gets automatic replay, so an impersonating endpoint redirects the full payload to a foreign origin with the credential correctly stripped — the leak moves from header to body.
- Do instead: Refuse cross-origin hops that carry a request body (method-rewriting statuses already drop it before the policy runs), strip every credential header class, and test with a second loopback server asserting zero hits, plus same-origin replay still working. Mutation-check by removing the refusal.
- Why: Redirect policy must cover every channel the request can leak through, not only the header it was written for.

## [iw-128] Diagnostic notes are an echo surface: scrub before unauthenticated sinks

- Trigger: A describe/status note assembled from configuration parse errors, echoed into an error response body and a log line.
- Pattern: The note embeds the raw configured value (URL with userinfo and secret path), so a lane that scrubs every upstream error still leaks through the not-implemented branch to unauthenticated local clients; scrubbing the target field in the same log line hides the gap.
- Do instead: Run the note (and any fallback naming profile-controlled values) through the same scrubber before every sink, and drive a credentialed malformed value through the real handler asserting body and logs are clean. Classify authenticated surfaces that can already read the full config as documented residuals, not blockers.
- Why: Echo safety is per-sink and per-audience; the least-authenticated sink decides.

## [iw-152] Expanding a guessable-credential class expands what logs may quote

- Trigger: Widening a weak/guessable credential classifier (more spellings, decorations, or forms now count as guessable) while a warning or error quotes the credential value.
- Pattern: Quoting was safe when guessable meant the value itself was public knowledge; the widened class includes values whose entropy lives in the decoration, so the warning now logs a real secret.
- Do instead: When widening any credential classification, grep every log/error/warning that interpolates the credential and drop the value, keeping only the actionable context (address, setting name). Pin with a test that the warning contains none of the secret-bearing forms.
- Why: Classification changes silently change the disclosure surface of every existing message that prints the value.

## [iw-156] A nil transport inherits the environment proxy and your credentials

- Trigger: An HTTP client that carries credentials (API key header, Basic auth, profile bodies) built with a nil Transport or a default client, reachable at a non-loopback host via a flag or environment variable.
- Pattern: The stdlib default transport honors ambient proxy environment variables; loopback bypass hides this in default use, so the credential leak only appears for remote targets, exactly where the proxy is least trusted.
- Do instead: Clone the default transport and explicitly disable proxying (or explicitly configure it) for credential-bearing control-plane clients; pin with a test that sets the proxy environment and asserts direct dialing for a remote host name.
- Why: Ambient configuration is an input; a client that does not choose its proxy behavior has chosen the environment's.

## [iw-159] Scrubbing a pattern echo must tolerate pattern syntax around the secret

- Trigger: Warning/error output echoes a user-supplied pattern (regex, glob, template) that may embed a credentialed URL, scrubbed by the general text credential masker.
- Pattern: Ordinary pattern syntax intervening before the credential terminator (a group around the password, a character class inside it, a group around the host marker) defeats literal userinfo scanning, so the password survives verbatim in check/API/log output even though plain forms mask correctly.
- Do instead: Run the credential scan over a skeleton of the text with pattern syntax bytes removed, map spans back to original offsets so interleaved syntax is masked too, and scope this to pattern echoes so general-text masking is unchanged. Pin grouped/class/quantifier variants and preserved non-credential patterns; over-masking a local part in an echo is cheap.
- Why: The echo surface inherits the pattern language; a masker that only reads literals leaks through normal authoring.

## [iw-177] Strip hop-scoped fields at the forwarding boundary, both directions

- Trigger: A proxy/forwarder must remove hop-scoped fields (hop-by-hop headers, per-hop auth) while hooks or rewrites legitimately inspect inbound traffic.
- Pattern: Stripping at ingress blinds hooks; stripping only the credential direction leaves the challenge crossing to the wrong hop, inviting credentials meant for a different hop; hooks re-add stripped fields after an ingress guard.
- Do instead: Strip at the forwarding boundary, after hooks/rewrites: hooks still see inbound fields, boundary stripping catches re-addition — only the boundary gives both properties. Strip both directions of a hop-scoped credential exchange (challenge and response); one direction alone either leaks the credential or strands the challenge.
- Why: Hop scope is a property of the forwarding act, so the forwarding boundary is the one place that can enforce it completely.

## [iw-192] A prefilter for a security scrub must match the scanner's normalization, squeezed stream included

- Trigger: A fast-path prefilter (fragment automaton, substring check) gates an expensive security scrub/redaction pass.
- Pattern: The scanner joins segments, folds case/width, and decodes escapes, so separator-squeezed spellings (every letter split), alternate joiners, and encoded heads contain no contiguous fragment yet still mask — the prefilter skips the scrub and the secret leaks verbatim.
- Do instead: Feed a second automaton only the alphanumeric stream (squeezed form) with the alphanumeric fragments of the table, force the full scan on any byte normalization could decode, and generate trigger tests from the scanner tables in squeezed/spaced/encoded spellings, not only canonical ones. False positives cost a scan; false negatives cost a leak.
- Why: A prefilter is a second implementation of the scanner's trigger logic; every normalization the scanner does and the prefilter doesn't is a bypass.

## [iw-193] Bounded echo of untrusted text: trigger-fallback, not shape enumeration

- Trigger: Truncating untrusted text for display by scrubbing only a bounded prefix (plus synthetic tail) to avoid scrubbing megabytes.
- Pattern: Constructs whose deciding tail sits past the cut (userinfo host, query cut, space-form value) mask in the full scrub but print their head from the bounded prefix; each enumerated straddle shape leaves the next cross-delimiter or synthetic-tail-suppression shape open.
- Do instead: Fall back to the full scrub whenever the bounded prefix carries any trigger of any scrub pass; take the fast path only for trigger-free prefixes, and audit every pass for an introducer that must appear in the prefix before its span can intersect the kept window. Oracle-test bounded vs full-scrub-then-truncate.
- Why: Soundness by construction beats a list of shapes; the plain-text case that motivated the bound stays fast.

## [iw-195] Sample peer-triggerable logs, never once-only or security-identity logs

- Trigger: Warning logs an attacker or misbehaving peer can trigger per connection/request/datagram flood the log ring and evict real signal.
- Pattern: Blanket sampling also suppresses warnings that are already once-only upstream (distinct identities permanently lost) and security logs whose per-address identity is the signal; config-controlled text as a sample-site key lets many names occupy the bounded site table and force fixed sites into a shared overflow bucket.
- Do instead: Per-site burst-then-summary sampling with fixed site identifiers only; keep once-only-deduped and threshold-bounded security logs unsampled; scrub credential echo on migrated lines; pin flood accounting exactly (burst + summaries + pending = total).
- Why: Sampling trades identity for volume; only spend it where volume is attacker-controlled and identity is already in the first lines.

## [iw-199] Enumerate fold classes exhaustively when matching sensitive keys

- Trigger: Redaction or allowlist matching of key names that an attacker/config author can spell with Unicode variants.
- Pattern: Case-insensitive matching misses simple-fold variants (long s, Kelvin sign) that fold to ASCII letters, so a fold-spelled credential key passes every pass unredacted; guessing which variants exist leaves the next one open.
- Do instead: Enumerate the fold table exhaustively (every rune whose fold cycle contains a target character) to prove the variant set complete, fold in the normalized view every pass shares, and pin negative cases that must stay visible.
- Why: A matching rule is only as complete as its character-class proof; enumeration turns a guess into a fact.

## [iw-200] Hash unbounded identities into fixed buckets for bounded sampler tables

- Trigger: Per-identity rate limiting/sampling where identities are config-controlled names and the sampler table is bounded.
- Pattern: Keying the table by identity lets many names exhaust it and push fixed, important sites into a shared overflow bucket; retaining identities also leaks config text into diagnostics.
- Do instead: Hash identity into a fixed number of buckets sized so buckets plus fixed sites stay well under the table cap; never retain or log the identity; document that colliding identities share an allowance.
- Why: The bound must hold against the number of identities, not just the volume per identity.

## [iw-201] Scope shared scrub machinery by surface context, not by union of strengths

- Trigger: One scrub/redaction core serves several surfaces with different text grammars (error envelopes, profile/config text, logs, display).
- Pattern: Strengthening the shared core for the most adversarial surface silently changes the others: continuation rules written for auth parameter lists read a field-structured config list as a parameter list and mask public values, section headers, and group lines; the regression surfaces only when the merged tree runs the other surfaces' suites.
- Do instead: Parameterize the shared machinery by context (plain pair vs auth-parameter vs header), keep each surface's keep-cases pinned in tests on every surface, and run all consuming surfaces' suites on the merged tree before shipping, not only the lane's own.
- Why: Sharing code shares blast radius; the union of every surface's strongest rule is over-redaction somewhere and a leak somewhere else.

## [iw-202] Set the advisor probe-round stop criterion before the rounds start

- Trigger: Adversarial review of a pattern-matching surface (scrubber, parser, validator) where each fix round invites probes with more exotic separators/spellings.
- Pattern: Rounds continue past the knee: early rounds close realistic shapes from real producers, later rounds chase punctuation runs no producer emits, growing the implementation several-fold and its regression surface with it, while the round itself becomes the schedule risk.
- Do instead: Agree the stop rule up front: findings must name a realistic producer of the shape, or they are documented as residuals; when a round adds no new surface, the coordinator decides merge-or-drop on the core fix's value, not on probe completeness.
- Why: Probe completeness is unbounded; producer realism is the bound that keeps review proportional to risk.
