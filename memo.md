# Decision memo — PFTL transport and RPC post-quantum readiness

**Pinned commit:** `044fc97918d8f4e367bbf77842b88c88ecd253ef`
(postfiatorg/postfiatl1v2, `main`, "Add the precommit reference read and
the refusal tests to the handoff of 7 December (#580)",
2026-12-07T13:18:31Z)
**Pack date:** 2026-12-07 WIB.
**Primary references:** the pinned source tree (every citation in
`CITATIONS.md`, verified with `grep -n` on the pinned checkout; blob
SHAs re-derived with `git hash-object`), NIST FIPS 203 (ML-KEM) and
FIPS 204 (ML-DSA), and the live probes in `probe-log-20261207.md`.
Every claim in this memo is labelled in `claim-index.md` as MEASURED,
COMPUTED-FROM-PUBLISHED, SECONDARY, or UNTESTABLE.

## Decisions made in this pack

1. **Pin choice.** HEAD `044fc979` (7 Dec 13:18:31Z) was chosen as a
   later snapshot containing PR #568, "Validator suites for the
   root-key chain profile" (`1d01597dc4c5`, 149 files, merged 7 Dec
   10:29:02Z) — three commits (`fb4e7c788`, `1333a9184`, `d75593064`)
   sit between #568's commit and this HEAD — which adds the
   ML-KEM-1024 session layer
   (`crates/node/src/transport_session.rs`, 283 lines) and the
   validator-profile subsystem. The session layer did not exist at the
   two prior pack pins (404 at 3e0eeaff and 719b949a, verified with
   `git cat-file`). Assessing either prior pack pin would have assessed a
   tree with no session layer at all.
2. **Scope: transport + RPC only.** Release signing is ML-DSA-65-only
   and is the prior pack's subject, not this one's. This pack cites the
   release-signing pack for the release channel and does not re-litigate
   it. The release channel URL itself
   (`https://releases.postfiat.org/latest/release-manifest.json`,
   profiles-v1.md L209) is in scope only as an endpoint whose live
   fetch failed (see Measurements).
3. **The session dead-code premise is stated, not buried.** The session
   layer is feature-gated opt-in (`new-devnet-accounts`, not a default
   feature, `crates/node/Cargo.toml:94`) and no production build enables
   it (`rust-ci.yml:37`, `release-build.yml:39` build without it; only
   `cargo test` runs enable it). The deployed fleet runs v0.5.0-devnet2
   (build `9f04bf2a`, measured live 2026-12-07), which predates #568 by
   nine days. So: ML-KEM-1024 sessions are implemented and tested, but
   no shipped binary contains them. Every session verdict in this pack
   carries that qualifier; a verdict implying the fleet runs sessions
   would be false.
4. **The gossip inventory answer is absence.** The task asks for a gossip
   inventory. The full-tree greps return zero hits for kademlia, libp2p,
   gossip, noise, and QUIC in `crates/*.rs`. There is no gossip layer to
   inventory; that absence IS the result (H26), with the whole-tree hit
   lists printed as evidence rather than the word "none" alone.
5. **Live-probe limits are recorded as limits.** The fleet is pre-#568,
   so no ML-KEM session is observable live; session evidence is
   static/harness only. The raw-TCP follower leg is UNTESTABLE from this
   environment (sandbox policy block, verbatim 193-byte message recorded
   in the probe log) — not a node failure, not a measurement. The
   release channel returned empty replies five times in a row; it is
   recorded as failed, not verified.
6. **Classical-crypto scope is stated narrowly.** The correct claim is
   "no classical signature scheme authenticates transport sessions or
   RPC calls" (H27, scoped grep, 0 hits). Classical Ed25519/ECDSA
   verification DOES exist in adjacent subsystems (offline validator
   receipts, genesis-registry comments, ARC conformance, wallet Nostr
   keys) and is recorded in full (H28) rather than hidden. The research
   draft's broader "no Ed25519 anywhere" framing was corrected.
