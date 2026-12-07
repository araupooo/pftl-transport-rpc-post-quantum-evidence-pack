# Endpoint inventory — transport + RPC at the pinned commit

Pinned commit: `044fc97918d8f4e367bbf77842b88c88ecd253ef`
(postfiatorg/postfiatl1v2, `main`, 2026-12-07T13:18:31Z).
Every entry cites file:line; full blob SHAs are in `CITATIONS.md`.
The harness re-derives the RPC inventory mechanically (H31).

## P2P handshake (node-to-node, TCP JSON lines)

Transport is TCP JSON lines between validators; there is no separate
discovery or gossip layer (see Gossip below). The handshake:

| Step | What happens | Scheme | Citation |
|------|--------------|--------|----------|
| Hello | `TransportHello` sent; validated for schema, topology, chain/genesis/protocol only — **no signature** | None (identity claim) | transport_protocol.rs:1419–1449 |
| Envelope auth | Every non-session frame carries a signed envelope | ML-DSA-65 (legacy path), pinned; SLH-DSA-SHA2-256s for registered-profile link envelopes | transport_protocol.rs:161, 319, 594–606; pinning L264, L372, L668, L680–685; EMERGENCY path L173–242 (sign), L352–370 (verify before legacy branch); validator_profile.rs:15 |
| Session HELLO (feature-gated) | `postfiat-validator-session-mlkem1024-v1`; accepted only for profile votes / certified batch | ML-KEM-1024 (ephemeral) + SLH link-key auth | transport_session.rs:7, 162–197; transport_runtime.rs:2471–2483 |
| Session keys | HKDF-SHA384, AES-256-GCM, AAD = HELLO, strict sequence, 12-byte nonce (4 zero + 8-byte BE counter) | ML-KEM-1024 KEM + AES-256-GCM | transport_session.rs:69, 79–87, 96–107, 128–151 |

Session eligibility (H9): only vote-request + batch schemas
(transport_runtime.rs:2431–2432). Session pooling: cap 128,
remove-then-reuse, check_peer on use, re-insert only on success
(transport_runtime.rs:4934–5001). No rekey / expiry / TTL anywhere in
the session layer (0 hits). Link keys have no Rotate mechanism
(changes.rs:81–90).

**Premise (read first):** the session layer is feature-gated opt-in
(`new-devnet-accounts`, Cargo.toml:94) and no production build enables
it (rust-ci.yml:37, release-build.yml:39). The live fleet
(v0.5.0-devnet2, build 9f04bf2a) predates the session layer entirely.
Sessions are implemented + tested, but no shipped binary contains them.

## Gossip

**There is no gossip layer.** Full-tree greps on the checkout return
0 hits in `crates/*.rs` for kademlia, libp2p, gossip, noise, and QUIC
(the only QUIC-shaped hit is the `set_quick_repair` substring at
crates/storage/src/transactional.rs:3223). Whole-tree gossip hits exist
only in docs prose, the Solana observer (ops/sol-live), and
solana-gossip tooling (tools/pfusdc-sol-capture) — none of it is PFTL
node code. The inventory result for the gossip ask is therefore
absence, with the hit lists printed as evidence (H26). Validators find
each other through the configured topology (NetworkTopology,
crates/network/src/lib.rs:27–35; topology_id hash L173), not discovery.

## Transport topics (8)

Source: `crates/node/src/transport_cli.rs:6–34`. Session-vs-plaintext
matrix (feature on; when the feature is off, everything is the
plaintext column):

| # | Topic | Sessioned? | Protection when plaintext |
|---|-------|-----------|---------------------------|
| 1 | `transparent_batch` (batch) | Yes — session-eligible | ML-DSA-65 envelope (legacy path) |
| 2 | `block_vote_request` | Yes — session-eligible | ML-DSA-65 envelope (legacy path) |
| 3 | `block_proposal_request` | No | Plaintext + ML-DSA-65 envelope (legacy path) |
| 4 | `block_proposal_response` | No | Plaintext + ML-DSA-65 envelope (legacy path) |
| 5 | `validator_health_request` | No | Plaintext + ML-DSA-65 envelope (legacy path) |
| 6 | `validator_health_response` | No | Plaintext + ML-DSA-65 envelope (legacy path) |
| 7 | `late_vote_relay` | No | Plaintext + ML-DSA-65 envelope (legacy path) |
| 8 | `block_clock_fields_request` | No | Plaintext + ML-DSA-65 envelope (legacy path) |

Also: `block_vote_response` schema exists
(transport_cli.rs:11–12); catch-up and hello are plaintext as well.
The "(legacy path)" qualifier matters: registered-profile link envelopes
do NOT use ML-DSA-65 — they are signed with SLH-DSA-SHA2-256s
(transport_protocol.rs:173–242 signs profile-link envelopes with
EMERGENCY; :352–370 verifies that path before the legacy ML-DSA-65
branch; validator_profile.rs:15 defines EMERGENCY as
SLH-DSA-SHA2-256s). Non-session topics remain plaintext either way.
No keepalive, no peer scoring, no eclipse protection in
transport_runtime.rs (0 hits, H23). No silent redial of non-idempotent
vote requests (transport_runtime.rs:5040, H24). Quorum is (2n/3)+1
(crates/ordering_fast/src/lib.rs:343–351, H25).

## Validator RPC (local / loopback profiles)

Profiles (`docs/specs/validator-rpc-profiles-v1.md:399–414`):

