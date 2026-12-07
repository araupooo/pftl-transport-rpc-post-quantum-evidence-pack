# Failure modes — per endpoint

Pinned commit: `044fc97918d8f4e367bbf77842b88c88ecd253ef`.
Each mode names the endpoint, the mechanism in the source, and the
bound on the damage. File:line citations are in `CITATIONS.md`;
severity rankings are in `memo.md` (F-1–F-7).

## 1. Recorded-traffic decryption (harvest-now-decrypt-later)

| Endpoint | Mechanism | Bound |
|----------|-----------|-------|
| FastPay v2 TLS | Classical TLS 1.3 key exchange; no hybrid KEM in the rustls config (fastpay_rpc_v2.rs:1045; 0 ML-KEM hits) | Any recorded session is decryptable by a future quantum adversary. Signed orders still authenticate (decode_signed_order, L826) — authenticity survives, confidentiality does not. |
| Public edge (Caddy :443 → HTTP edge 8650) | TLS 1.3 pinned (Caddyfile:17–20); no key-exchange groups specified; negotiated group not established from this evidence (claim C-44) | UNTESTABLE whether recorded public RPC traffic is harvest-now-decrypt-later exposed; do not read FastPay's classical posture into the edge. |
| Plaintext legacy transport (all non-session topics) | No confidentiality at all (transport_protocol.rs:2605: "plaintext unauthenticated traffic") | Nothing to decrypt — the traffic is already readable by anyone on the path, classical or quantum. The risk here is hello spoofing, observation, and disruption — not secrecy, and not accepted forged application messages (envelope auth rejects them); see §2. |
| ML-KEM-1024 sessions (feature on) | ML-KEM-1024 KEM is quantum-resistant | Recorded session traffic is NOT retroactively decryptable by a quantum adversary. Applies only where sessions run — which is nowhere in production (F-3). |

## 2. Peer impersonation / injection

| Endpoint | Mechanism | Bound |
|----------|-----------|-------|
| Transport hello | Unsigned: validate_transport_hello (transport_protocol.rs:1419–1449) checks schema/topology/chain only | A peer can claim any node id in the topology until envelope auth is checked. The session layer closes this for profile votes (SLH link-key auth) but only where sessions are used. |
| Plaintext topics (health, late-vote relay, block-clock, proposal fetch/response, catch-up, hello) | Plaintext + ML-DSA-65 envelope (legacy path); registered-profile link envelopes use SLH-DSA-SHA2-256s | Envelope signatures are quantum-resistant, so recorded traffic yields no forgeries — but an on-path attacker can send frames into plaintext topics; a forged frame is rejected by envelope auth (missing auth → rejected; wrong signer/key/signature → rejected). The risk is hello spoofing, observation, disruption, and possible replay (unverified, gap G-6) — not accepted forged application messages. |
| Session topics (profile votes, certified batch) | SLH link-key auth + ML-KEM-1024 session | Impersonation requires a registered link key. Link keys are never accepted for timeout votes (devnet matrix L1320–1361), so a stolen link key authenticates sessions, not votes. |

## 3. Replay

| Endpoint | Mechanism | Bound |
|----------|-----------|-------|
| Session records | Strict incoming sequence (transport_session.rs:140–151); 12-byte nonce = 4 zero + 8-byte BE counter (L79–87) | A replayed record fails the sequence check. The u64 counter is effectively unbounded; the exhaustion error (L81) is unreachable in practice. |
| Envelope frames | ML-DSA-65 signatures over the canonical auth message (transport_protocol.rs:594–606) | A replayed envelope is a replay of a genuinely signed frame; replay protection for envelopes depends on the handler's own dedup, not on the envelope layer. Not verified per handler in this pass. |
| FastPay signed orders | Signed orders at dispatch (fastpay_rpc_v2.rs:826) | Order replay depends on the order's own nonce/idempotency handling, not on the TLS layer. Not traced in this pass (see gap-analysis.md). |

## 4. Link rotation mid-session

| Endpoint | Mechanism | Bound |
|----------|-----------|-------|
| Pooled session exchange | check_peer re-reads the registered link on every use (transport_session.rs:120–126); pool removes the cached session before dialling (transport_runtime.rs:4959–4964) and re-inserts only on success (L4997–4998) | Reusing an open pooled session whose peer link changed fails that exchange and discards the session. A later call attempts a fresh handshake. A closed pooled stream can be replaced before this check; neither exactly one failure nor subsequent success is guaranteed. Link keys change only via Remove + Admit (no Rotate mechanism, changes.rs:81–90). |

## 5. Pool exhaustion

| Endpoint | Mechanism | Bound |
|----------|-----------|-------|
| Session pool | Cap 128 (transport_runtime.rs:4997); when full the session is simply not re-inserted (dropped after use); no eviction policy | Worst case is a fresh handshake per exchange, not a failure: the pool degrades to unpooled sessions. No memory blow-up (bounded by the cap), no denial of service beyond handshake cost. |

## 6. Replica lag

| Endpoint | Mechanism | Bound |
|----------|-----------|-------|
| Public replica reads | Replica >5 blocks behind or catch-up failed 2 min → `replica_lagging` (ops README L12; profiles-v1.md L393); `ready` turns false and reads are refused | Reads fail closed (refused) rather than serving stale state. Live state at last probe: replicas not ready, catch-up not running, tip 76009s old — healthz 503 on both hosts, `status` still answers 200. |

## 7. Edge 403 (live-write block)

| Endpoint | Mechanism | Bound |
|----------|-----------|-------|
| Public edge write methods | 403 `method_not_served_by_profile` (rpc_http_edge.rs:530) before any work is done | Write methods are refused by default — total and immediate, not partial — with one explicit bounded opt-in: `--allow-private-action-admission` serves `private_action_submit` / `private_action_receipt` (rpc_http_edge.rs:117; test verifies HTTP 200 plus forwarding at L738–752). The live value of that switch is not established by the saved probes. This is documented behaviour, not a probe failure. Any live write verification must use a private/validator endpoint, or an edge with the switch enabled. |

## 8. Unauthenticated hello (topology trust)

Covered in §2. The hello is the only frame that carries no
authentication of any kind; every other frame carries at least a
quantum-resistant envelope (ML-DSA-65 on the legacy path;
SLH-DSA-SHA2-256s for registered-profile link envelopes). The practical bound: a hello alone grants no
authority — it only introduces a peer id that later frames must
authenticate. But any logic that trusts the hello's claimed id before
envelope validation inherits the impersonation risk.

## 9. No keepalive / no peer scoring / no eclipse protection

transport_runtime.rs has 0 hits for keepalive and 0 for peer scoring /
eclipse. Consequences: dead peers are detected only by failed dials
and timeouts (no proactive liveness); there is no reputation or
diversity mechanism to resist eclipse by a hostile peer set. The
topology is configured, not discovered (no gossip layer, H26), which
bounds the eclipse surface to the configured peer set — but within that
set there is no scoring. Severity: low for the configured-validator
topology; higher if the topology ever becomes dynamic.

## 10. No-redial (by design)

transport_runtime.rs:5040: the node must not silently redial and resend
a non-idempotent vote request. This is a safety property, not a failure
mode: a failed vote send is surfaced rather than retried blindly. The
failure mode it prevents is double-voting from an automatic retry.