7. **SDK/inventory counts are the mechanical counts, not the draft's.**
   Re-derivation at the pin gives 108 distinct SDK `METHOD_*` constants
   (the draft said 103) and 69 inventory methods without an SDK constant
   (the draft said 74). The count verdict — counts match — is unchanged;
   only the draft's counts were wrong. The harness reports its own
   counted numbers.

## What was NOT decided

- Whether the session layer SHOULD ship (that is a release decision for
  the project; this pack establishes that it exists, is tested, and is
  currently dead code in production — see finding F-3).
- Whether a hybrid KEM belongs in the FastPay TLS config (finding F-1
  recommends it; implementing it is out of scope for this pack).
- The FastPay quorum-ack durability path (H35b, UNTESTABLE — not traced,
  not guessed).
- Any claim about follower liveness over raw TCP (UNTESTABLE — policy
  block, not a measurement).

## The two risk distinctions (stated explicitly)

### A. Recorded-traffic decryption vs peer impersonation

These are different risks with different severities, and the findings
below keep them separate:

- **Recorded-traffic decryption (harvest-now-decrypt-later).**
  Everything on the plaintext legacy path — health, late-vote relay,
  block-clock, proposal fetch/response, catch-up, hello, and ALL traffic
  when the feature is off or in production builds where the feature is
  absent — is readable by anyone who records it. Recorded *plaintext*
  traffic has no confidentiality at all, classical or quantum: it is
  plaintext. For the ML-KEM-1024 session layer, the KEM itself is
  quantum-resistant, so recorded *session* traffic is NOT retroactively
  decryptable by a quantum adversary. Envelope signatures are
  quantum-resistant (ML-DSA-65 on the legacy path; SLH-DSA-SHA2-256s
  for registered-profile link envelopes), so recorded traffic does not
  yield forgeries either. If a FastPay v2 listener uses the pinned
  configuration, recorded TLS traffic would be harvest-now-decrypt-later
  exposed; live deployment of that listener was not established.
  For the public edge, the negotiated key exchange is UNTESTABLE from
  this evidence (see F-1 and claim C-44) — the Caddyfile pins TLS 1.3
  only and specifies no key-exchange groups.
- **Peer impersonation.** The unsigned hello
  (`validate_transport_hello`, transport_protocol.rs:1419–1449) is an
  unauthenticated identity claim: a peer can claim any node id in the
  topology until the envelope auth is checked. The session layer closes
  this for profile votes (SLH link-key auth) but ONLY where sessions are
  used. Impersonation on the plaintext path ranks ABOVE recorded-traffic
  decryption of plaintext: plaintext has nothing to decrypt — the risk
  is hello spoofing, observation, and disruption, not secrecy.

### B. Four labelled sections (never mixed)

1. **Source findings** — what the code says, with file:line (Findings
   F-1–F-8 below).
2. **Measurements** — live probes (2026-12-07 22:48–22:52 WIB prep run,
   fresh re-probe 22:58–22:59 WIB) and harness output
   (`audit/results/harness.log`, 42 checks: 41 PASS, 0 FAIL,
   1 UNTESTABLE), with dates.
3. **Simulations** — none in this pack. The rekey/expiry analysis in
   F-4 is a code-path reading (what the code does when a link changes),
   not an executed simulation; it is labelled as a code-path reading.
   No simulated result is presented as a measurement.
4. **Untestable gaps** — raw TCP follower probes (policy-blocked),
   release channel (empty reply ×5), FastPay quorum-ack durability path
   (not fully traced), in-tree session tests need the feature flag +
   toolchain (run by `run_all.sh`; see Measurements). A claim in the
   wrong section is a defect.

## Findings (severity-ranked)

### F-1 (HIGH) — Classical TLS 1.3 on FastPay v2 (pinned-source finding; live deployment NOT established); public-edge key exchange UNTESTABLE

