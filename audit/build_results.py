#!/usr/bin/env python3
"""Build the top-level results.json from audit/results/results.json.

Machine-readable per-endpoint verdicts: each endpoint group aggregates
its harness checks (PASS if all PASS, UNTESTABLE if any UNTESTABLE and
none FAIL, FAIL otherwise). Regenerate after every harness run:
    python3 audit/build_results.py

Validation (fail loudly, exit non-zero, never emit a partial PASS):
H0 must be present and PASS; every required check ID must be present
exactly once; every verdict must be PASS/FAIL/UNTESTABLE; every input
check ID must be a known ID (H0-H40 plus H35b) — an unknown or
malformed ID fails generation. Incomplete input fails generation
rather than producing PASS endpoints.
"""
import json
import os
import sys

PACK_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HARNESS_RESULTS = os.path.join(PACK_DIR, "audit", "results", "results.json")

GROUPS = [
    ("session_transport", "ML-KEM-1024 validator sessions",
     ["H1", "H2", "H3", "H4", "H5", "H6", "H7", "H8", "H9", "H10", "H11"]),
    ("profile_roster", "Validator profile / roster / governance",
     ["H12", "H13", "H14", "H15", "H16", "H17", "H18"]),
    ("legacy_transport", "Legacy plaintext transport + envelopes",
     ["H19", "H20", "H21", "H22", "H23", "H24", "H25"]),
    ("discovery_gossip", "Discovery / gossip (absence)",
     ["H26"]),
    ("classical_crypto", "Classical crypto scope",
     ["H27", "H28", "H29", "H30"]),
    ("rpc_inventory", "RPC method inventory + vote RPCs + serve options",
     ["H31", "H32", "H33", "H34"]),
    ("fastpay_v2", "FastPay v2 TLS + signed orders",
     ["H35", "H35b"]),
    ("public_edge_profiles", "Public edge + RPC profiles",
     ["H36", "H37"]),
    ("wallet_proxy", "Wallet proxy (X-Wing + token auth)",
     ["H38", "H39", "H40"]),
]


VALID_VERDICTS = {"PASS", "FAIL", "UNTESTABLE"}


def fail(msg):
    print("build_results: ERROR: %s" % msg, file=sys.stderr)
    return 1


def main():
    with open(HARNESS_RESULTS) as f:
        harness = json.load(f)
    checks = harness["checks"]
    ids = [c["id"] for c in checks]
    # H0 is the pinned-commit / blob-SHA gate: every endpoint verdict is
    # meaningless if the harness did not run against the pinned source.
    # Missing H0, a non-PASS H0, a missing or duplicated required check
    # ID, or an invalid verdict must FAIL generation outright — a
    # silently filtered-out check must never become an endpoint PASS.
    dupes = sorted({i for i in ids if ids.count(i) > 1})
    if dupes:
        return fail("duplicate check IDs in harness results: %s" %
                    ", ".join(dupes))
    by_id = {c["id"]: c for c in checks}
    for c in checks:
        if c["verdict"] not in VALID_VERDICTS:
            return fail("check %s has invalid verdict %r (expected one of "
                        "PASS/FAIL/UNTESTABLE)" % (c["id"], c["verdict"]))
    if "H0" not in by_id:
        return fail("H0 missing from harness results — cannot confirm the "
                    "pinned commit; refusing to build endpoints")
    if by_id["H0"]["verdict"] != "PASS":
        return fail("H0 verdict is %s (expected PASS) — the pinned-commit "
                    "gate failed; refusing to build endpoints" %
                    by_id["H0"]["verdict"])
    required = sorted({i for _, _, g in GROUPS for i in g})
    missing = [i for i in required if i not in by_id]
    if missing:
        return fail("missing required check IDs in harness results: %s "
                    "(incomplete input must fail generation, not produce "
                    "PASS endpoints)" % ", ".join(missing))
    # Exact expected ID set: H0 plus every grouped check (H1-H40 plus
    # H35b = 42 IDs). An unknown or malformed ID (e.g. H999, a typo)
    # must fail generation — it is never silently ignored, or a
    # miscounted input could still produce PASS endpoints.
    allowed = set(required) | {"H0"}
    unknown = sorted(set(ids) - allowed)
    if unknown:
        return fail("unknown check IDs in harness results: %s "
                    "(expected only H0-H40 plus H35b)" % ", ".join(unknown))
    if set(ids) != allowed:
        return fail("harness results do not contain exactly the expected "
                    "42 check IDs (H0-H40 plus H35b)")
    endpoints = {}
    for key, title, gids in GROUPS:
        group = [by_id[i] for i in gids]  # complete by construction now
        verdicts = [c["verdict"] for c in group]
        if "FAIL" in verdicts:
            verdict = "FAIL"
        elif "UNTESTABLE" in verdicts:
            verdict = "UNTESTABLE"
        else:
            verdict = "PASS"
        endpoints[key] = {
            "title": title,
            "verdict": verdict,
            "checks": [
                {"id": c["id"], "title": c["title"], "verdict": c["verdict"],
                 "evidence": c["evidence"], "detail": c["detail"]}
                for c in group],
        }
    out = {
        "pack": "PFTL Transport and RPC Post-Quantum Evidence Pack",
        "pin": harness["pin"],
        "harness_summary": harness["summary"],
        "endpoints": endpoints,
        "live_fleet": {
            "release": "v0.5.0-devnet2",
            "build_git_revision": "9f04bf2a",
            "healthz": "HTTP 503 {\"ready\":false} on both hosts",
            "replica_ready": False,
            "block_height": 2259,
            "probed_wib": ["2026-12-07 22:48-22:52", "2026-12-07 22:58-22:59"],
        },
    }
    with open(os.path.join(PACK_DIR, "results.json"), "w") as f:
        json.dump(out, f, indent=2)
        f.write("\n")
    print("wrote results.json: %d endpoints, summary %s" %
          (len(endpoints), harness["summary"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