| Profile | Bind | Writes |
|---------|------|--------|
| Private loopback (`postfiat-rpc-private.service`) | 127.0.0.1:27650 | Disabled (read allowlist only) |
| Public TLS read-replica (`postfiat-rpc-public.service` + TLS edge) | 127.0.0.1:27651; TLS 1.3 on :443 | Disabled by default; `--allow-private-action-admission` is an explicit bounded opt-in |

`RpcServeOptions` (rpc_cli.rs:94–138): allow_mempool_submit_finality,
allow_mempool_submit, allow_orchard_batch_create,
allow_private_action_admission, owned_lane_enabled, per-peer/global
counters, keep_alive, rpc_profile, max_replica_lag_blocks. Bind
validation reuses the transport bind validator (rpc_cli.rs:4319–4329);
public/wildcard plaintext binds are refused
(docs/rpc/overview.md:110–111). A replica orders nothing
(ops/validator-rpc/README.md:18); replica >5 blocks behind or catch-up
failed 2 min → `replica_lagging` (ops README L12; profiles-v1.md L393).

## Public RPC surface (177 methods)

Re-derived mechanically at the pin (H31) from
`docs/runbooks/rpc-method-inventory.json` (generated 2026-12-01 from
e4be40e8, dirty tree — SECONDARY for its generation metadata; the
method set itself re-verified at the pin, counts matching the committed
inventory):

| Posture | Count |
|---------|-------|
| read_only_public | 93 |
| operator_or_local_only | 40 |
| controlled_write_gated | 17 |
| authorized_protocol_mutation_public | 12 |
| owned_lane_gated | 9 |
| privacy_alpha_gated | 4 |
| private_action_gated | 2 |
| **Total** | **177** |

Remote enabled by default: 114 true / 63 false. SDK: 108 distinct
`METHOD_*` constants in `crates/rpc_sdk/src/protocol_requests.rs`,
all present in the inventory; 69 inventory methods have no SDK
constant. Dispatch sites: `crates/node/src/rpc_cli.rs` (135 method
literals), `crates/node/src/rpc_dispatch.rs` (dispatch arms),
`crates/node/src/finality_view_recovery.rs`
(`consensus_v2_timeout_vote`, L1 + L433),
`crates/node/src/private_action_rpc.rs` (`private_action_receipt`).
Zero methods missing from the tree; zero dispatch methods outside the
inventory.

Notable methods:

| Method | Posture | Note |
|--------|---------|------|
| `status` | read_only_public | Live-probed 2026-12-07: HTTP 200, build 9f04bf2a |
| `fastswap_new_round_vote` | (remote allowlist L4754) | Unsigned trigger: swap_id + target_round only, no signature (rpc_cli.rs:1391–1402; SDK builder protocol_requests.rs:1712–1719). The validator persists and signs its recovery vote — do not conflate trigger with vote. |
| `consensus_v2_timeout_vote` | controlled_write_gated, remote false | Requires `--allow-mempool-submit-finality`; dispatched in finality_view_recovery.rs, not rpc_cli.rs; vote itself durably signed |
| `receipts` | (read-only) | Offline Ed25519/ECDSA migration-receipt verification; grants no admission (rpc_dispatch.rs:1697) |

## FastPay v2 (separate TLS listener)

- TLS 1.3 only (fastpay_rpc_v2.rs:1045), optional mTLS (L1059),
  no-client-auth by default (L1068), server cert mandatory (empty →
  error L1038), spawned alongside rpc-serve (rpc_serve_runtime.rs:22–29).
- No ML-KEM in the file (0 hits) — recorded TLS traffic is
  harvest-now-decrypt-later exposed.
- Application auth: signed orders at dispatch
  (`decode_signed_order`, L826; apply arms L872–900). Methods:
  owned_sign v3 / apply v3 fast / full (L46–48). Framing: 64 KiB cap,
  per-IP token bucket, 128-connection ceiling, idle 300s (methods.md:274).
- Quorum-ack durability path: not fully traced (H35b, UNTESTABLE).

## Public edge

- Caddy TLS 1.3 on :443, HSTS, 64KB max body, reverse proxy to
  127.0.0.1:8650, /healthz every 5s, non-RPC → 404
  (ops/validator-rpc/Caddyfile.public-rpc).
- HTTP edge (`crates/node/src/rpc_http_edge.rs`): MAX_RPC_REQUEST_BYTES
  65,536 (L119); per-address token bucket (L141–156; "not a defence
  against a local process"); 429 `rate_limited` (L511); **403
  `method_not_served_by_profile` (L530) — the live-write block**:
  write methods are refused by default before any work is done on the
  public profile. Exception: `--allow-private-action-admission` is an
  explicit bounded opt-in that serves `private_action_submit` /
  `private_action_receipt` (L117; test at L738–752); the live value of
  that switch is not established by the saved probes.
- Live state at last probe (2026-12-07 22:59 WIB): healthz 503 on both
  hosts; `status` 200, replicas not ready (catch-up not running, tip
  76009s old); release channel empty reply; see `probe-log-20261207.md`.

## Wallet proxy (separate surface — not node RPC)

- WebSocket-to-TCP proxy for L1 RPC (wallet-proxy/server.js).
- X-Wing envelopes: ML-KEM-768 hybrid with X25519
  (message-protocol.js:6, 172); 1216-byte pubkey, 1120-byte ciphertext,
  max 64 recipients, XChaCha20-Poly1305 (L1365).
- Auth: WALLET_PROXY_API_TOKEN(S) (server.js:76, 134–186); tokens
  ≥32 bytes, one source, principal model; non-loopback requires tokens +
  ALLOWED_ORIGINS; default origins loopback-only (L71–75).
- KEM skew vs validator sessions (pure ML-KEM-1024): recorded as F-6
  in `memo.md`.