FastPay v2 is TLS 1.3 only
(`fastpay_rpc_v2.rs:1045`), with optional mTLS (L1059) and no client
auth by default (L1068). There is no hybrid ML-KEM key exchange in the
rustls config (0 hits for ML-KEM / X25519 in the file), and the config
explicitly selects rustls's ring provider (`fastpay_rpc_v2.rs:1043`).
Traffic on a FastPay listener run with this config would therefore be
harvest-now-decrypt-later exposed to a future quantum adversary. This
is a pinned-source finding, not a measured deployment: the listener
starts only when optional configuration is supplied
(`rpc_serve_runtime.rs:24–31`), and no saved probe identifies a
FastPay listener or its deployed TLS configuration — so whether any
live FastPay traffic exists to record is NOT established here. The public edge is NOT
established to the same standard: its Caddyfile pins TLS 1.3 only
(`ops/validator-rpc/Caddyfile.public-rpc:17–20`) and specifies no
key-exchange groups, and the saved probes record no negotiated TLS
group and do not identify the deployed Caddy/Go cryptographic
implementation — so whether the edge's negotiated key exchange is
classical or hybrid-ML-KEM is UNTESTABLE from this evidence (claim
C-44). The edge proxies to the HTTP edge on 127.0.0.1:8650
(Caddyfile:19, 41–43); that topology is established, the key exchange
is not. Do not read FastPay's classical posture into the Caddy edge.
The signed-order layer at FastPay dispatch
(`decode_signed_order`, L826) authenticates orders; it does not encrypt
the channel, and it does not change this finding. This is the top
recorded-traffic finding because, if the listener is enabled, it would
carry the highest-value traffic (signed payment orders) over a
classically-secured channel.
**Mitigation:** a hybrid KEM in the rustls config (e.g. X25519MLKEM768,
currently 0 hits tree-wide in Rust code). Nothing in the tree implements
it; the work is a design change, not a configuration flip. For the
public edge, first establish the deployed TLS configuration and
negotiated group, then hybridize if it is classical.

### F-2 (HIGH) — Unsigned hello + plaintext legacy path on all non-session topics: impersonation / injection, live and deployed

