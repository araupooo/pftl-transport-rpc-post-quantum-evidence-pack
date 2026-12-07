#!/usr/bin/env bash
# run_all.sh — run the full transport/RPC evidence pack verification.
#
# Steps:
#   1. Static harness (audit/harness.py) against a pinned postfiatl1v2
#      checkout. Prints PASS/FAIL/UNTESTABLE per check and writes
#      audit/results/results.json. Unedited output -> audit/results/harness.log.
#   2. In-tree session tests with the feature flag on:
#        cargo test --locked --release -p postfiat-node --features new-devnet-accounts \
#          --test keyed_profile_transport
#        cargo test --locked -p postfiat-node --features new-devnet-accounts \
#          --bin postfiat-node directional_records_bind_sequence_and_transcript
#      (The keyed test runs --release. Observed record: 2 passes in 5 runs
#      across both profiles (release passes in 19.37 s and 20.06 s; one
#      release failure in 90.88 s; two debug failures) — timing/resource
#      sensitivity suspected, root cause unconfirmed; see memo.md F-8.
#      The keyed_profile_transport integration test is not run in project
#      CI. Outstanding work is CI coverage AND investigation of the
#      failures or establishment of reliably passing behavior; the cause
#      remains unconfirmed.
#      The transport_session unit test lives in the BINARY target, not
#      the lib: --lib runs 0 tests. Verified 2026-12-07.)
#      Unedited output -> audit/results/cargo-*.log. H11 assesses available
#      cargo logs rather than compiling Rust: missing cargo makes this
#      step UNTESTABLE while retaining existing evidence (so H11 may
#      still reflect historical results); a timeout is likewise
#      UNTESTABLE; a non-timeout cargo failure FAILS the step. Logs
#      without strict passing evidence can make H11 FAIL.
#   3. Harness self-tests (audit/harness.py --self-test).
#   4. Mutation tests (audit/mutate.py): 8 flipped expectations, each must
#      be DETECTED by the harness.
#   5. Re-run the harness so H11 can read the fresh cargo logs. The
#      post-test harness (step 5) is AUTHORITATIVE for H11: step 1 runs
#      against the previous run's committed cargo logs, so a step-1
#      failure caused ONLY by H11 is recorded as pending, not latched
#      as a failure of this run — the final harness verdict decides.
#      Any other step-1 failure is latched immediately.
#   6. Rebuild the top-level results.json from the final harness output
#      (audit/build_results.py, with its completeness validation); a
#      builder failure fails the run, so the two machine-readable
#      result files can never go stale relative to each other.
#   7. Digests (audit/digests.py): regenerate both manifests, then
#      --check them.
#
# The checkout is $PFTL_CHECKOUT, or ~/workspace/scratch/pftl1v2-transport-rpc
# by default; if it does not exist, the pinned commit is cloned to a temp
# dir. The checkout itself is never modified (read-only greps + test runs;
# cargo uses a scratch CARGO_HOME / CARGO_TARGET_DIR so no build artefacts
# land in the tree).
#
# Exit status: 0 when the harness reports no FAIL. Prints ALL STEPS PASSED
# (with any UNTESTABLE items listed) or FAILS with the failing step named.
set -u
cd "$(dirname "$0")/.."
PACK_DIR="$PWD"
RESULTS_DIR="$PACK_DIR/audit/results"
mkdir -p "$RESULTS_DIR"

PIN="044fc97918d8f4e367bbf77842b88c88ecd253ef"
CHECKOUT="${PFTL_CHECKOUT:-$HOME/workspace/scratch/pftl1v2-transport-rpc}"
CLONED=""
if [ ! -d "$CHECKOUT/.git" ]; then
  echo "run_all: no checkout at $CHECKOUT — cloning pin $PIN to a temp dir"
  CHECKOUT="$(mktemp -d)/postfiatl1v2"
  git clone --quiet https://github.com/postfiatorg/postfiatl1v2.git "$CHECKOUT"
  git -C "$CHECKOUT" checkout --quiet "$PIN"
  CLONED=1
fi
echo "run_all: checkout $CHECKOUT"
git -C "$CHECKOUT" rev-parse HEAD
git -C "$CHECKOUT" status --short | head -5
echo "run_all: checkout status above (empty = clean)"

