# Gap analysis — untestable gaps (labelled, not papered over)

Pinned commit: `044fc97918d8f4e367bbf77842b88c88ecd253ef`.
These are the things this pack could NOT establish. Each gap states
what was tried, what blocked it, and what would close it. Nothing here
is asserted as a finding; the findings in `memo.md` stand on their own
evidence.

## G-1. Raw TCP follower probes — policy-blocked (UNTESTABLE)

- **What:** one JSON-line `status` request to each raw-TCP follower
  (192.248.151.4:27700, 96.30.195.78:27700), the exact 80-byte line
  (79 bytes + newline) used in the probe log.
- **What happened:** TCP connect succeeds; the request bytes are sent;
  both hosts return the identical 193-byte sandbox policy message
  verbatim (`muse: Other TCP connections is turned off for this
  assistant…`). No node bytes were received, in the prep run
  (2026-12-07 22:48–22:54 WIB) or the fresh re-probe (22:59 WIB).
- **Verdict:** UNTESTED, not measured. No claim about follower liveness
  may be drawn from it. The HTTPS `status` probes (which do answer) are
  the live evidence instead.
- **What would close it:** re-run from an environment without the raw-TCP
  policy block.

## G-2. Release channel — empty reply, five times (UNTESTABLE live)

- **What:** GET `https://releases.postfiat.org/latest/release-manifest.json`
  (the fixed channel URL, profiles-v1.md L209).
- **What happened:** curl 52, empty reply from server, HTTP 000, 0 B —
  at 22:48, ~22:50, 22:54:51 (prep run), and twice more at 22:59 WIB
  (fresh re-probe). No manifest bytes were received in any attempt.
- **What was verified instead:** the v0.5.0-devnet2 release via the
  GitHub API (tag, target `9f04bf2a22c7b0e74ce927d20c91e9d18def6c16`,
  published 2026-11-28T19:36:29Z, 8 assets). The release itself is
  verified; the channel that serves it was never observed returning
  bytes.
- **Verdict:** the release channel is NOT verified live. The release
  signing itself is the prior pack's subject, not this pack's.
- **What would close it:** a successful manifest fetch from the channel,
  or a statement from the operator about the channel's state.

## G-3. FastPay quorum-ack durability path — not fully traced (UNTESTABLE)

- **What was established:** signed orders at dispatch
  (`decode_signed_order`, fastpay_rpc_v2.rs:826; apply arms L872–900);
  the apply-ack encoder exists (`encode_apply_ack`, L602).
- **What was not established:** which acks are persisted, and the quorum
  rule applied to them (how many acks constitute durability, and where
  that quorum is enforced).
- **Verdict:** H35b UNTESTABLE. The harness pins the scheme constant and
  the dispatch site; it does not guess the ack quorum.
- **What would close it:** tracing the apply-ack path from dispatch
  through persistence to the quorum check, with file:line citations.

## G-4. In-tree session tests — need the feature flag + toolchain

- **What:** `cargo test --locked -p postfiat-node --features
  new-devnet-accounts --test keyed_profile_transport` and the
  `transport_session` binary-target test
  (`directional_records_bind_sequence_and_transcript`,
  transport_session.rs:268–269).
- **Status in this pack:** run by `audit/run_all.sh`, which captures
  unedited cargo output to `audit/results/cargo-*.log`; H11 reads those
  logs and assesses available cargo logs rather than compiling Rust.
  Both test legs have passing recorded executions. The keyed
  integration test also has three failures across five runs; see
  memo.md F-8. Missing cargo makes the execution step UNTESTABLE while
  retaining existing evidence, so H11 may still reflect historical
  results. Non-timeout cargo failures fail the execution step; logs
  without strict passing evidence can make H11 FAIL.
- **What would close it:** CI coverage and investigation of the
  flakiness, or establishment of reliably passing behavior.

## G-5. 6-node devnet rehearsal script — not run (UNTESTABLE at runtime)

- **What:** `scripts/devnet-validator-profile-check` (1362 lines) —
  builds six local compact-vote nodes and rehearses the profile schedule.
- **What happened:** not run; too heavy for this environment (six nodes,
  builds, chain rehearsal). Its timeout-vote acceptance matrix
  (L1320–1361) was verified statically (H18): link keys are never
  accepted for timeout votes; only the post-retirement emergency key is.
- **Verdict:** the script's runtime behaviour was not observed. The
  static matrix claim stands; any claim about a live rehearsal run
  would be UNTESTABLE.
- **What would close it:** running the script on a machine with the
  toolchain and time budget, capturing unedited output.

## G-6. Envelope replay protection per handler — not verified

- **What was established:** session records have strict sequence
  (transport_session.rs:140–151); envelopes are ML-DSA-65 signed over a
  canonical message (transport_protocol.rs:594–606).
- **What was not established:** whether each handler deduplicates
  replayed envelopes (a replayed envelope is a replay of a genuinely
  signed frame; the envelope layer itself does not reject it).
- **Verdict:** UNTESTABLE in this pass; recorded as a gap, not a finding.
- **What would close it:** per-handler replay/dedup audit with
  file:line citations.

## G-7. FastPay order replay / idempotency — not traced

- **What was established:** signed orders at dispatch (H35).
- **What was not established:** the order nonce / idempotency handling
  that would reject a replayed signed order.
- **Verdict:** UNTESTABLE in this pass.
- **What would close it:** tracing the order lifecycle from dispatch
  through the order store.

## G-8. Live session observation — impossible at this pin's fleet state

- **What:** observing an ML-KEM-1024 session on the live fleet.
- **Why impossible:** the fleet runs v0.5.0-devnet2 (build 9f04bf2a),
  which predates #568; no shipped binary contains the session layer.
  Session evidence is static/harness only by necessity, not by choice.
- **Verdict:** UNTESTABLE live; MEASURED statically (H1–H11).
- **What would close it:** a fleet release that ships
  `new-devnet-accounts`, followed by a live session observation.

## G-9. Public edge negotiated TLS group / hybrid-ML-KEM support — not established (UNTESTABLE)

- **What:** whether the Caddy public edge negotiates a classical or a
  hybrid-ML-KEM key exchange.
- **Why unestablished:** the Caddyfile pins `protocols tls1.3` only
  (`ops/validator-rpc/Caddyfile.public-rpc:17–20`) and specifies no
  key-exchange groups; the saved probes record no negotiated TLS group
  and do not identify the deployed Caddy/Go cryptographic
  implementation. The edge's topology (Caddy :443 → HTTP edge 8650 →
  loopback rpc-serve) is established; the key exchange is not.
- **Verdict:** UNTESTABLE (claim C-44). Do not read FastPay's
  MEASURED classical rustls config (C-31) into the edge.
- **What would close it:** a TLS handshake capture against the live
  edge (negotiated group / ClientHello–ServerHello), or the deployed
  Caddy/Go build's crypto configuration.