The transport hello carries no signature
(`validate_transport_hello`, L1419–1449: schema, topology, chain,
genesis, protocol — no `sign`, `verify`, or `auth` in the body). Any
peer can claim any node id until envelope auth is checked. Non-session
topics remain plaintext. Legacy envelopes use ML-DSA-65; registered-
profile link envelopes use SLH-DSA-SHA2-256s (transport_protocol.rs:
173–242 signs profile-link envelopes with EMERGENCY; :352–370 verifies
that path before the legacy ML-DSA-65 branch; validator_profile.rs:15
defines EMERGENCY as SLH-DSA-SHA2-256s). There are 8 topics
(transport_cli.rs:6–34); session eligibility is only vote-request +
batch (transport_runtime.rs:2431–2432).
The envelope signatures are quantum-resistant (ML-DSA-65, pinned at
transport_protocol.rs:264, 372, 668, 680–685), so recorded traffic does
not yield forgeries — and a modified signed envelope does NOT verify:
envelope auth is mandatory (`transport_protocol.rs:338`, "transport
envelope is missing authentication"), the signer must match the frame
sender (L345–350), the key must match the validator registry
(L379–387), and the ML-DSA-65 signature must verify (L399–404).
What "injectable" means here, precisely: the unsigned hello can be
spoofed (any node id claimed); plaintext is observable by anyone on
the path; injected garbage is rejected by envelope auth but still
costs the receiver work to reject; and replay of a genuinely signed
envelope is UNTESTABLE in this pass (per-handler dedup not verified,
gap G-6) — possible, not demonstrated. What it does NOT mean: an
attacker cannot forge an accepted application message by modifying a
signed envelope. Ranked above recorded-traffic decryption of the same
plaintext, because the risk is hello spoofing and disruption, not
secrecy.
**Mitigation:** extend the session layer (or an authenticated hello) to
the remaining topics, or at minimum sign the hello with the envelope key
before any topology trust is granted. Note the session layer already
closes this for profile votes where it runs — the gap is coverage, not
mechanism.

### F-3 (HIGH) — The session layer is dead code in production: the fix exists but ships nowhere

PR #568 implements and tests ML-KEM-1024 sessions
(`transport_session.rs`, 283 lines; `keyed_profile_transport.rs`
integration test asserting session-authenticated votes, L195–207), and
the feature gate is clean (`new-devnet-accounts` opt-in,
Cargo.toml:94). But no production build enables it (rust-ci.yml:37,
release-build.yml:39), and the live fleet (v0.5.0-devnet2, build
9f04bf2a, measured 2026-12-07) predates #568 entirely. The exposure is
the gap between `main` and the release: the quantum-resistant transport
exists in the tree and nowhere else. Every session verdict in this pack
is qualified by this premise. **And "tested" needs the F-8 qualifier:**
The unit test passes. The integration test passed twice in release
(19.37 s and 20.06 s), failed once in release (90.88 s), and failed twice in debug
(657.01 s and 634.94 s). So the session layer is implemented and its
unit test passes, but the 3-node integration test is flaky in both
profiles and its cause is unconfirmed (see F-8).
**Mitigation:** ship the feature in a release build (or document the
decision not to, with a date). Until then, F-2 describes the deployed
system, the session findings describe the tree, and F-1's FastPay
posture is a pinned-source finding conditional on that listener being
enabled.

### F-4 (MEDIUM) — No rekey / expiry / TTL on pooled sessions (bounded, low practical severity)

`grep -ciE 'rekey|expir|rotat'` on `transport_session.rs` returns 0.
Sessions have no time-based bound: lifetime is the TCP stream lifetime
plus the link check. The bound is honest and narrow: the 12-byte nonce
is a u64 counter (effectively unbounded; the exhaustion error at L81
exists but is unreachable in practice), the pool caps at 128 sessions
(L4997) and simply drops a session when full (no eviction policy), and
`check_peer` (L120–126) re-reads the registered link on every use and
fails the exchange with "peer link changed since session establishment"
if it moved. The stale session was already removed from the pool and is
not re-inserted on error (insert only on the success path, L4995–4999).
Reusing an open pooled session whose peer link changed fails that
exchange and discards the session. A later call attempts a fresh
handshake. A closed pooled stream can be replaced before this check
(transport_runtime.rs:4964–4978 discards closed pooled streams and
attempts a fresh handshake before check_peer; :4532–4535 documents the
closed-stream path avoiding a round error); neither exactly one failure
nor subsequent success is guaranteed. **Code-path reading, not a
simulation:** this is what the code paths say; no rekey behaviour was
executed. Low practical severity because the bound is the TCP lifetime
plus a per-use link re-check — but there is no forward-secrecy rotation
if a session key is ever exposed, and no TTL to force one.
**Mitigation:** add a rekey or a session TTL; until then, document the
TCP-lifetime bound as the session lifetime.

### F-5 (MEDIUM) — Link keys have no rotation mechanism (Remove + Admit only — operational, not cryptographic)

`Change::Rotate` replaces only the vote key (changes.rs:81–90); the link
key is fixed at admission (`ValidatorBinding.link_key`) and can change
only via Remove + Admit with a new binding. There is no link-key
rotation ceremony, and link keys are never accepted for timeout votes
(devnet-validator-profile-check L1320–1361: both link-key cases in the
six-row matrix expect rejection; only the post-retirement emergency key
is accepted).
This is operational: rotating a link key is a re-admission, with the
exchange cost described in F-4 (one failed exchange when reusing an
open pooled session; no guarantee of exactly one failure overall or of
subsequent success). It is not a cryptographic
weakness — the link key is an SLH-DSA (quantum-resistant) key — but
operators should know rotation means re-admission, not a rotate call.
**Mitigation:** document the Remove + Admit link-rotation procedure;
consider a dedicated link Rotate change type if re-admission proves too
heavy.

### F-6 (LOW) — Wallet / validator KEM skew: two KEM deployments, two postures (operational complexity, not a vulnerability)

The wallet proxy uses X-Wing, ML-KEM-768 hybrid with classical X25519
(`wallet-proxy/message-protocol.js:6,172`; 1216-byte pubkey, 1120-byte
ciphertext); validator sessions use pure ML-KEM-1024 with no X25519
component (`transport_session.rs:7,182,207`). Two different KEMs, two
different hybrid-vs-pure postures. Neither is wrong on its own — the
wallet's hybrid hedges a ML-KEM break with X25519, the validator's pure
ML-KEM-1024 avoids a classical component — but the skew is operational
complexity: two KEM code paths, two key sizes, two audit surfaces, and
no shared rationale recorded in the tree. Not a vulnerability by itself.
**Mitigation:** record the rationale for each choice; if a single KEM
posture is wanted, pick one deliberately (e.g. hybrid everywhere) rather
than by drift.

### F-7 (INFORMATIONAL) — The `receipts` RPC surfaces offline classical-signature verification (read-only, no admission)

`validator_receipt.rs` verifies Ed25519 and ECDSA signatures (L9–11,
L96, L216–220) on offline two-key migration receipts; its header states
"This grants no admission." It is reachable via the read-only `receipts`
RPC (`rpc_dispatch.rs:1697`) and a receipt-reader service
(`transport_runtime.rs:1169`), but it verifies migration receipts, never
transport or RPC authentication. Recorded here so the "no classical
crypto authenticates transport/RPC" claim (H27) is not misread as "no
classical crypto exists in the repo". Informational only.

### F-8 (LOW — integration test flaky in both profiles; root cause unconfirmed) — The session integration test fails intermittently in debug and release

The session unit test passes:
`transport_session::tests::directional_records_bind_sequence_and_transcript`
— 1 passed, 0 failed
(`cargo test --locked -p postfiat-node --features new-devnet-accounts
--bin postfiat-node directional_records_bind_sequence_and_transcript`;
note the test lives in the binary target, not the lib — `--lib` runs
0 tests). The 3-node integration test
`resident_profile_round_certifies_and_delivers_on_keyed_stores`
(`keyed_profile_transport.rs`) **failed three times — twice in debug
and once in release — with the identical signature** (657.01 s and
634.94 s in debug, 90.88 s in release; exit 101 each time): in the
debug runs a catch-up request from validator-0 to validator-2 went
stale by ~153 s, then the certified-batch round's transport block vote
request to validator-0 failed with `Broken pipe (os error 32)`, and
the test panicked on the command-success assert
(`crates/node/tests/local_chain/mod.rs:613`). No node process panicked;
the three validator nodes started and prewarmed (shielded-verifier
prewarm 17 s → 27 s → 41 s across the three nodes, growing, in the
debug runs). The same test **passed once in a release build on
2026-12-07** (`cargo test --locked --release -p postfiat-node
--features new-devnet-accounts --test keyed_profile_transport`:
1 passed, 0 failed, finished in 19.37 s, exit 0; no stale catch-up, no
broken pipe). That passing run is archived as
`cargo-keyed-profile-transport-release-20261207-pass.log` because the
release log is overwritten by each new run. But the same test
**failed again in a release build on 2026-12-08** (`cargo test
--locked --release -p postfiat-node --features new-devnet-accounts
--test keyed_profile_transport`: 0 passed, 1 failed, finished in
90.88 s, exit 101) with the IDENTICAL signature: the certified-batch
round's transport block vote request to validator-0 failed with
`Broken pipe (os error 32)`, panic at
`crates/node/tests/local_chain/mod.rs:613`. The release failure ran
while a parallel clean-room reproduction loaded the same VM, and took
~4.7× as long as the passing release run (90.88 s vs 19.37 s; prewarm
2.9 s → 4.7 s → 5.8 s vs 1.7 s → 2.3 s → 2.6 s) — consistent with
resource contention, but that is a suspected contributor, not an
established cause. Score across five observed runs: 2 passes,
3 failures, in both profiles, same failure signature every time. The
fifth run (2026-12-08, remediation round-3 full re-run) passed in
release in 20.06 s, exit 0 — it is the current
`cargo-keyed-profile-transport-release.log`; the 90.88 s release-failure
log it overwrote is preserved in the pack as
`audit/results/cargo-keyed-profile-transport-release-20261208-fail.log`. The
session-assertion in the test (L195–207, votes on authenticated
sessions) DID execute and pass in both passing release runs, and no
session-assertion failure was observed in any run; no node process
panicked in any run. What the five observed runs do NOT establish is the cause:
they are consistent with timing/resource sensitivity of the test round
on a slow shared VM, but no controlled reproduction isolates the cause,
and a timing-dependent session/pooling defect is not excluded. The
release passes show the session round CAN work at production speed;
they do not prove it works reliably. Note also that the passing release
run itself contains transient catch-up dial failures (connection
refused while peers were still binding, archived passing release
log:337, 340) — the round completed despite them, so they are startup
noise, not a clean bill for the startup path. Three caveats remain: the test is
timing-sensitive (a ~30× slowdown between debug and release turns a
pass into a 10-minute failure, and even release runs vary 19 s →
91 s); the test is **not run in CI**: rust-ci.yml enables the feature
only for `root_accounts`, `fastpay_default_rpc`, and two lib-test
selections — `keyed_profile_transport` is not among them — so nothing
in the project's own pipeline exercises it; and the failures remain
unexplained. Ranked LOW because no session defect was demonstrated —
the failures are at the test round's transport write, the unit test
passes, and the session assertion passed when the round completed —
but the end-to-end proof of the session layer is currently unreliable
(2 passes in 5 runs), and that weak proof is itself the finding.
**Mitigation:** add `keyed_profile_transport` to the CI test runs
(in release, as the other feature-gated tests are). Retiring F-8
needs the failure's cause identified (controlled reproduction or
traced failure mechanism) or the test made reliably passing — a
single passing CI run would not retire it, since the test has already
passed twice in release with a release failure between those passes.

