# PFTL Transport and RPC Post-Quantum Evidence Pack

An evidence pack assessing post-quantum readiness across every
node-to-node transport and RPC endpoint of postfiatl1v2, against one
explicitly pinned commit — with a runnable verdict harness, unedited
output, a severity-ranked migration memo, a claim-to-evidence index, a
rendered results page, and clean-runner CI.

## Headline result

**The quantum-resistant transport exists in the tree and nowhere else.**
PR #568 implements ML-KEM-1024 validator sessions (ephemeral keys,
HKDF-SHA384, AES-256-GCM, SLH link-key authentication). The session
unit test passes (`directional_records_bind_sequence_and_transcript`)
and the 3-node session integration test (`keyed_profile_transport`) is
**flaky on this VM**: it passed twice in release builds (1 passed,
19.37 s, 7 Dec; 1 passed, 20.06 s, 8 Dec) and failed once in release (90.88 s, 8 Dec, while a
parallel clean-room reproduction loaded the same VM) and twice in
debug builds (Broken pipe after a 153 s-stale catch-up in both); all
three failures share the identical Broken-pipe signature. The earlier
passing release log is archived as
`audit/results/cargo-keyed-profile-transport-release-20261207-pass.log`.
Timing/resource sensitivity is suspected but the root cause is
unconfirmed, recorded honestly in `memo.md` F-8 with the unedited logs
in `audit/results/cargo-*.log`. The session
layer is feature-gated opt-in and **no production build enables it**,
and the live fleet still runs the pre-#568 release (v0.5.0-devnet2,
build `9f04bf2a`, measured live 2026-12-07). What is actually deployed today: plaintext legacy
transport with ML-DSA-65 envelopes and an unsigned hello. FastPay v2's
rustls config is classical TLS 1.3 (pinned-source finding, conditional
on that listener being enabled — no saved probe identifies a FastPay
listener), so traffic on it, if enabled, would be
harvest-now-decrypt-later exposed. The public edge's negotiated key
exchange is UNTESTABLE from this evidence (its Caddyfile pins TLS 1.3
only; see `memo.md` F-1 and claim C-44). The plaintext path is
observable by anyone on it and its unsigned hello can be spoofed; a
modified signed envelope fails verification. The top recommendations are a hybrid KEM in the
FastPay rustls config, an authenticated hello (or session coverage for
the remaining topics), and shipping the session layer in a release
build. See `memo.md` for the full decision memo (findings F-1–F-8) and
`claim-index.md` for the claim-to-evidence index (C-1–C-44).

## Two premise facts (read first)