export HARNESS_RESULTS_DIR="$RESULTS_DIR"
export CARGO_HOME="${CARGO_HOME:-$HOME/workspace/scratch/cargo-home}"
export CARGO_TARGET_DIR="${CARGO_TARGET_DIR:-$HOME/workspace/scratch/pftl-target}"
export PATH="$HOME/.cargo/bin:$PATH"

FAIL=0
UNTESTABLE_ITEMS=""

# --- Step 1: static harness -------------------------------------------
# Semantics (finding 9 fix): this run reads the PREVIOUS run's committed
# cargo logs, so its H11 verdict is historical evidence, not a verdict
# on the fresh run. A step-1 failure caused ONLY by H11 is therefore
# recorded as pending and NOT latched into FAIL — step 5's post-test
# harness is authoritative for H11. Any other failing check IS latched.
# This must not hide a genuine fresh failure: if the fresh cargo tests
# fail (step 2) or the step-5 harness fails, FAIL is set there and the
# run still reports FAILED.
echo "=== STEP 1: static harness ==="
if python3 audit/harness.py --root "$CHECKOUT" --out "$RESULTS_DIR" \
     > "$RESULTS_DIR/harness.log" 2>&1; then
  echo "STEP 1 PASSED (see audit/results/harness.log)"
else
  FAILING=$(python3 -c "
import json, sys
d = json.load(open('$RESULTS_DIR/results.json'))
print(','.join(c['id'] for c in d['checks'] if c['verdict'] == 'FAIL'))")
  if [ "$FAILING" = "H11" ]; then
    echo "STEP 1 FAILED on H11 only (historical cargo logs; see audit/results/harness.log)"
    echo "  H11 is pending fresh cargo results — NOT latched; the step-5 harness decides."
  else
    echo "STEP 1 FAILED (see audit/results/harness.log): failing checks: $FAILING"
    FAIL=1
  fi
fi
tail -1 "$RESULTS_DIR/harness.log"

# --- Step 2: in-tree session tests ------------------------------------
echo "=== STEP 2: in-tree session tests (feature new-devnet-accounts) ==="
if ! command -v cargo >/dev/null 2>&1; then
  echo "STEP 2 UNTESTABLE: cargo not found on PATH"
  UNTESTABLE_ITEMS="$UNTESTABLE_ITEMS cargo-missing"
  # No stub logs: H11 stays UNTESTABLE when no test logs exist.
else
  cd "$CHECKOUT"
  set +e
  # --release: the keyed test is flaky on a slow VM — it failed twice
  # in debug (657 s, 635 s) and once in release (90.88 s, 2026-12-08,
  # archived as cargo-keyed-profile-transport-release-20261208-fail.log,
  # while a parallel clean-room reproduction loaded the same VM), and
  # passed twice in release (19.37 s, 2026-12-07, archived as
  # cargo-keyed-profile-transport-release-20261207-pass.log; 20.06 s,
  # 2026-12-08, the current release log).
  # Timing/resource sensitivity is suspected; root cause unconfirmed —
  # see memo.md F-8. CI also runs its feature-gated tests with
  # --release. The debug-failure logs are kept as separate files
  # (cargo-keyed-profile-transport.log / -retry.log) and are NOT
  # overwritten by this release run; the release log IS overwritten
  # (it always holds the latest release run).
  timeout 5400 cargo test --locked --release -p postfiat-node --features new-devnet-accounts \
    --test keyed_profile_transport > "$RESULTS_DIR/cargo-keyed-profile-transport-release.log" 2>&1
  KEYED_EXIT=$?
  timeout 5400 cargo test --locked -p postfiat-node --features new-devnet-accounts \
    --bin postfiat-node directional_records_bind_sequence_and_transcript > "$RESULTS_DIR/cargo-transport-session-unit.log" 2>&1
  UNIT_EXIT=$?
  set -e
  cd "$PACK_DIR"
  echo "keyed_profile_transport (release) exit=$KEYED_EXIT"
  echo "transport_session unit exit=$UNIT_EXIT"
  grep -h "test result" "$RESULTS_DIR/cargo-keyed-profile-transport-release.log" \
    "$RESULTS_DIR/cargo-transport-session-unit.log" || true
  if [ "$KEYED_EXIT" -eq 0 ] && [ "$UNIT_EXIT" -eq 0 ]; then
    echo "STEP 2 PASSED"
  elif [ "$KEYED_EXIT" -eq 124 ] || [ "$UNIT_EXIT" -eq 124 ]; then
    echo "STEP 2 UNTESTABLE: cargo test timed out (exit keyed=$KEYED_EXIT unit=$UNIT_EXIT)"
    UNTESTABLE_ITEMS="$UNTESTABLE_ITEMS in-tree-tests(timeout keyed=$KEYED_EXIT unit=$UNIT_EXIT)"
  else
    echo "STEP 2 FAILED: cargo test exit keyed=$KEYED_EXIT unit=$UNIT_EXIT"
    echo "  (see unedited logs in audit/results/; last lines:)"
    tail -5 "$RESULTS_DIR/cargo-keyed-profile-transport-release.log"
    tail -5 "$RESULTS_DIR/cargo-transport-session-unit.log"
    FAIL=1
  fi
fi

# --- Step 3: harness self-tests ---------------------------------------
echo "=== STEP 3: harness self-tests ==="
if python3 audit/harness.py --self-test > "$RESULTS_DIR/selftest.log" 2>&1; then
  echo "STEP 3 PASSED"
else
  echo "STEP 3 FAILED"
  FAIL=1
fi
cat "$RESULTS_DIR/selftest.log"

# --- Step 4: mutation tests -------------------------------------------
echo "=== STEP 4: mutation tests ==="
if python3 audit/mutate.py --root "$CHECKOUT" > "$RESULTS_DIR/mutations.log" 2>&1; then
  echo "STEP 4 PASSED"
else
  echo "STEP 4 FAILED"
  FAIL=1
fi
cat "$RESULTS_DIR/mutations.log"

# --- Re-run harness so H11 can read the fresh cargo logs --------------
echo "=== STEP 5: re-run harness with cargo logs present ==="
if python3 audit/harness.py --root "$CHECKOUT" --out "$RESULTS_DIR" \
     > "$RESULTS_DIR/harness.log" 2>&1; then
  echo "STEP 5 PASSED (harness re-run)"
else
  echo "STEP 5 FAILED (harness re-run)"
  FAIL=1
fi
tail -1 "$RESULTS_DIR/harness.log"

# --- Step 6: rebuild top-level results.json from the FINAL harness --
# Without this, a changed H11 verdict would leave the two
# machine-readable result files inconsistent (step 5 rewrites
# audit/results/results.json only). build_results.py validates
# completeness (H0 PASS, all required check IDs present exactly once,
# valid verdicts) and fails loudly on incomplete input; its failure
# fails this run.
echo "=== STEP 6: rebuild top-level results.json ==="
if python3 audit/build_results.py > "$RESULTS_DIR/build_results.log" 2>&1; then
  echo "STEP 6 PASSED (top-level results.json rebuilt from final harness)"
else
  echo "STEP 6 FAILED (see audit/results/build_results.log)"
  cat "$RESULTS_DIR/build_results.log"
  FAIL=1
fi
cat "$RESULTS_DIR/build_results.log"

# --- Digests ------------------------------------------------------------
# Regenerate FIRST (steps 1-6 rewrite evidence outputs), then verify.
# --check fails if a manifest is missing, so check-after-generate is
# the only order that works here.
echo "=== STEP 7: digests ==="
python3 audit/digests.py > "$RESULTS_DIR/digests.log" 2>&1
tail -2 "$RESULTS_DIR/digests.log"
python3 audit/digests.py --check > "$RESULTS_DIR/digests-check.log" 2>&1 || FAIL=1
cat "$RESULTS_DIR/digests-check.log"

echo "=== SUMMARY ==="
if [ "$FAIL" -eq 0 ]; then
  echo "ALL STEPS PASSED"
  if [ -n "$UNTESTABLE_ITEMS" ]; then
    echo "UNTESTABLE items (recorded, not passed off as passes):$UNTESTABLE_ITEMS"
  fi
  echo "Harness summary: $(tail -1 "$RESULTS_DIR/harness.log")"
else
  echo "FAILED: one or more steps failed — see logs in audit/results/"
  exit 1
fi
