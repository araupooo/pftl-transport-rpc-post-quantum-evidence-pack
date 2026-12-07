# Claim-to-evidence index — transport + RPC post-quantum readiness

Pinned commit: `044fc97918d8f4e367bbf77842b88c88ecd253ef`
(postfiatorg/postfiatl1v2, `main`, 2026-12-07T13:18:31Z).
Every claim carries exactly one label:

- **MEASURED** — established by a live probe, a harness run, or a `grep -n`
  / `git` command on the pinned checkout, with the date or output recorded.
- **COMPUTED-FROM-PUBLISHED** — derived by re-counting or re-deriving a
  published document (e.g. the committed inventory JSON).
- **SECONDARY** — taken from a document generated before the pin (its own
  metadata is the evidence; the pack did not re-measure it).
- **UNTESTABLE** — cannot be established from the available evidence;
  the reason is stated, not papered over.

Evidence shorthand: `H<n>` = harness check in `audit/harness.py`
(unedited output `audit/results/harness.log`, machine-readable
`audit/results/results.json`); `CIT` = `CITATIONS.md` (file:line + blob
SHA); `PROBE` = `probe-log-20261207.md`.

| ID | Claim | Label | Evidence |
|----|-------|-------|----------|
| C-1 | Pin is 044fc979 (#580, 7 Dec 13:18:31Z, parent d7559306) | MEASURED | H0; `git rev-parse HEAD`, `git log -1` |
| C-2 | #568 added the session/profile subsystem (149 files, +14640/−1473) | MEASURED | H0; `git show --stat 1d01597dc4c5` |
| C-3 | transport_session.rs did not exist at 3e0eeaff / 719b949a | MEASURED | H0; `git cat-file -e <pin>:crates/node/src/transport_session.rs` fails at both pins |
| C-4 | Validator sessions use ephemeral ML-KEM-1024 (aws-lc-rs) | MEASURED | H1, H2; CIT transport_session.rs:7, 182–183, 207 |
| C-5 | Session keys: HKDF-SHA384, AES-256-GCM, AAD=HELLO, strict sequence | MEASURED | H3, H4, H5; CIT transport_session.rs:69, 103–107, 128–151, 79–87 |
| C-6 | Session handshake authenticated by registered SLH link keys | MEASURED | H7, H12, H15, H17; CIT transport_session.rs:176–177, 206, 212, 219; transport_protocol.rs:74–148, 150–158; validator_profile.rs:14–17, 289–306 |
| C-7 | Sessions cover profile votes + certified batch to current-roster members only | MEASURED | H8, H9, H13, H14; CIT transport_runtime.rs:743–787, 2431–2432, 2471–2483, 4934–5001; validator_profile.rs:101–136, 233–257 |
| C-8 | Non-session topics remain plaintext. Legacy envelopes use ML-DSA-65; registered-profile link envelopes use SLH-DSA-SHA2-256s | MEASURED | H15, H19, H21, H22; CIT transport_protocol.rs:173–242, 352–370, 2605; transport_cli.rs:6–34; validator_profile.rs:15 |
| C-9 | No rekey / expiry / TTL in the session layer | MEASURED | H6; `grep -ciE 'rekey\|expir\|rotat'` = 0 on transport_session.rs |
| C-10 | Pooled sessions: cap 128, remove-then-reuse, check_peer on use | MEASURED | H8; CIT transport_runtime.rs:4934–5001 |
| C-11 | Reusing an open pooled session whose peer link changed fails that exchange and discards the session. A later call attempts a fresh handshake. A closed pooled stream can be replaced before this check; neither exactly one failure nor subsequent success is guaranteed | MEASURED | H8, H16; CIT transport_runtime.rs:4532–4535, 4959–4999; changes.rs:81–90 (code-path reading, not an executed simulation) |
| C-12 | Link keys have no Rotate mechanism (Remove + Admit only) | MEASURED | H16; CIT changes.rs:7–28, 81–90 |
| C-13 | new-devnet-accounts is opt-in, not default | MEASURED | H10; CIT crates/node/Cargo.toml:94 |
| C-14 | No shipped/production build enables new-devnet-accounts | MEASURED | H10; CIT rust-ci.yml:37; release-build.yml:39; feature only in `cargo test` lines (rust-ci.yml:42,47,53,55) |
| C-15 | Live fleet runs v0.5.0-devnet2 (build 9f04bf2a) | MEASURED | PROBE (prep 22:48 WIB + re-probe 22:58–22:59 WIB, 2026-12-07); probe-status-rpc.json |
| C-16 | Live fleet cannot run sessions (pre-#568) | MEASURED | PROBE + C-15 + C-2: build 9f04bf2a is the 28 Nov release, nine days before #568 merged |
| C-17 | Live replicas not ready at probe time (catch-up not running) | MEASURED | PROBE; `replica_ready=false`, tip 75460s old at 22:48, 76009s old at 22:59 |
| C-18 | Release channel manifest fetch failed (empty reply, five times) | MEASURED | PROBE; curl 52, HTTP 000, 0 B at 22:48, ~22:50, 22:54:51, and twice at 22:59 |
| C-19 | Raw TCP follower probe untestable from this environment | UNTESTABLE | PROBE §7 + appendix; sandbox policy block (verbatim 193-byte message); not a node failure |
| C-20 | No gossip / kademlia / libp2p / noise / QUIC layer in PFTL node code | MEASURED | H26; full-tree greps: 0 hits in crates/*.rs for each pattern (QUIC: only the `set_quick_repair` substring) |
| C-21 | Hello is unsigned (identity claim only) | MEASURED | H20; CIT transport_protocol.rs:1419–1449 (no sign/verify/auth in the body) |
| C-22 | Legacy envelope auth pinned to ML-DSA-65 | MEASURED | H21; CIT transport_protocol.rs:264, 372, 668, 680–685 |
| C-23 | No keepalive / peer scoring / eclipse protection in transport | MEASURED | H23, H24; 0 hits for both patterns in transport_runtime.rs; no-redial rule at transport_runtime.rs:5040 |
| C-24 | Quorum is (2n/3)+1 | MEASURED | H25; CIT crates/ordering_fast/src/lib.rs:343–351 |
| C-25 | RPC inventory is 177 methods (93/40/17/12/9/4/2; remote 114/63) | COMPUTED-FROM-PUBLISHED | H31; re-counted from docs/runbooks/rpc-method-inventory.json |
| C-26 | Inventory re-derived at the pin: counts match the committed inventory | MEASURED | H31; 108 distinct SDK constants all in inventory; 69 methods without SDK constant; all dispatch-arm names in inventory; zero inventory methods missing from dispatch files; postures and remote defaults re-counted from the inventory file itself — per-method exposure was not independently re-derived from dispatch/profile logic |
| C-27 | Inventory generated 2026-12-01 from e4be40e8, dirty tree | SECONDARY | Inventory JSON metadata: generated_utc 2026-12-01T10:04:43Z, git.revision e4be40e8cf03cd33dea9b61954d1c7ae6af8c369, git.dirty true |
| C-28 | fastswap_new_round_vote is the one unsigned remotely-enabled trigger | MEASURED | H32; CIT rpc_cli.rs:1282, 1391–1402, 4754; protocol_requests.rs:102, 1712–1719 |
| C-29 | consensus_v2_timeout_vote is finality-gated; vote itself durably signed | MEASURED | H33; CIT finality_view_recovery.rs:1, 433; methods.md:173 |
| C-30 | FastPay v2 is TLS 1.3 only, optional mTLS | MEASURED | H35; CIT fastpay_rpc_v2.rs:1045, 1059, 1068, 1038, 1300 |
| C-31 | No hybrid ML-KEM key exchange in FastPay v2 rustls config | MEASURED | H35; 0 hits for ML-KEM/X25519 in fastpay_rpc_v2.rs |
| C-32 | Public edge: Caddy TLS 1.3 :443 → HTTP edge 8650 → loopback rpc-serve | MEASURED | H34, H36, H37; CIT Caddyfile:19, 41–43; profiles-v1.md:399–414; RpcServeOptions rpc_cli.rs:94–138 |
| C-33 | Edge enforces per-address token bucket + 403 method_not_served_by_profile (writes refused by default) | MEASURED | H36; CIT rpc_http_edge.rs:119, 141–156, 511, 530, 784, 833; bounded opt-in `--allow-private-action-admission` serves private_action_submit/receipt (L117; test L738–752) — live switch value not established |
| C-34 | No API-key / bearer auth in node transport/RPC | MEASURED | H30; 0 hits in the node transport/RPC trees (adjacent hits documented: secret-name allowlist, research flag) |
| C-35 | Wallet proxy HAS token auth (≥32-byte tokens, principals, origin allowlist) | MEASURED | H40; CIT wallet-proxy/server.js:71–76, 134–186, 188+ |
| C-36 | Wallet X-Wing is ML-KEM-768 hybrid with X25519; validator sessions pure ML-KEM-1024 | MEASURED | H29, H38, H39; CIT message-protocol.js:6, 27–28, 172; transport_session.rs:7, 182, 207 |
| C-37 | No Ed25519 / ECDSA / secp256k1 authenticates transport sessions or RPC calls | MEASURED | H27; scoped grep, 0 hits (test files excluded; the two test-only "Ed25519" negative cases are recorded in H27) |
| C-38 | Classical Ed25519/ECDSA verification exists in validator receipts (offline, read-only RPC) | MEASURED | H28; CIT validator_receipt.rs:9–11, 96, 216–220; rpc_dispatch.rs:1697; transport_runtime.rs:1169 |
| C-39 | Release signing is ML-DSA-65-only (prior pack's subject, not this pack's) | SECONDARY | Prior pack: https://github.com/araupooo/pftl-release-signing-evidence-pack (HEAD 09864ffdfa1d…, verified 2026-12-07) |
| C-40 | Both prior pack HEADs are GitHub-verified web-flow (PGP) | MEASURED | PROBE §9; GitHub API 2026-12-07 ~22:52 WIB: release-signing 09864ffdfa1d…, netarch 0f7cc17902b1… (verified:true, reason:valid) |
| C-41 | FastPay quorum-ack durability path | UNTESTABLE | H35b; signed orders at dispatch verified (H35), apply-ack encoder exists (fastpay_rpc_v2.rs:602), but the quorum-ack persistence rule was not fully traced — not guessed |
| C-42 | 6-node devnet rehearsal script behaviour (runtime, not static matrix) | UNTESTABLE | Not run (too heavy for this environment); static matrix verified (H18: devnet-validator-profile-check:1320–1361) |
| C-43 | Session unit test passes; 3-node integration test flaky in both profiles: fails twice in debug (657.01 s, 634.94 s) and once in release (90.88 s; archived log `audit/results/cargo-keyed-profile-transport-release-20261208-fail.log`, recorded in memo F-8), passes twice in release (19.37 s, archived log; 20.06 s, current release log); cause unconfirmed | MEASURED | H11; audit/results/cargo-transport-session-unit.log (1 passed, 0 failed); audit/results/cargo-keyed-profile-transport.log and cargo-keyed-profile-transport-retry.log (FAILED in debug, 657.01 s and 634.94 s, exit 101); audit/results/cargo-keyed-profile-transport-release-20261207-pass.log (ok in release, 19.37 s, exit 0); audit/results/cargo-keyed-profile-transport-release-20261208-fail.log (FAILED in release, 90.88 s, exit 101, 2026-12-08); audit/results/cargo-keyed-profile-transport-release.log (ok in release, 20.06 s, exit 0, 2026-12-08) |
| C-44 | Public edge negotiated TLS group / hybrid-ML-KEM support | UNTESTABLE | Caddyfile.public-rpc:17–20 pins `protocols tls1.3` only and specifies no key-exchange groups; saved probes record no negotiated TLS group and do not identify the deployed Caddy/Go crypto implementation; FastPay's classical rustls config (C-31) is a separate, MEASURED finding and does not establish the edge's posture; gap G-9 |

## Label split

| Label | Count |
|-------|-------|
| MEASURED | 37 (C-1–C-18, C-20–C-24, C-26, C-28–C-38, C-40, C-43) |
| COMPUTED-FROM-PUBLISHED | 1 (C-25) |
| SECONDARY | 2 (C-27, C-39) |
| UNTESTABLE | 4 (C-19, C-41, C-42, C-44) |
| **Total** | **44** |

Note: C-26 is MEASURED (the re-derivation ran at the pin), while C-25
is COMPUTED-FROM-PUBLISHED (the tallies re-counted from the committed
JSON). C-27 is SECONDARY (the inventory's own generation metadata).
C-44 is UNTESTABLE: the Caddy edge's negotiated TLS group was not
established by any probe or config in this pack, and must not be read
off FastPay's separate MEASURED finding (C-31).