1. **Release signing is NOT this pack's subject.** Release signing is
   ML-DSA-65-only and is covered by the prior release-signing pack
   (https://github.com/araupooo/pftl-release-signing-evidence-pack).
   This pack assesses transport + RPC only and cites that pack for the
   release channel.
2. **The session layer is dead code in production.** `new-devnet-accounts`
   is not a default feature (`crates/node/Cargo.toml:94`); the
   production node is built without it in both `rust-ci.yml:37` and
   `release-build.yml:39` — only `cargo test` runs enable it. The
   deployed fleet runs v0.5.0-devnet2 (build `9f04bf2a`, measured live
   2026-12-07), which predates PR #568. ML-KEM-1024 sessions are
   implemented + tested, but no shipped binary contains them. Every
   session verdict in this pack carries this qualifier.

## Pinned sources

| Item | Value |
|------|-------|
| Repo | `postfiatorg/postfiatl1v2`, `main` |
| Pinned commit | [`044fc97918d8f4e367bbf77842b88c88ecd253ef`](https://github.com/postfiatorg/postfiatl1v2/commit/044fc97918d8f4e367bbf77842b88c88ecd253ef) (#580, 2026-12-07T13:18:31Z) |
| Session layer added by | #568 (`1d01597dc4c5`, 149 files, 2026-12-07T10:29:02Z) |
| Published release probed | `v0.5.0-devnet2` (2026-11-28T19:36:29Z, target `9f04bf2a22c7b0e74ce927d20c91e9d18def6c16`) |
| Standards | NIST FIPS 203 (ML-KEM), FIPS 204 (ML-DSA) |
| Harness | Python 3 stdlib only (`audit/harness.py`) — no pip deps, no network |

## Contents

| Component | File(s) |
|-----------|---------|
| Decision memo (decisions, findings F-1–F-8, measurements, gaps) | [memo.md](memo.md) |
| Claim-to-evidence index (C-1–C-44) | [claim-index.md](claim-index.md) |
| Source citations (file:line + full blob SHA) | [CITATIONS.md](CITATIONS.md) |
| Endpoint inventory (P2P, gossip absence, topics, RPC, FastPay, edge, wallet proxy) | [reports/inventory.md](reports/inventory.md) |
| Per-endpoint failure modes | [reports/failure-modes.md](reports/failure-modes.md) |
| Untestable gaps | [reports/gap-analysis.md](reports/gap-analysis.md) |
| Runnable harness (42 checks H0–H40) | [audit/harness.py](audit/harness.py) |
| Harness outputs (unedited) | [audit/results/results.json](audit/results/results.json), [audit/results/harness.log](audit/results/harness.log) |
| In-tree session test logs (unedited) | [audit/results/cargo-*.log](audit/results/) |
| Digest manifest (SHA-256 of every stable pack file outside `audit/results/`, full 64-hex) | [audit/results/digests.sha256](audit/results/digests.sha256) |
| Evidence digest manifest (SHA-256 of the finalized evidence outputs in `audit/results/`, full 64-hex) | [audit/results/evidence.sha256](audit/results/evidence.sha256) |
| Live probe log + full status bodies | [probe-log-20261207.md](probe-log-20261207.md), [probe-status-rpc.json](probe-status-rpc.json), [probe-status-rpc-reprobe-20261207-2259.json](probe-status-rpc-reprobe-20261207-2259.json) |
| Public results page | [index.html](index.html) |
| Machine-readable verdicts | [results.json](results.json) |
| Provenance (pin, blob SHAs, tool versions, run date) | [provenance.json](provenance.json) |
| Clean-runner CI | [.github/workflows/reproduce.yml](.github/workflows/reproduce.yml) |

## Verdict summary (harness, pinned checkout)

42 checks: **41 PASS, 0 FAIL, 1 UNTESTABLE**.

- **H11** (in-tree session tests) — **PASS**: the session unit test
  passes, and the 3-node `keyed_profile_transport` integration test
  passed its latest release run (20.06 s, 2026-12-08). It also passed
  once in release on 7 Dec (19.37 s; archived log) and failed once in
  release between those passes (90.88 s, Broken pipe — the same
  signature as the two debug failures; archived log `audit/results/cargo-keyed-profile-transport-release-20261208-fail.log`). The test is flaky in both
  profiles (2 passes in 5 runs); cause unconfirmed — timing/resource
  sensitivity suspected, see
  `memo.md` F-8. The unedited logs
  for all runs are in `audit/results/cargo-*.log`.
- **H35b** (FastPay quorum-ack durability path) — UNTESTABLE: signed
  orders at dispatch are verified, the apply-ack encoder exists, but the
  quorum-ack persistence rule was not fully traced. Not guessed.

Mutation tests: **8/8 DETECTED** (`audit/mutate.py` — each flipped
source fact makes its harness check FAIL).
Claim labels: 37 MEASURED, 1 COMPUTED-FROM-PUBLISHED, 2 SECONDARY,
4 UNTESTABLE (see `claim-index.md`).
RPC inventory re-derivation: **counts match** the committed inventory
— 177 methods (93/40/17/12/9/4/2; remote 114/63); 108 distinct SDK
constants, all in the inventory. Postures and remote defaults were
re-counted from the inventory file itself, not independently re-derived
from dispatch/profile logic (see H31).

## How to reproduce

```bash
git clone <this repo>
cd <this repo>
bash audit/clean_reproduce.sh
# Clones the pinned postfiatl1v2 commit to a fresh temp dir, verifies
# HEAD + blob SHAs, runs the harness, and prints REPRODUCIBLE when the
# verdicts match the committed results. No credentials needed.

bash audit/run_all.sh
# Full local run: static harness + in-tree session tests with the
# feature flag on + harness self-tests + mutation tests + digests.
# Needs a Rust toolchain (repo pins 1.95.0) and network for crates.io
# on first build. Uses a scratch CARGO_HOME / CARGO_TARGET_DIR so the
# checkout stays clean. Prints ALL STEPS PASSED (with any UNTESTABLE
# items listed) or names the failing step.
```

Or run the CI workflow (`.github/workflows/reproduce.yml`), which does
the clean-room reproduction on a fresh runner. CI run URL: recorded in
`provenance.json` after the first run on the published repo.

## The live-write block (stated directly)

The public edge returns 403 `method_not_served_by_profile` for write
methods (`crates/node/src/rpc_http_edge.rs:530`). On the public profile,
write methods are refused by default, before any work is done — with
one explicit bounded opt-in: `--allow-private-action-admission` serves
`private_action_submit` / `private_action_receipt`
(`rpc_http_edge.rs:117`, `edge_serves_method`; the test enables the
switch and verifies HTTP 200 plus forwarding at L738–752). Any live
verification of a write method against the public endpoints will hit
this 403 unless that switch is enabled; that is the documented
behaviour of the profile, not a probe failure. The live value of the
switch is not established by the saved probes. The fleet is also
currently degraded (replicas not ready,
catch-up not running, tip 76009s old at last probe), so healthz returns
503 on both hosts.

## Separation of evidence kinds

- **Source findings** — pinned files, cited by path and line, verified
  with `grep -n` on the pinned checkout (`CITATIONS.md`).
- **Harness measurements** — `audit/results/` (checks H0–H40).
- **Simulations** — none in this pack. The rekey/expiry analysis is a
  code-path reading, labelled as such in `memo.md` F-4.
- **Live probes** — `probe-log-20261207.md` (prep run 2026-12-07
  22:48–22:52 WIB + fresh re-probe 22:58–22:59 WIB).
- **Untestable gaps** — raw TCP follower probes (policy-blocked),
  release channel (empty reply ×5), FastPay quorum-ack durability,
  6-node devnet rehearsal (not run). Labelled UNTESTABLE, not asserted.

## Corrections to the research draft (found during verification)

The build re-verified every research citation against the checkout and
found four corrections, all incorporated here:

1. SDK constants are **108** distinct `METHOD_*` values, not 103; 69
   inventory methods lack an SDK constant, not 74. Drift verdict
   unchanged (zero).
2. The `receipts` RPC dispatch is `rpc_dispatch.rs:1697`, not 1713.
3. ML-KEM string mentions also exist in three shielded-spend scan-key
   comments (`pq_pool_state.rs:66`, `wallet_wasm/src/lib.rs:1124`,
   `wallet_wasm/src/unified_kdf.rs:295`); the KEM *operations* exist
   only in `transport_session.rs`.
4. Several research-draft paths were wrong and are corrected in
   `CITATIONS.md` (protocol_requests under `crates/rpc_sdk/src`,
   profiles under `docs/specs`, Caddyfile/README under
   `ops/validator-rpc`, overview/methods under `docs/rpc`, wallet proxy
   at the repo root).

## Prior work (integrated, not recreated)

- **Release-signing evidence pack** (public repo):
  https://github.com/araupooo/pftl-release-signing-evidence-pack
  (HEAD `09864ffdfa1d13f0d040d89bcd8ecae8b84bbd7a`, verified 2026-12-07).
  Release signing is ML-DSA-65-only; cited here for the release channel.
- **Network-architecture evidence pack** (public repo):
  https://github.com/araupooo/pftl-network-architecture-pack
  (HEAD `0f7cc17902b1ce9efcdf157102948414f0020d50`, verified 2026-12-07).
  The per-topic transport picture builds on its mapping; the session
  layer, the inventory re-derivation, and the live fleet measurements
  are new here.

## Signing method

Commits to this pack's repo are made through the GitHub web flow and
signed by GitHub's PGP key (verified:true, reason:valid), as with the
two prior packs (both re-verified 2026-12-07 ~22:52 WIB).

## Environment and provenance

Pack built 2026-12-07 (WIB), Python 3.12.3, Linux VM, Rust 1.95.0
(repo-pinned toolchain). See `provenance.json` for the pin, blob SHAs,
probe-log reference, tool versions, and run date. All measurements were
taken live from the primary sources listed in `claim-index.md` at run
time; raw retrievals are saved under this repo with SHA-256 digests in
`audit/results/digests.sha256` (stable pack files) and
`audit/results/evidence.sha256` (finalized evidence outputs in
`audit/results/`).

## Source vocabulary in unedited logs

Two strings in the unedited cargo logs come from the pinned source's
own vocabulary, not from this pack: the `postfiat-node` CLI has a
`tasknode-bind` subcommand ("signs the one-time Task Node challenge",
printed in the binary's usage text), so
`audit/results/cargo-keyed-profile-transport.log:721–722` and
`cargo-keyed-profile-transport-retry.log:79–80` contain those words.
The same usage text also appears in the release-failure log,
`audit/results/cargo-keyed-profile-transport-release-20261208-fail.log:78–79`
(the failed run prints the same usage on panic), for the same reason.
The logs are unedited cargo output and are kept as-is; the strings
identify the source's own subcommand, not this pack's framing. No task
ID or reward value appears anywhere in the pack: digest manifests
record relative paths only, and the H26 gossip evidence is summarized
by top-level directory rather than listing source filenames.
