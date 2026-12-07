# Citations — transport + RPC post-quantum evidence pack

Every source citation in this pack, with file:line and the full git blob
SHA at the pinned commit. All SHAs were re-derived with
`git hash-object` on a local checkout of the pin; line numbers were
verified with `grep -n` on that checkout.

**Pinned commit:** `044fc97918d8f4e367bbf77842b88c88ecd253ef`
(postfiatorg/postfiatl1v2, `main`, "Add the precommit reference read and
the refusal tests to the handoff of 7 December (#580)",
2026-12-07T13:18:31Z, author Domagoj Ravlić, parent `d7559306`).

**Path note:** several paths in the research draft were wrong and are
corrected here — `protocol_requests.rs` lives under
`crates/rpc_sdk/src/`; the profiles doc under `docs/specs/`; the
Caddyfile and ops README under `ops/validator-rpc/`; `overview.md` and
`methods.md` under `docs/rpc/`; the wallet proxy at the repo root
(`wallet-proxy/`). The blob SHAs below are the checkout truth for those
paths.

## Pin and history

| Item | Value |
|------|-------|
| HEAD | `044fc97918d8f4e367bbf77842b88c88ecd253ef` |
| #568 ("Validator suites for the root-key chain profile") | `1d01597dc4c5`, 2026-12-07T10:29:02Z, 149 files, +14640/−1473 |
| #580 | 1 file changed, +23/−16 |
| `transport_session.rs` at 3e0eeaff / 719b949a | absent (`git cat-file` fails at both pins) |

## Blob SHAs (full, 40 hex chars)

| File | Lines | Blob SHA |
|------|-------|----------|
| `crates/node/src/transport_session.rs` | 283 | `b4741a630b45023ddc9829600e50dc3e4aca3d67` |
| `crates/node/src/transport_protocol.rs` | 4834 | `2d7ac07828d94246a3a59aa5e604bdd0692e64a8` |
| `crates/node/src/transport_cli.rs` | 4483 | `b116cbf32a75e0cdfe0bdb77640552823ef28057` |
| `crates/node/src/transport_runtime.rs` | 8712 | `6ff43de12d7d57d53da879f0ac53765592535b27` |
| `crates/node/src/rpc_cli.rs` | 7045 | `850776cc96c7bb3ef7602d66ceec582f036ae692` |
| `crates/rpc_sdk/src/protocol_requests.rs` | 5265 | `348754e018a64024cc9400ad816049d9e506f61c` |
| `crates/node/src/fastpay_rpc_v2.rs` | 1496 | `f67fa167daa9cb684aed24ed0401bdbc17bb223a` |
| `crates/crypto_provider/src/lib.rs` | 631 | `817150a165d09324677f28ffe2b903a9ecee50ac` |
| `crates/network/src/lib.rs` | 673 | `fac5dfe8dba6de9e3d6c19271323e1fb8d674544` |
| `docs/runbooks/rpc-method-inventory.json` | 2960 | `daac53a94bb291e0345099813ecab538660ef2a2` |
| `docs/runbooks/rpc-method-inventory.md` | 229 | `0ba4ca52e893ea777502dff14bdb2fff82d61891` |
| `crates/types/src/validator_profile.rs` | 323 | `ca123cbdfa256a81c6c1a94f058e981b3b38df8c` |
| `crates/types/src/validator_profile/changes.rs` | 583 | `20723eaf583a7f135642b28a6f9fad530ebcdbc4` |
| `crates/node/src/rpc_http_edge.rs` | 881 | `ff20b1d70362a903ab8da37ae53d09e00cb826d2` |
| `crates/node/src/rpc_serve_runtime.rs` | 445 | `5460a496d73c785b1edd92b53a5fa723defb0555` |
| `docs/specs/validator-rpc-profiles-v1.md` | 542 | `a2056dc4fe73418c0294005c8c577008d9a9696f` |
| `ops/validator-rpc/README.md` | 98 | `b299e4014219953af828d20d644ef96233c46198` |
| `ops/validator-rpc/Caddyfile.public-rpc` | 54 | `6e798a7b39ea16e6b1bed8be9eee87cebfa7dad1` |
| `docs/rpc/overview.md` | 201 | `0cd354a952e02061941478139c559489ddca25b6` |
| `docs/rpc/methods.md` | 367 | `8eac98482be41e109fa66c9fdd0477453e4227fe` |
| `wallet-proxy/message-protocol.js` | 2037 | `637c40042159776e39cfd500de9f66c9448f1827` |
| `wallet-proxy/server.js` | 2158 | `12bd803574e31387594200a513177d3f73318015` |
| `crates/node/tests/keyed_profile_transport.rs` | 209 | `daaf7ccbf865d0e339eef1f8db24563d10d0c41c` |
| `crates/ordering_fast/src/lib.rs` | 3000 | `68933cd31a82aa8f2935a51986222a1697902587` |
| `crates/node/src/validator_receipt.rs` | 539 | `71b4dc79f1b4803b57c87d2332ced74146af4e99` |
| `crates/node/src/finality_view_recovery.rs` | 501 | `68e55f57232cd65ff34831d3347e7382123ee72c` |
| `crates/node/src/private_action_rpc.rs` | 914 | `c82dc01ce8b497887b7dd2b5934911031025476e` |
| `crates/types/src/genesis_registry.rs` | 1076 | `013b461530871a2591a7be0c0b43b1a2374b029b` |
| `crates/wallet_wasm/src/unified_kdf.rs` | 704 | `9bca26a0f4273f4d9b1d5ad453624d10e30efb30` |
| `scripts/devnet-validator-profile-check` | 1362 | `a612ba5e75149a39ab31ff8e787dd87be9baaa5c` |
| `.github/workflows/rust-ci.yml` | 437 | `555acd60b9756f4a2f3883fa4011d094c6b0c24e` |
| `.github/workflows/release-build.yml` | 151 | `8910b9c5533211a6dc8f7ea82bff9d0a043e278e` |
| `crates/node/Cargo.toml` | 119 | `d109e85102e930d64c1ce9c0a7f92930a17fbefb` |

## Line citations used by the harness (H1–H40)

Session layer — `crates/node/src/transport_session.rs` (283 lines):

| Lines | Content |
|-------|---------|
| L7–8 | HELLO `postfiat-validator-session-mlkem1024-v1`; REPLY `postfiat-validator-session-accept-v1` |
| L69 | `let info = [HELLO.as_bytes(), label];` (HKDF info) |
| L79–87 | `Direction::next`: 12-byte nonce, 4 zero + 8-byte BE counter; exhaustion error L81 |
| L96–107 | `Session::new`: SHA384 salt L103, HKDF-SHA384 L104, initiator L105 / responder L106 |
| L120–126 | `check_peer`: re-reads current link, "peer link changed since session establishment" L123 |
| L128–136 | `seal`: AES-256-GCM `seal_in_place_append_tag`, AAD = HELLO bytes L136 |
| L140–151 | `open`: `open_in_place`, AAD = HELLO bytes L151 |
| L158 | `wire_limit` |
| L162–197 | `accept`: 96 KiB hello limit L168–169, schema/self check L172, link L176, envelope auth L177, ML-KEM-1024 encapsulate L182–183 |
| L199–228 | `initiate`: link L206, ephemeral `DecapsulationKey::generate(&kem::ML_KEM_1024)` L207, signed hello L212, reply auth L219, decapsulate L224 |
| L231–264 | Answer writer: seals each newline-delimited answer |
| L268–269 | Unit test `directional_records_bind_sequence_and_transcript` |
| — | `grep -ciE 'rekey\|expir\|rotat'` = 0 (no rekey/expiry/rotation) |

Profile / roster — `crates/types/src/validator_profile.rs` (323 lines),
`crates/types/src/validator_profile/changes.rs` (583 lines):

| Lines | Content |
|-------|---------|
| validator_profile.rs L14–17 | ACTIVE = MlDsa87, EMERGENCY = SlhDsaSha2_256s, LINK_ENVELOPE_CONTEXT, REGISTRATION_CONTEXT |
| validator_profile.rs L21–28 | ValidatorBinding: validator_id, vote_key, emergency_key, link_key |
| validator_profile.rs L61–75 | memberspec: link key under EMERGENCY tag (L70–71) |
| validator_profile.rs L78–84 | ValidatorRegistration: binding + vote/emergency/link proofs |
| validator_profile.rs L101–136 | roster_digest: 1–35 validators, ascending ids L111–117, distinct keys, ML vote key L130–131 |
| validator_profile.rs L233–257 | check_proofs: cap of 7 L235; slots (0, ACTIVE, vote) L250, (2, EMERGENCY, emergency) L252–256, (3, EMERGENCY, link) L257 |
| validator_profile.rs L289–296 | signer_scheme: ML-DSA-65 always; ACTIVE/EMERGENCY only under `new-devnet-accounts` (L292–293) |
| validator_profile.rs L299–306 | validator_scheme: non-ML-DSA-65 needs root-key genesis |
| changes.rs L3 | GOVERNANCE_CONTEXT `postfiat-l1-v2/validator-governance/v2` |
| changes.rs L7–28 | Change enum: Admit / Remove / Rotate (vote key only) / Retire |
| changes.rs L62–100 | apply(): Admit cap 7 L65; Rotate replaces `member.vote_key` L81–90; Retire sets EMERGENCY L92 |
| changes.rs L104–172 | epoch_before_change / epoch_at (journal replay) |

Session use and gating — `crates/node/src/transport_runtime.rs` (8712 lines):

| Lines | Content |
|-------|---------|
| L743, L746, L776, L781, L786–787 | use_session: profile frame limit + next-roster member; refusal "certified delivery recipient is outside the governing roster"; auth = None when sessioned |
| L2431–2432 | Serve-loop schema gate: `TRANSPORT_BLOCK_VOTE_REQUEST_SCHEMA \| TRANSPORT_BATCH_SCHEMA` |
| L2471–2483 | HELLO accept branch: accept L2473, `session = Some(channel)` L2482 |
| L405, L417–441 | with_standalone_transport_request; session-accept branch L417–441 |
| L4934–5001 | profile_transport_exchange: pool, cap 128 at L4997, remove-then-reuse L4959–4964, check_peer L4981, re-insert only on success L4997–4998 |
| L5040 | No-redial rule: "must not silently redial and resend a non-idempotent vote request" |
| L1169 | Receipt-reader service start (`validator_receipt_reader::Service::start`) |
| — | `grep -ci keepalive` = 0; `grep -ciE 'peer.?score\|scoring\|eclipse'` = 0 |

Legacy transport — `crates/node/src/transport_protocol.rs` (4834 lines),
`crates/node/src/transport_cli.rs` (4483 lines):

| Lines | Content |
|-------|---------|
| transport_protocol.rs L74–148 | profile_link_key (Legacy / LocalHistoryReader / InboundHistoryRead) |
| transport_protocol.rs L150–158 | current_session_link; "validator sessions require registered profile links" L157 |
| transport_protocol.rs L161, L319, L594–606 | sign/validate envelope auth; auth message (canonical JSON) |
| transport_protocol.rs L264, L372, L668, L680–685 | ML-DSA-65 pinning; public-key length check vs ML_DSA_65_PUBLIC_KEY_BYTES |
| transport_protocol.rs L1419–1449 | validate_transport_hello: schema, topology, chain/genesis/protocol — no signature |
| transport_protocol.rs L2605 | Plaintext quote: "transport listener host `{host}` would expose plaintext unauthenticated traffic…" |
| transport_cli.rs L6, L9, L14, L15, L18, L19, L25, L34 | 8 topic constants |
| transport_cli.rs L145, L180–338 | TransportHello and envelope structs |

Feature gate — `crates/node/Cargo.toml` (119 lines), workflows:

| Lines | Content |
|-------|---------|
| Cargo.toml L70 | `aws-lc-rs = { version = "=1.18.2", optional = true }` |
| Cargo.toml L94 | `new-devnet-accounts = ["dep:aws-lc-rs", "postfiat-storage/new-devnet-accounts", "postfiat-rpc-sdk/new-devnet-accounts", "postfiat-ordering-fast/new-devnet-accounts", "keyed-ledger"]` |
| rust-ci.yml L37 | Production build: `cargo build --locked --release -p postfiat-node --bin postfiat-node` (no feature) |
| release-build.yml L39 | Same production build line (no feature) |
| rust-ci.yml L42, L47, L53, L55 | Feature enabled only for `cargo test` runs |

RPC — `crates/node/src/rpc_cli.rs` (7045 lines),
`crates/rpc_sdk/src/protocol_requests.rs` (5265 lines),
`crates/node/src/rpc_dispatch.rs`,
`crates/node/src/finality_view_recovery.rs` (501 lines):

| Lines | Content |
|-------|---------|
| rpc_cli.rs L94–138 | RpcServeOptions (allow_mempool_submit_finality L105, keep_alive L128, rpc_profile L129, max_replica_lag_blocks L130) |
| rpc_cli.rs L1272, L1282 | fastswap method list; `"fastswap_new_round_vote"` literal L1282 |
| rpc_cli.rs L1391–1402 | fastswap_new_round_vote handler: `service.new_round_vote(swap_id, round)` L1400, no signature |
| rpc_cli.rs L4319–4329 | validate_rpc_serve_bind_host (delegates to the transport bind validator) |
| rpc_cli.rs L4754 | fastswap_new_round_vote in the remote allowlist |
| protocol_requests.rs L102 | `METHOD_FASTSWAP_NEW_ROUND_VOTE` |
| protocol_requests.rs L364 | `RpcRequest::empty` definition |
| protocol_requests.rs L1710–1718 | `fastswap_new_round_vote_request` builder; `RpcRequest::empty(...)` L1715 |
| finality_view_recovery.rs L1, L433 | `RPC_FINALITY_TIMEOUT_VOTE_METHOD = "consensus_v2_timeout_vote"`; handler `run_rpc_serve_consensus_v2_timeout_vote` |
| rpc_dispatch.rs L1697 | `"receipts" =>` (read-only validator-receipt query) |
| inventory.json | 177 methods; generated 2026-12-01T10:04:43Z from e4be40e8, dirty; tallies 93/40/17/12/9/4/2; remote 114/63 |
| — | SDK: 108 distinct `METHOD_*` constants, all in the inventory; 69 inventory methods have no SDK constant (mechanical re-derivation, H31) |

FastPay v2 — `crates/node/src/fastpay_rpc_v2.rs` (1496 lines):

| Lines | Content |
|-------|---------|
| L1–8 | Header: TLS 1.3 direct, rustls + ring, optional mTLS, TCP_NODELAY, per-IP token bucket, 128 cap |
| L41–48 | MAX connections 128, idle 300s, rate limit 200/s; method ids 1/2/3 |
| L602 | `encode_apply_ack` (apply-ack encoder; quorum-ack durability path not fully traced — H35b) |
| L821–900 | Dispatch: `decode_signed_order(raw, scheme)` L826; apply arms L872–900 |
| L1019–1027 | Server config struct (tls_port, tls_cert_path, tls_key_path, tls_client_ca_path) |
| L1028–1073 | TLS build: empty-cert error L1038; TLS 1.3 only L1045; WebPkiClientVerifier L1059; `.with_no_client_auth()` L1068 |
| L1300 | `spawn_fastpay_rpc_v2_tls_listener` |
| — | `grep -E 'ML.?KEM\|ml_kem\|X25519'` = 0 hits (no hybrid KEM in the rustls config) |
| rpc_serve_runtime.rs L22–29 | FastPay v2 spawned alongside rpc-serve |

Public edge and profiles — `crates/node/src/rpc_http_edge.rs` (881 lines),
`docs/specs/validator-rpc-profiles-v1.md` (542 lines),
`ops/validator-rpc/README.md` (98 lines),
`ops/validator-rpc/Caddyfile.public-rpc` (54 lines),
`docs/rpc/overview.md` (201 lines), `docs/rpc/methods.md` (367 lines):

| Lines | Content |
|-------|---------|
| rpc_http_edge.rs L119 | MAX_RPC_REQUEST_BYTES = 65_536 |
| rpc_http_edge.rs L141–156 | Per-address token bucket (X-Forwarded-For, same-host proxy; "not a defence against a local process") |
| rpc_http_edge.rs L511 | 429 `rate_limited` |
| rpc_http_edge.rs L530 | 403 `method_not_served_by_profile` (the live-write block) |
| rpc_http_edge.rs L784, L833 | Per-address budget tests |
| profiles-v1.md L209 | Release channel URL `https://releases.postfiat.org/latest/release-manifest.json` |
| profiles-v1.md L393 | Replica lag → `replica_lagging` |
| profiles-v1.md L399–414 | Profile table: private 127.0.0.1:27650 vs public 127.0.0.1:27651, TLS 1.3 :443, child-dispatch 8/4, edge limits |
| ops README L12 | Catch-up: >5 blocks behind or failed 2 min → `replica_lagging` |
| ops README L18 | "A replica orders nothing. Clients submit transactions to a validator." |
| Caddyfile L19, L31, L39, L41–43 | tls1.3; HSTS max-age 31536000; 64KB max body; reverse_proxy 127.0.0.1:8650; health_interval 5s |
| overview.md L69 | "Authenticated protocol mutation" table row |
| overview.md L110–111 | "The node rejects public or wildcard plaintext binds. Browser-facing deployments use a loopback node plus a TLS edge…" |
| methods.md L173 | consensus_v2_timeout_vote / shield_batch_finality share the finality gate |
| methods.md L274 | FastPay v2 framing: 64 KiB cap, per-IP token bucket, 128-connection ceiling, idle 300s |

Wallet proxy — `wallet-proxy/message-protocol.js` (2037 lines),
`wallet-proxy/server.js` (2158 lines):

| Lines | Content |
|-------|---------|
| message-protocol.js L6, L172 | X-Wing `ml_kem768_x25519` (hybrid ML-KEM-768 + X25519) |
| message-protocol.js L21 | MAX_ENVELOPE_RECIPIENTS = 64 |
| message-protocol.js L27–28 | XWING_PUBKEY_BYTES = 1216 (1184B ML-KEM-768 ek + 32B X25519 pk); XWING_CIPHERTEXT_BYTES = 1120 |
| message-protocol.js L39–45 | Domains: message-envelope, message-aad, xwing-wrap, message-key, cek-commit |
| message-protocol.js L1365 | XChaCha20-Poly1305 |
| server.js L71–75 | Default ALLOWED_ORIGINS loopback-only |
| server.js L76, L134–186 | WALLET_PROXY_API_TOKEN(S); parseProxyApiTokens (one source, principals 1–64 chars, tokens ≥32 bytes) |
| server.js L188+ | Non-loopback LISTEN_HOST requires tokens + ALLOWED_ORIGINS allowlist |
| server.js L686–807 | Per-principal mutation queue |

Classical crypto in adjacent subsystems (H28 — recorded, not hidden):

| Lines | Content |
|-------|---------|
| validator_receipt.rs L9–11 | `ed25519_dalek::VerifyingKey`; `k256::ecdsa` imports |
| validator_receipt.rs L96, L216–220 | Ed25519 / ECDSA verification of offline migration receipts ("grants no admission", header L1–2) |
| genesis_registry.rs L48–49 | secp256k1 / ed25519 fork master keys (comment; SHADOW_ONLY schema) |
| arc-conformance/src/lib.rs L6, L103–105, L193–199 | Ed25519 (ARC testnet chain 5042002 — a different chain) |
| consensus_cobalt/src/tests.rs L2008 | Test-only ed25519 negative case |
| wallet_wasm/src/unified_kdf.rs L416, L457, L485 | Nostr secp256k1 key material |
| vault_bridge_workflows.rs L2319 | CLI help text for a raw secp256k1 signature |
| Cargo.lock | ed25519-dalek / ecdsa / k256; ed25519-dalek and k256 are also direct node dependencies (crates/node/Cargo.toml:49–50). Dependency presence alone does not establish transport/session authentication usage. |

Discovery absence (H26 — full-tree greps on the checkout):

| Pattern | crates/*.rs | Verdict |
|---------|-------------|---------|
| kademlia | 0 | absent |
| libp2p | 0 | absent |
| gossip | 0 in crates/*.rs | absent from node code; whole-tree hits only in docs prose, ops/sol-live (Solana), tools/pfusdc-sol-capture (solana-gossip) |
| noise (protocol) | 0 | absent (English word only, in docs) |
| quic | 0 real | only the `set_quick_repair` substring at crates/storage/src/transactional.rs:3223 |

ML-KEM scope correction (H29): `ML_KEM_1024` KEM operations exist only
in `transport_session.rs` (L182, L207). The string ML-KEM also appears in
three shielded-spend scan-key comments — `crates/node/src/pq_pool_state.rs:66`,
`crates/wallet_wasm/src/lib.rs:1124`,
`crates/wallet_wasm/src/unified_kdf.rs:295` — and in the session-test
assertion at `crates/node/tests/keyed_profile_transport.rs:189`.
`X25519MLKEM768`: 0 hits tree-wide in Rust code.

## Live measurements (not source citations)

- `probe-log-20261207.md` (prep run 22:48–22:52 WIB + fresh re-probe
  appendix 22:58–22:59 WIB, both 2026-12-07) and
  `probe-status-rpc.json` / `probe-status-rpc-reprobe-20261207-2259.json`
  (full live `status` bodies).
- Live fleet at both probes: build `9f04bf2a` = v0.5.0-devnet2 (release
  target `9f04bf2a22c7b0e74ce927d20c91e9d18def6c16`, published
  2026-11-28T19:36:29Z) — pre-#568 by direct measurement.
- Prior-pack HEADs re-verified via GitHub API 2026-12-07 ~22:52 WIB:
  release-signing evidence pack `09864ffdfa1d13f0d040d89bcd8ecae8b84bbd7a`,
  network-architecture pack `0f7cc17902b1ce9efcdf157102948414f0020d50`
  (both verified:true, web-flow PGP).

## External standards

- NIST FIPS 204 (ML-DSA) — https://csrc.nist.gov/pubs/fips/204/final
- NIST FIPS 203 (ML-KEM) — https://csrc.nist.gov/pubs/fips/203/final
