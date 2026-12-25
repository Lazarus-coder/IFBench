"""Replay reviewed IFBench checker changes on the same stored answers.

Run with Python 3.12 and Git from a scratch copy of this fork.
Inputs and patches are local. See README.md for preparation.
"""

import argparse
import csv
import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
MODES = ("strict", "loose")
COMBINED = "7d7d0af3796da863af67a003ad69c8258a696ee98d386713b93c0a046c2be6c8"


def checked(path, expected):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f"Unexpected file digest for {path}")
    return data


def load_rows(data):
    return [json.loads(line) for line in data.splitlines()]


def external(inputs, path):
    with (HERE / "manifest.tsv").open() as manifest:
        (entry,) = (
            row
            for row in csv.DictReader(manifest, delimiter="\t")
            if Path(row["path"]).name == path.name
        )
    raw = checked(path, entry["sha256"])
    rows = load_rows(raw)
    answers = {r["prompt"]: r["response"] for r in rows}
    questions = load_rows(inputs["data/IFBench_test.jsonl"])
    matched = [r for r in questions if r["prompt"] in answers]
    if (
        len(answers) != 294
        or len(rows) != 294
        or len(matched) != 288
        or {int(r["key"]) for r in questions if r["prompt"] not in answers}
        != {0, 1, 13, 19, 153, *range(268, 275)}
        or sum(len(r["instruction_id_list"]) for r in matched) != 329
        or any(
            not isinstance(answers[r["prompt"]], str)
            or not answers[r["prompt"]].strip()
            for r in matched
        )
    ):
        raise ValueError(f"Unexpected answers in {path}")
    inputs["data/IFBench_test.jsonl"] = b"".join(
        json.dumps(r).encode() + b"\n" for r in matched
    )
    inputs["data/sample_output.jsonl"] = raw
    print("#", entry["model"], flush=True)


def score(work, patches, expected):
    for patch in patches:
        subprocess.run(
            ["git", "apply", "-C1", "--whitespace=nowarn", "-"],
            cwd=work,
            input=b"--- a/ifbench/instructions.py\n+++ b/ifbench/instructions.py\n"
            + patch,
            check=True,
            stderr=subprocess.PIPE,
        )
    if len(patches) > 1:
        checked(work / "ifbench/instructions.py", COMBINED)
    subprocess.run(
        [
            sys.executable,
            "-E",
            "-s",
            "-B",
            "-m",
            "run_eval",
            "--input_data=data/IFBench_test.jsonl",
            "--input_response_data=data/sample_output.jsonl",
            "--output_dir=out",
        ],
        cwd=work,
        stdout=subprocess.DEVNULL,
        check=True,
    )
    out = {}
    for mode in MODES:
        rows = load_rows(
            (work / f"out/sample_output-eval_results_{mode}.jsonl").read_bytes()
        )
        verdicts = {}
        for (key, prompt, response, ids), row in zip(expected, rows, strict=True):
            flags = row["follow_instruction_list"]
            if (
                (row["prompt"], row["response"], row["instruction_id_list"])
                != (prompt, response, ids)
                or len(flags) != len(ids)
                or any(type(v) is not bool for v in flags)
                or all(flags) is not row["follow_all_instructions"]
            ):
                raise ValueError(f"Unexpected {mode} input or verdict at {key}")
            verdicts[key] = flags
        out[mode] = verdicts
    return out


def changes(before, after):
    prompts = {}
    checks = {}
    for key, flags in before.items():
        if all(flags) != all(after[key]):
            prompts[key] = all(after[key])
        for i, (x, y) in enumerate(zip(flags, after[key], strict=True)):
            if x != y:
                checks[key, i] = y
    return prompts, checks


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "patches", type=Path, help="Directory of verified GitHub diff fragments"
    )
    parser.add_argument(
        "--responses",
        type=Path,
        help="Optional saved response file listed in manifest.tsv",
    )
    args = parser.parse_args()
    manifest = (HERE / "verifiers.tsv").read_text().splitlines()
    patches = {}
    for line in manifest:
        number, _, _, sha = line.split()
        patches[number] = checked(args.patches / f"{number}.patch", sha)
    inputs = {}
    for line in (HERE / "base.sha256").read_text().splitlines():
        digest, path = line.split()
        inputs[path] = checked(REPO / path, digest)

    if args.responses:
        external(inputs, args.responses)
    questions = load_rows(inputs["data/IFBench_test.jsonl"])
    answers = load_rows(inputs["data/sample_output.jsonl"])
    by_text = {r["prompt"]: r["response"] for r in answers}
    expected = [
        (r["key"], r["prompt"], by_text[r["prompt"]], r["instruction_id_list"])
        for r in questions
    ]
    if len(by_text) != len(answers) or len({r[0] for r in expected}) != len(expected):
        raise ValueError("Duplicate keys or answers")

    jobs = {"base": []}
    jobs.update({n: [patch] for n, patch in patches.items()})
    jobs["combined"] = list(patches.values())
    union = {mode: {} for mode in MODES}
    bullets = [
        (key, ids.index("format:sub-bullets"))
        for key, _, _, ids in expected
        if "format:sub-bullets" in ids
    ]
    print(
        "revision mode prompts instructions key105 sub_bullets changed_prompt_keys changed_instruction_keys flags_sha256"
    )
    for name, group in jobs.items():
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            for file, data in inputs.items():
                (work / file).parent.mkdir(parents=True, exist_ok=True)
                (work / file).write_bytes(data)
            results = score(work, group, expected)
        if name == "base":
            baseline = results
        for mode, current in results.items():
            prompt_changes, check_changes = changes(baseline[mode], current)
            if name == "combined":
                if check_changes != union[mode]:
                    raise ValueError(
                        f"Combined edits interact on {mode} instruction decisions"
                    )
            else:
                union[mode].update(check_changes)
            prompts = sum(all(row) for row in current.values())
            instructions = sum(sum(row) for row in current.values())
            sub_pass = sum(current[key][i] for key, i in bullets)
            if name == "base" and mode == "loose" and sub_pass != len(bullets):
                raise ValueError("Unexpected baseline sub-bullet failure")
            flags = bytes(flag for row in current.values() for flag in row)
            keys = ",".join(
                ("+" if v else "-") + str(k) for k, v in prompt_changes.items()
            )
            checks = ",".join(
                ("+" if v else "-") + f"{k}.{i + 1}"
                for (k, i), v in check_changes.items()
            )
            print(
                name,
                mode,
                prompts,
                instructions,
                "".join(str(int(v)) for v in current["105"]),
                f"{sub_pass}/{len(bullets)}",
                keys or ".",
                checks or ".",
                hashlib.sha256(flags).hexdigest(),
                flush=True,
            )


if __name__ == "__main__":
    main()
