"""Compare IFBench sample outputs at 30f101f without importing IFBench.

Python 3.10+: python compare_ifbench.py REPO FRESH_RESULTS_DIRECTORY
The file pins identify the exact snapshots described in README.md.
"""

import argparse
import hashlib
import json
from pathlib import Path

IDS = "instruction_id_list"
CHECKS = "follow_instruction_list"
PASS = "follow_all_instructions"
MODES = ("strict", "loose")
TEST = "d2ada7da94a38cfe406351614c4e686846ed2da6d1b339db95fa5ead19554a4a"
SAMPLE = "f9ad5227e47b175d91ec18c1b9ae222e71c64c7aaf1696f915e83efc00f62b3a"
ARCHIVE = {
    "strict": "88eba686eb38c3198a4828115c75bf63fb64f48f4ec51bb7fc2348a6ba240e4a",
    "loose": "5a4140596b2b3b850f14b512080d99debd64e9b98a3263e741311280d98adea2",
}
FRESH = {
    "strict": "ed281b67db95f19617a05c88f170cf01c198b6ac828d09d702550d3576106366",
    "loose": "a43cf00e10cdfd3d6f611924dc27017c98fe0ddfee47354381f8dcb58976bb4e",
}


def load(path, expected):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected:
        raise SystemExit(
            f"Snapshot mismatch for {path.name}. Check the revision, run and LF endings."
        )
    rows = [json.loads(line) for line in raw.splitlines()]
    index = {row["prompt"]: row for row in rows}
    assert len(index) == len(rows), "Duplicate prompt"
    return index


def pair(folder, prefix, pins):
    strict, loose = (
        load(folder / f"{prefix}eval_results_{m}.jsonl", pins[m]) for m in MODES
    )
    assert strict.keys() == loose.keys()
    for p, a in strict.items():
        b = loose[p]
        assert (a["response"], a[IDS]) == (b["response"], b[IDS])
        for row in (a, b):
            assert len(row[CHECKS]) == len(row[IDS]) > 0
            assert all(type(c) is bool for c in row[CHECKS])
            assert row[PASS] is all(row[CHECKS])
    return strict, loose


def totals(index, prompts):
    rows = [index[p] for p in prompts]
    checks = [flag for row in rows for flag in row[CHECKS]]
    return f"{sum(r[PASS] for r in rows)}/{len(rows)} prompts, {sum(checks)}/{len(checks)} checks"


def compare(before, after, prompts, keys=None):
    moved = []
    for p in prompts:
        a, b = before[p], after[p]
        assert (a["response"], a[IDS]) == (b["response"], b[IDS])
        for name, x, y in zip(a[IDS], a[CHECKS], b[CHECKS], strict=True):
            if x != y:
                moved.append(
                    (keys[p] if keys else -1, name, int(x), int(y), a[PASS] != b[PASS])
                )
    flips = sum(before[p][PASS] != after[p][PASS] for p in prompts)
    print(
        f"  Changed {flips} prompt verdicts and {len(moved)} checks "
        f"(fail to pass {sum(item[3] for item in moved)}, pass to fail {sum(item[2] for item in moved)})"
    )
    if keys:
        for key, name, x, y, changed in sorted(moved):
            print(
                f"  {key} {name} {x}->{y}, prompt {'changed' if changed else 'unchanged'}"
            )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", type=Path)
    parser.add_argument("fresh", type=Path)
    args = parser.parse_args()
    if not __debug__:
        parser.error("Run without -O so consistency checks are enabled")
    test = load(args.repo / "data/IFBench_test.jsonl", TEST)
    sample = load(args.repo / "data/sample_output.jsonl", SAMPLE)
    old = pair(args.repo / "eval", "", ARCHIVE)
    new = pair(args.fresh, "sample_output-", FRESH)
    a, b = old[0], new[0]
    keys = {p: int(row["key"]) for p, row in test.items()}
    assert len(set(keys.values())) == len(keys)
    assert test.keys() == sample.keys() == b.keys()
    assert all(
        b[p]["response"] == sample[p]["response"] and b[p][IDS] == test[p][IDS]
        for p in b
    )
    shared = a.keys() & b.keys()
    old_only, new_only = a.keys() - shared, b.keys() - shared
    lines = {p: i for i, p in enumerate(a, 1)}
    print("Exact overlap", len(shared))
    print("Archive-only line numbers", sorted(lines[p] for p in old_only))
    print("Fresh-only keys", sorted(keys[p] for p in new_only))

    # A separate sensitivity check using the outer whitespace trimming in get_response_for_prompt.
    assert len({p.strip() for p in a}) == len(a)
    assert all(p == p.strip() for p in b)
    extra = {p: p.strip() for p in old_only if p.strip() in new_only}
    for left, right in zip(old, new, strict=True):
        assert all(
            left[p]["response"] == right[q]["response"]
            and left[p][IDS] == right[q][IDS]
            and left[p][CHECKS] == right[q][CHECKS]
            for p, q in extra.items()
        )
    print(
        "Additional whitespace-only matches (fresh keys)",
        sorted(keys[q] for q in extra.values()),
    )
    print("Unmatched archive lines", sorted(lines[p] for p in old_only - extra.keys()))
    print(
        "Unmatched fresh keys", sorted(keys[p] for p in new_only - set(extra.values()))
    )

    (key105,) = (p for p in b if keys[p] == 105)
    print("Key 105 checks", b[key105][IDS])
    for mode, left, right in zip(MODES, old, new, strict=True):
        print(mode, "archive -> fresh")
        print("  Full", totals(left, a), "->", totals(right, b))
        print("  Exact overlap", totals(left, shared), "->", totals(right, shared))
        print("  Exclusive rows", totals(left, old_only), "->", totals(right, new_only))
        print("  Key 105", left[key105][CHECKS], "->", right[key105][CHECKS])
        compare(left, right, shared, keys)
    for label, (strict, loose) in (("archive", old), ("fresh", new)):
        print(label, "strict -> loose")
        compare(strict, loose, strict)


if __name__ == "__main__":
    main()