## Measurements

- **Live fleet (prep run 2026-12-07 22:48–22:52 WIB; fresh re-probe
  22:58–22:59 WIB):** both healthz endpoints HTTP 503
  `{"ready":false}`; both `status` endpoints HTTP 200, 12,212 B,
  build `9f04bf2a` = v0.5.0-devnet2, `replica_ready = false`
  ("the source tip record is 75460s old" at 22:48, "76009s old" at
  22:59 — the tip is aging, catch-up still not running),
  `deployment_manifest_verified = false`, `block_height = 2259`,
  `validator_count = 6`, `voting_enabled = false`,
  `node_role = rpc_follower`, `rpc_profile = public-replica`.
  Snapshot pointer live at height 2259. Release channel
  `https://releases.postfiat.org/latest/release-manifest.json` failed
  five consecutive times (empty reply, curl 52, HTTP 000). Raw TCP
  follower probes UNTESTABLE (sandbox policy block, verbatim message in
  the probe log). Full bodies in `probe-status-rpc.json` and
  `probe-status-rpc-reprobe-20261207-2259.json`.
- **Harness (re-run 2026-12-08, pinned checkout):** 42 checks, 41 PASS,
  0 FAIL, 1 UNTESTABLE (H35b quorum-ack durability — not traced).
  H11 (in-tree session tests) now PASSES: the latest release run of
  `keyed_profile_transport` passed in 20.06 s (see F-8; the run record
  is 2 passes in 5 runs, so the flakiness finding stands).
  Unedited output: `audit/results/harness.log`; machine-readable:
  `audit/results/results.json`.
