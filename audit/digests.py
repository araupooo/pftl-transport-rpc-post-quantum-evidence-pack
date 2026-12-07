#!/usr/bin/env python3
"""SHA-256 digest manifests for the transport/RPC evidence pack.

Two manifests, both printed with FULL 64-hex digests (never truncated
prefixes) and written in `sha256sum` format:

- audit/results/digests.sha256 ("stable manifest"): every stable pack
  file — everything except the per-run outputs in audit/results/,
  version-control metadata (.git), and the CI-generated directories
  the workflow provisions inside the pack root on a clean runner
  (postfiatl1v2-checkout/, fresh-results/ — see GENERATED_DIRS).
  Without those exclusions, `digests.py --check` in CI would fail on
  unrecorded files the moment the workflow provisions its checkout.
- audit/results/evidence.sha256 ("evidence manifest"): the finalized
  evidence outputs in audit/results/ — cargo logs, harness.log,
  results.json, clean_reproduce.log, mutations.log, selftest.log.
  The digest artifacts themselves (digests.sha256, digests.log,
  digests-check.log, evidence.sha256) are excluded: they are generated
  by this script, so including them would make the manifest
  self-referential.

Both manifests record paths relative to the pack root; no absolute
path (and therefore no local working-directory name) is ever printed
or recorded.

Usage:
    python3 digests.py            # (re)generate both manifests
    python3 digests.py --check    # verify both recorded manifests;
                                  # exit 1 on any mismatch, missing file,
                                  # unrecorded file, or missing manifest
"""
import argparse
import hashlib
import os
import sys

PACK_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS_DIR = os.path.join(PACK_DIR, "audit", "results")
MANIFEST = os.path.join(RESULTS_DIR, "digests.sha256")
EVIDENCE_MANIFEST = os.path.join(RESULTS_DIR, "evidence.sha256")
# Generated digest artifacts: never hashed (self-referential).
DIGEST_ARTIFACTS = {"digests.sha256", "digests.log",
                    "digests-check.log", "evidence.sha256"}
# Directories never hashed: version-control metadata, and the
# CI-generated directories the workflow provisions inside the pack
# root on a clean runner (see .github/workflows/reproduce.yml).
# actions/checkout creates .git/; the workflow clones the pinned
# postfiatl1v2 checkout to postfiatl1v2-checkout/ and retains fresh
# harness outputs in fresh-results/. None of these is a stable pack
# file, and none is in the committed manifest.
GENERATED_DIRS = {".git", "postfiatl1v2-checkout", "fresh-results"}


def rel_display(path):
    """Path of `path` relative to the pack root (never absolute)."""
    return os.path.relpath(path, PACK_DIR)


def pack_files():
    out = []
    for dirpath, dirs, files in os.walk(PACK_DIR):
        dirs[:] = sorted(d for d in dirs
                         if d not in ("__pycache__",)
                         and d not in GENERATED_DIRS)
        for fn in sorted(files):
            full = os.path.join(dirpath, fn)
            rel = os.path.relpath(full, PACK_DIR)
            if rel.startswith("audit/results/"):
                continue
            out.append(rel)
    return sorted(out)


def evidence_files():
    out = []
    if not os.path.isdir(RESULTS_DIR):
        return out
    for fn in sorted(os.listdir(RESULTS_DIR)):
        full = os.path.join(RESULTS_DIR, fn)
        if not os.path.isfile(full):
            continue
        if fn in DIGEST_ARTIFACTS:
            continue
        out.append("audit/results/" + fn)
    return sorted(out)


def sha256_file(full):
    h = hashlib.sha256()
    with open(full, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_manifest(path):
    recorded = {}
    with open(path) as f:
        for line in f:
            parts = line.rstrip("\n").split("  ", 1)
            if len(parts) == 2:
                recorded[parts[1]] = parts[0]
    return recorded


def check_manifest(path, expected_files, bad):
    if not os.path.isfile(path):
        bad.append("%s: MISSING manifest" % rel_display(path))
        return
    recorded = load_manifest(path)
    for rel, want in sorted(recorded.items()):
        full = os.path.join(PACK_DIR, rel)
        if not os.path.isfile(full):
            bad.append("%s: MISSING" % rel)
            continue
        got = sha256_file(full)
        if got != want:
            bad.append("%s: digest mismatch" % rel)
        else:
            print("digests: OK %s" % rel)
    extra = [r for r in expected_files if r not in recorded]
    if extra:
        bad.append("%s: unrecorded files: %s" %
                   (rel_display(path), ", ".join(extra)))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args(argv)
    if args.check:
        bad = []
        check_manifest(MANIFEST, pack_files(), bad)
        check_manifest(EVIDENCE_MANIFEST, evidence_files(), bad)
        if bad:
            for b in bad:
                print("digests: FAIL %s" % b)
            return 1
        n = len(load_manifest(MANIFEST)) + len(load_manifest(EVIDENCE_MANIFEST))
        print("digests: all %d recorded digests verify" % n)
        return 0
    os.makedirs(RESULTS_DIR, exist_ok=True)
    lines = []
    for rel in pack_files():
        digest = sha256_file(os.path.join(PACK_DIR, rel))
        lines.append("%s  %s" % (digest, rel))
        print("%s  %s" % (digest, rel))
    with open(MANIFEST, "w") as f:
        f.write("\n".join(lines) + "\n")
    print("digests: wrote %s (%d files)" %
          (rel_display(MANIFEST), len(lines)))
    elines = []
    for rel in evidence_files():
        digest = sha256_file(os.path.join(PACK_DIR, rel))
        elines.append("%s  %s" % (digest, rel))
        print("%s  %s" % (digest, rel))
    with open(EVIDENCE_MANIFEST, "w") as f:
        f.write("\n".join(elines) + "\n")
    print("digests: wrote %s (%d files)" %
          (rel_display(EVIDENCE_MANIFEST), len(elines)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
