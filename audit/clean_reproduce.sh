#!/usr/bin/env bash
# clean_reproduce.sh — clean-room reproduction of the transport/RPC pack.
#
# Clones the pinned postfiatl1v2 commit to a fresh temp dir, verifies the
# HEAD and the cited blob SHAs, then runs the static harness against it.
# Prints REPRODUCIBLE when the harness verdicts match the committed
# results (same PASS/FAIL/UNTESTABLE split), and NOT-REPRODUCIBLE otherwise.
#
# No credentials, no network beyond the public git clone, no writes to the
# pack checkout. Python 3 stdlib only.
set -u
cd "$(dirname "$0")/.."
PACK_DIR="$PWD"
PIN="044fc97918d8f4e367bbf77842b88c88ecd253ef"

# The full clone is ~540 MB (249 MB .git + 290 MB working tree); a 512 MB
# /tmp tmpfs cannot hold it, so prefer the workspace scratch area when it
# exists and fall back to the system temp dir (CI runners have a large /tmp).
if [ -d "$HOME/workspace/scratch" ]; then
  WORK="$(mktemp -d "$HOME/workspace/scratch/clean-repro.XXXXXX")"
else
  WORK="$(mktemp -d)"
fi
# If CLEAN_REPRO_OUT is set, the fresh harness outputs are copied there
# before the temp dir is deleted, so a CI run can upload them as the
# run artifact instead of only the committed audit/results/.
retain() {
  if [ -n "${CLEAN_REPRO_OUT:-}" ]; then
    mkdir -p "$CLEAN_REPRO_OUT"
    cp -r "$WORK/results" "$WORK/harness.log" "$CLEAN_REPRO_OUT/" 2>/dev/null || true
  fi
}
trap 'retain; rm -rf "$WORK"' EXIT
echo "clean_reproduce: cloning pin $PIN to $WORK/postfiatl1v2"
git clone --quiet https://github.com/postfiatorg/postfiatl1v2.git "$WORK/postfiatl1v2"
git -C "$WORK/postfiatl1v2" checkout --quiet "$PIN"
HEAD="$(git -C "$WORK/postfiatl1v2" rev-parse HEAD)"
echo "clean_reproduce: HEAD $HEAD"
if [ "$HEAD" != "$PIN" ]; then
  echo "NOT-REPRODUCIBLE: HEAD $HEAD != pin $PIN"
  exit 1
fi
echo "clean_reproduce: HEAD matches pin"
git -C "$WORK/postfiatl1v2" status --short | head -3
echo "clean_reproduce: status above (empty = clean clone)"

python3 audit/harness.py --root "$WORK/postfiatl1v2" --out "$WORK/results" \
  > "$WORK/harness.log" 2>&1
HARNESS_EXIT=$?
tail -1 "$WORK/harness.log"
echo "clean_reproduce: harness exit=$HARNESS_EXIT"
if [ ! -f "$WORK/results/results.json" ]; then
  echo "NOT-REPRODUCIBLE: harness produced no results.json on the fresh clone"
  exit 1
fi
# A nonzero harness exit is expected when a check legitimately FAILs
# (e.g. H11 FAILs when the latest release run of the keyed test fails:
# its verdict is recorded test evidence, and a fresh clone must
# reproduce that verdict, not a pass). The verdict-split
# comparison below — not the harness exit code — decides
# reproducibility.
# The verdict split is compared EXCLUDING H11: H11 reads the committed
# in-tree test logs (the harness falls back to the pack's audit/results/
# when no results dir is given), which are test evidence, not source —
# so H11 on a fresh clone re-reads the committed evidence rather than
# re-running cargo. Every other check is source-based and must reproduce
# exactly. H11's fresh verdict is printed, not hidden.
python3 - "$WORK/results/results.json" audit/results/results.json <<'PYEOF'
import json, sys
fresh_path, committed_path = sys.argv[1], sys.argv[2]
def summary_excl_h11(path):
    d = json.load(open(path))
    counts = {"total": 0, "pass": 0, "fail": 0, "untestable": 0}
    h11 = None
    for c in d["checks"]:
        if c["id"] == "H11":
            h11 = c["verdict"]
            continue
        counts["total"] += 1
        counts[c["verdict"].lower()] += 1
    return counts, h11
fresh, fresh_h11 = summary_excl_h11(fresh_path)
committed, committed_h11 = summary_excl_h11(committed_path)
print("clean_reproduce: fresh-clone summary (excl. H11) %s" % fresh)
print("clean_reproduce: committed summary (excl. H11) %s" % committed)
print("clean_reproduce: H11 fresh=%s committed=%s (H11 reads the committed cargo logs via the harness fallback — evidence, not source; the verdict comparison excludes H11)" % (fresh_h11, committed_h11))
if fresh != committed:
    print("NOT-REPRODUCIBLE: verdict split differs from the committed results")
    sys.exit(1)
print("REPRODUCIBLE")
PYEOF