- **In-tree session tests:** run with the feature flag on. Unit test:
  `cargo test --locked -p postfiat-node --features
  new-devnet-accounts --bin postfiat-node
  directional_records_bind_sequence_and_transcript` — **PASS** (1
  passed, 0 failed). Integration test: `cargo test --locked -p
  postfiat-node --features new-devnet-accounts --test
  keyed_profile_transport` — **FAILED twice in debug builds** (657.01 s
  and 634.94 s; exit 101), **FAILED once in a release build**
  (90.88 s; exit 101; identical Broken-pipe signature; see F-8 — that
  log has been superseded as the live release log by the latest release
  run, as designed, and is preserved as
  `audit/results/cargo-keyed-profile-transport-release-20261208-fail.log`),
  and **PASSED twice in release builds** (1 passed, 0 failed, 19.37 s,
  exit 0, 2026-12-07, archived log
  `cargo-keyed-profile-transport-release-20261207-pass.log`; and
  1 passed, 0 failed, 20.06 s, exit 0, 2026-12-08, current log
  `cargo-keyed-profile-transport-release.log`).
  Unedited output in `audit/results/cargo-*.log`; H11 reads those logs
  and assesses available cargo logs rather than compiling Rust. Missing
  cargo makes the execution step UNTESTABLE while retaining existing
  evidence, so H11 may still reflect historical results. Non-timeout
  cargo failures fail the execution step; logs without strict passing
  evidence can make H11 FAIL.
