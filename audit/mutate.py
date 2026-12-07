#!/usr/bin/env python3
"""Mutation tests for the transport/RPC harness.

For each of 8 mutations, hardlink-copies the pinned checkout to a temp
dir, flips one source fact the harness is supposed to catch, runs the
harness with the pin check skipped (HARNESS_SKIP_PIN=1 — the mutation
itself changes a blob, so the pin check would stop the run before the
target check), and requires the target check to come back FAIL.

A mutation the harness does NOT catch is a harness bug: exit 1 and name it.
The real checkout is never modified: the mutated file's hardlink is
broken (unlink + rewrite) before editing, and the temp dir is deleted.

Usage: python3 mutate.py --root /path/to/postfiatl1v2
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile

MUTATIONS = [
    # (id, file, old, new, check that must FAIL)
    ("M1", "crates/node/src/transport_session.rs",
     "postfiat-validator-session-mlkem1024-v1",
     "postfiat-validator-session-mlkem768-v1", "H1"),
    ("M2", "crates/node/src/transport_session.rs",
     "DecapsulationKey::generate(&kem::ML_KEM_1024)",
     "DecapsulationKey::generate(&kem::ML_KEM_768)", "H2"),
    ("M3", "crates/node/src/transport_session.rs",
     "pub(super) const HELLO: &str",
     "// rekey schedule: rotate the session key every hour\npub(super) const HELLO: &str",
     "H6"),
    ("M4", "crates/ordering_fast/src/lib.rs",
     "Ok((doubled / 3) + 1)", "Ok((doubled / 2) + 1)", "H25"),
    ("M5", "crates/rpc_sdk/src/protocol_requests.rs",
     '"fastswap_new_round_vote"', '"fastswap_new_round_votex"', "H31"),
    ("M6", "crates/node/src/fastpay_rpc_v2.rs",
     ".with_protocol_versions(&[&rustls::version::TLS13])",
     ".with_protocol_versions(&[&rustls::version::TLS12])", "H35"),
    ("M7", "crates/node/src/rpc_http_edge.rs",
     '"method_not_served_by_profile",', '"method_not_served",', "H36"),
    ("M8", ".github/workflows/rust-ci.yml",
     "cargo build --locked --release -p postfiat-node --bin postfiat-node",
     "cargo build --locked --release -p postfiat-node --features new-devnet-accounts --bin postfiat-node",
     "H10"),
]


def run_one(root, mutation):
    mid, rel, old, new, want = mutation
    # Temp dir MUST be on the same filesystem as the checkout for
    # hardlinks (cp -al); /tmp is a separate tmpfs here, so prefer the
    # workspace scratch area when it exists and fall back to the system
    # temp dir (clean runners have no workspace scratch).
    scratch = os.path.expanduser("~/workspace/scratch")
    if not os.path.isdir(scratch):
        scratch = None
    tmp = tempfile.mkdtemp(prefix="pftl-mutate-", dir=scratch)
    try:
        # Hardlink copy of the checkout (cheap; no ownership preservation
        # — the files are root-owned and chown is not permitted here).
        # .git is not needed: mutation runs skip the pin check (H0).
        cp = subprocess.run(["cp", "-rl", root + "/.", tmp],
                            capture_output=True, text=True)
        if cp.returncode != 0:
            return mid, "SETUP-FAIL", "cp -rl failed: %s" % cp.stderr[:300]
        shutil.rmtree(os.path.join(tmp, ".git"), ignore_errors=True)
        target = os.path.join(tmp, rel)
        with open(target, encoding="utf-8") as f:
            body = f.read()
        if old not in body:
            return mid, "SETUP-FAIL", "old text not found in %s" % rel
        # Break the hardlink before writing so the real checkout is untouched.
        os.unlink(target)
        with open(target, "w", encoding="utf-8") as f:
            f.write(body.replace(old, new, 1))
        env = dict(os.environ, HARNESS_SKIP_PIN="1")
        here = os.path.dirname(os.path.abspath(__file__))
        proc = subprocess.run(
            [sys.executable, os.path.join(here, "harness.py"),
             "--root", tmp, "--out", os.path.join(tmp, "results")],
            capture_output=True, text=True, env=env, timeout=600)
        try:
            with open(os.path.join(tmp, "results", "results.json")) as f:
                results = json.load(f)
        except Exception as e:  # noqa: BLE001
            return mid, "SETUP-FAIL", "no results.json: %s; stderr=%s" % (e, proc.stderr[:300])
        got = {c["id"]: c["verdict"] for c in results["checks"]}
        if got.get(want) == "FAIL":
            return mid, "DETECTED", "%s -> FAIL as expected" % want
        return mid, "MISSED", "%s verdict is %s (expected FAIL)" % (
            want, got.get(want))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=os.environ.get(
        "PFTL_CHECKOUT",
        os.path.expanduser("~/workspace/scratch/pftl1v2-transport-rpc")))
    args = ap.parse_args(argv)
    root = os.path.abspath(os.path.expanduser(args.root))
    detected = 0
    for m in MUTATIONS:
        mid, verdict, detail = run_one(root, m)
        print("%s %s %s" % (mid, verdict, detail))
        if verdict == "DETECTED":
            detected += 1
    print("MUTATIONS: %d/%d DETECTED" % (detected, len(MUTATIONS)))
    return 0 if detected == len(MUTATIONS) else 1


if __name__ == "__main__":
    sys.exit(main())