- **Inventory re-derivation (H31, mechanical):** 177 methods; tallies
  93/40/17/12/9/4/2; remote 114/63; 108 distinct SDK `METHOD_*`
  constants, all in the inventory; 69 inventory methods without an SDK
  constant; dispatch-arm names all in the inventory; zero inventory
  methods missing from the dispatch files. **Counts match** the
  committed inventory (e4be40e8, dirty, 2026-12-01). Postures and
  remote defaults were re-counted from the inventory file itself, not
  independently re-derived from dispatch/profile logic (see H31).
- **6-node devnet rehearsal script** (`scripts/devnet-validator-profile-check`,
  1362 lines): NOT run — too heavy for this environment. Recorded
  UNTESTABLE in `reports/gap-analysis.md` with the reason. Its
  timeout-vote matrix (L1320–1361) was verified statically (H18).

## The live-write block (stated directly)

The public edge returns 403 `method_not_served_by_profile` for write
methods (`rpc_http_edge.rs:530`; test asserts it at L720). On the public
profile, write methods are refused by default, before any work is done
— with one explicit bounded opt-in: `--allow-private-action-admission`
serves `private_action_submit` / `private_action_receipt`
(`rpc_http_edge.rs:117`, `edge_serves_method`; the test enables the
switch and verifies HTTP 200 plus forwarding at L738–752). Any live
verification of a write method against the public endpoints will hit
this 403 unless that switch is enabled; that is the documented
behaviour of the profile, not a probe failure. The live value of the
switch is not established by the saved probes. The fleet is also
currently degraded (replicas not ready,
catch-up not running, tip 76009s old at last probe), so healthz returns
503 on both hosts.

## Trade-offs and counterclaims

- **"Plaintext transport is fine because envelopes are signed."**
  Envelope signatures (ML-DSA-65, quantum-resistant) give authenticity
  and non-repudiation for the messages they cover — but they do not give
  confidentiality, and they do not cover the hello. The plaintext path
  is observable by anyone on the path and the unsigned hello can be
  spoofed; the signature proves who wrote a message and that it was not
  modified in transit (a modified envelope fails verification) — but it
  does not hide the message, and replay is unverified (gap G-6).
  F-1 and F-2 are different findings for exactly this reason.
- **"The session layer fixes this, so the findings are moot."** Only
  where it runs. It does not run in any shipped binary (F-3), and even
  where enabled it covers only profile votes and certified batch (H9).
  The findings describe the deployed system; the session layer describes
  the tree's direction of travel.
- **"A hybrid KEM in TLS is unnecessary because ML-DSA signatures are
  already post-quantum."** Signatures and key exchange are different
  primitives. ML-DSA-65 signatures protect authenticity against a
  quantum adversary; they do not protect the confidentiality of recorded
  TLS traffic, which depends on the key exchange. Classical TLS 1.3 key
  exchange is the harvest-now-decrypt-later exposure (F-1).
- **"No rekey is fine because sessions are short-lived."** Sessions are
  as long-lived as the underlying TCP stream, and there is no TTL to
  force otherwise. The per-use link check bounds impersonation after a
  link change, not key exposure. F-4 is MEDIUM, not HIGH, because the
  bound is real — but it is a bound, not a rotation policy.

## What would change this memo's recommendations

1. A hybrid KEM in the FastPay v2 rustls config would retire the
   FastPay half of F-1; establishing the public edge's negotiated group
   (currently UNTESTABLE, claim C-44) would settle its half.
2. An authenticated hello, or session coverage for the remaining topics,
   would retire F-2.
3. Shipping `new-devnet-accounts` in a release build would retire F-3
   and move the session findings from "tree only" to "deployed".
4. A rekey or session TTL would retire F-4.
5. A documented link-rotation procedure (or a link Rotate change type)
   would retire F-5.
6. A recorded rationale for the two KEM postures would retire F-6.
7. A reliable `keyed_profile_transport` — passing repeatedly in CI
   (release) with the failures' cause identified — would retire F-8;
   a single passing CI run would not, since the test has already passed
   once in release and failed once since.

## Prior work (integrated, not recreated)

- **Release-signing evidence pack** (public repo):
  https://github.com/araupooo/pftl-release-signing-evidence-pack
  (HEAD `09864ffdfa1d13f0d040d89bcd8ecae8b84bbd7a`, verified 2026-12-07;
  web-flow PGP, verified:true). Release signing is ML-DSA-65-only; this
  pack cites it for the release channel and does not re-litigate it.
- **Network-architecture evidence pack** (public repo):
  https://github.com/araupooo/pftl-network-architecture-pack
  (HEAD `0f7cc17902b1ce9efcdf157102948414f0020d50`, verified 2026-12-07;
  web-flow PGP, verified:true). The per-topic transport picture and the
  inventory method build on its mapping; the session layer, the
  inventory re-derivation, and the live fleet measurements are new here.
- The differentiation note: at the prior pack pins the ML-KEM story was
  "wallet-proxy X-Wing only". At this pin there are two KEM deployments
  (wallet X-Wing + validator ML-KEM-1024 sessions), and the session layer
  is new in #568 — confirmed by the full-tree grep (H29) and by
  `git cat-file` at the prior pins.

## Untestable gaps (labelled, not papered over)

- Raw TCP follower probes: policy-blocked from this environment (verbatim
  193-byte sandbox message in the probe log); re-run from an unblocked
  environment or leave untested.
- Release channel: empty reply five times; the v0.5.0-devnet2 release
  metadata and asset listing were verified separately via the GitHub API
  in the prep run (target `9f04bf2a22c7b0e74ce927d20c91e9d18def6c16`),
  but the channel itself was never observed returning bytes.
- FastPay quorum-ack durability path: signed orders at dispatch verified;
  which acks are persisted and the quorum rule applied to them not fully
  traced (H35b).
- 6-node devnet rehearsal script: not run (too heavy); its matrix was
  verified statically (H18).
- In-tree session tests: need the feature flag + a Rust toolchain; run
  by `run_all.sh` (see Measurements). The 6-node rehearsal's runtime
  behaviour (as opposed to its static matrix) was not observed.
