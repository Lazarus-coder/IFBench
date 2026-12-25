# What changes when IFBench regrades the same answers?

Fourteen proposed checker edits together changed **108 of 2,880 model–prompt verdicts** in at least one mode. Strict had 65 gains and 12 losses. Loose had 31 gains and 40 losses. Forty verdicts changed in both modes. The runs cover 288 identical prompts each, with 329 instruction checks per run. All responses were fixed before grading.

The proposals belong to the contributors linked below. This experiment uses their pinned diffs against [IFBench 36e538d](https://github.com/allenai/IFBench/tree/36e538d6c7fd293a810c662db36f2e359f87855d). The combined variant is hypothetical. The counts measure sensitivity to checker changes. A changed verdict requires review against the actual instruction, and zero changes can mean that an edge case is absent.

For the **bundled sample** alone, see [300 responses](#bundled-sample). For the older files under `eval/`, see the [separate comparison of 294 archived and 300 current rows](archive/). The latter has a different prompt set and cannot isolate checker effects.

## Why strict and loose can move in opposite directions

The [original sub-bullet checker](https://github.com/allenai/IFBench/blob/36e538d6c7fd293a810c662db36f2e359f87855d/ifbench/instructions.py#L1469-L1476) tests the text after each asterisk. When there is no asterisk, there is nothing to test and it returns true. [Loose evaluation](https://github.com/allenai/IFBench/blob/36e538d6c7fd293a810c662db36f2e359f87855d/evaluation_lib.py#L125-L165) tries a version with every asterisk removed. That version was nonblank in every one of the 120 relevant external answers. The original loose sub-bullet check passed **120/120**. With [#48](https://github.com/allenai/IFBench/pull/48) it passed **76/120**. In strict mode, the same change raised this check from **31 to 72 passes**.

These four synthetic answers use the single check from key 126. Here `\n` represents a line break. A sub-bullet with bold text illustrates why the original strict checker can also reject a valid list.

| Answer | Base strict | #48 strict | Base loose | #48 loose |
| --- | --- | --- | --- | --- |
| `* Heading` | Fail | Fail | Pass | Fail |
| `No list` | Pass | Fail | Pass | Fail |
| `* Heading\n  - Child` | Pass | Pass | Pass | Pass |
| `* Heading\n  - **Bold** child` | Fail | Pass | Pass | Pass |

## Which edits moved verdicts?

Each row compares one change to the same base. Counts show newly passing / newly failing decisions. A prompt passes only if all its checks do. For example, keys 133–137 also have a stop-word constraint, so a change to the sub-bullet check alone may leave the prompt verdict unchanged.

| Proposal and contributor | Check | Strict prompts | Strict checks | Loose prompts | Loose checks |
| --- | --- | ---: | ---: | ---: | ---: |
| [#47](https://github.com/allenai/IFBench/pull/47) · XiaoyuanWang111 | CSV empty fields | 0 | 0 | 0 | 0 |
| [#48](https://github.com/allenai/IFBench/pull/48) · chenyangsu | Sub-bullet markers | +36 / −4 | +46 / −5 | +0 / −32 | +0 / −44 |
| [#53](https://github.com/allenai/IFBench/pull/53) · heranliu | In-word apostrophes | +3 / −7 | +3 / −7 | +3 / −7 | +3 / −7 |
| [#54](https://github.com/allenai/IFBench/pull/54) · XiaoyuanWang111 | Blank lines in mixed lists | +9 / −0 | +9 / −0 | +8 / −0 | +8 / −0 |
| [#55](https://github.com/allenai/IFBench/pull/55) · XiaoyuanWang111 | List numbers and emoji | +7 / −0 | +7 / −0 | +10 / −0 | +10 / −0 |
| [#56](https://github.com/allenai/IFBench/pull/56) · XiaoyuanWang111 | Question labels | 0 | 0 | 0 | 0 |
| [#58](https://github.com/allenai/IFBench/pull/58) · ranadheer-nxtwave | One word per line | +1 / −0 | +1 / −0 | +1 / −0 | +1 / −0 |
| [#60](https://github.com/allenai/IFBench/pull/60) · ranadheer-nxtwave | Punctuation in increasing length | 0 | 0 | 0 | 0 |
| [#61](https://github.com/allenai/IFBench/pull/61) · XiaoyuanWang111 | Punctuation and word counts | 0 | 0 | 0 | 0 |
| [#62](https://github.com/allenai/IFBench/pull/62) · XiaoyuanWang111 | Contractions | +7 / −0 | +7 / −0 | +7 / −0 | +7 / −0 |
| [#63](https://github.com/allenai/IFBench/pull/63) · isaac-nw-83 | Zero sentence counts | 0 | 0 | 0 | 0 |
| [#64](https://github.com/allenai/IFBench/pull/64) · isaac-nw-83 | Introductory comma | +2 / −0 | +2 / −0 | +2 / −0 | +2 / −0 |
| [#65](https://github.com/allenai/IFBench/pull/65) · appleweiping | Italics markup | +0 / −1 | +0 / −1 | +0 / −1 | +0 / −1 |
| [#66](https://github.com/allenai/IFBench/pull/66) · appleweiping | CSV row width | 0 | 0 | 0 | 0 |
| **Combined** | All 14 edits | +65 / −12 | +75 / −13 | +31 / −40 | +31 / −52 |

## Ten saved runs

[Shisa AI's IFBench evaluation results](https://huggingface.co/datasets/shisa-ai/eval-IFBench-results/tree/3249cd8f6624a1c1a00b7d084214cffdb189ad51) are the source of these answers. See [attribution, licenses, citations and selection](attribution.md). Of 15 screened runs, ten had a nonblank answer to every exactly matched prompt. Each file contains 294 answers. Six prompts per file and twelve current benchmark prompts lack exact counterparts. No trimming or fuzzy joining was used.

Each cell shows the number passing on the base → with all proposals. The denominator per row is 288 prompts or 329 checks. These convenience samples include repeated answers across runs and have different generation conditions. Use them for paired comparisons within rows.

| Saved run | Strict prompts | Strict checks | Loose prompts | Loose checks |
| --- | ---: | ---: | ---: | ---: |
| Qwen3-30B-A3B-Instruct-2507 | 94 → 92 | 111 → 108 | 102 → 99 | 124 → 119 |
| Olmo-3-7B-Instruct | 86 → 89 | 102 → 106 | 94 → 94 | 114 → 113 |
| ERNIE-4.5-21B-A3B-PT | 60 → 68 | 73 → 84 | 77 → 76 | 95 → 94 |
| DeepSeek-V3.1-Terminus | 106 → 117 | 127 → 140 | 124 → 127 | 150 → 153 |
| Ling-flash-2.0 | 86 → 93 | 102 → 109 | 97 → 98 | 115 → 115 |
| Phi-4-mini-instruct | 46 → 49 | 58 → 61 | 61 → 59 | 74 → 71 |
| Ministral-3-14B-Instruct-2512 | 71 → 84 | 87 → 102 | 94 → 98 | 115 → 118 |
| Ministral-3-3B-Instruct-2512 | 62 → 66 | 74 → 79 | 79 → 75 | 98 → 93 |
| Ministral-3-8B-Instruct-2512 | 68 → 75 | 84 → 92 | 94 → 93 | 113 → 111 |
| Mistral-7B-Instruct-v0.1 | 42 → 41 | 52 → 51 | 48 → 42 | 64 → 54 |
| **Total** | **721 → 774** | **870 → 932** | **870 → 861** | **1,062 → 1,041** |

The two checks for [key 105](https://github.com/allenai/IFBench/issues/42) never passed together on these ten answers. Strict passed only the options check seven times, only the newline check once, and neither twice. Loose passed only options nine times and only newline once. None of the proposals changed those verdicts. Loose can test different answer variants for different checks, so the observed result alone gives no general impossibility proof for loose grading.

## Bundled sample

On the separate 300-response fixture, the combined changes moved strict from 82 to 85 prompts and from 100 to 105 of 344 checks. Loose stayed at 92 prompts and 115 checks **despite four changed verdicts**.

| Mode | Newly passing prompt keys | Newly failing prompt keys | Check changes without a prompt change |
| --- | --- | --- | --- |
| Strict | 69, 127, 128, 129, 132 | 118, 120 | 133 and 135 gain the sub-bullet check |
| Loose | 69, 98 | 118, 120 | None |

Only #48, #53, #54 and #55 changed sample check results. The external runs also exercised #58, #62, #64 and #65. See [sample.txt](sample.txt) and [external.txt](external.txt) for every result.

## Replay

From the root of this checkout, use a disposable environment. The scoring step runs third-party checker code. Inspect the downloaded patches before running, keep credentials out of the scoring environment and disable network access after setup. This run used CPython 3.12.16, uv 0.13.3, NLTK 3.9.2 and Git 2.50.1 with LF checkouts. Scoring uses saved responses and makes no model calls.

```bash
set -euo pipefail
uv sync --frozen --python 3.12
export NLTK_DATA="$PWD/.replay-nltk"
uv run --frozen python -m nltk.downloader -d "$NLTK_DATA" \
  punkt punkt_tab stopwords averaged_perceptron_tagger_eng
(cd "$NLTK_DATA" && shasum -a 256 -c ../replay/nltk.sha256)

mkdir -p patches sources
while read -r n base head digest; do
  gh api "repos/allenai/IFBench/compare/$base...$head" \
    --jq '.files[] | select(.filename=="ifbench/instructions.py") | .patch' \
    > "patches/$n.patch"
done < replay/verifiers.tsv
# Optional external files. Only the pinned results in manifest.tsv are scored.
while IFS=$'\t' read -r model path revision url rest; do
  [[ "$model" == model ]] && continue
  curl -fsSL --retry 2 "$url" -o "$path"
done < replay/manifest.tsv
```

The [verifier manifest](verifiers.tsv) records the PR number, comparison base and head, and SHA-256 of the diff fragment including its final newline. The [answer manifest](manifest.tsv) records the pinned download URLs and SHA-256 of each original file. Preserve the listed basenames. A mismatch stops the run. If a comparison disappears from GitHub, the exact fragment is required to replay that variant.

```bash
set -euo pipefail
export NLTK_DATA="$PWD/.replay-nltk"
.venv/bin/python -I -B replay/verify_deltas.py patches > observed.txt
diff -u replay/sample.txt observed.txt
while IFS=$'\t' read -r model path rest; do
  [[ "$model" == model ]] && continue
  .venv/bin/python -I -B replay/verify_deltas.py patches --responses "$path"
done < replay/manifest.tsv > observations.txt
diff -u replay/external.txt observations.txt
```

Each run uses a fresh temporary copy of the [pinned inputs](base.sha256) and the original `run_eval` CLI. The source changes are restricted to `ifbench/instructions.py`. Git applies the fragments in manifest order with `-C1` because two adjacent edits share context. The resulting combined source has its own pinned hash. For external runs, the current benchmark file is filtered to exact prompt matches before evaluation, preserving question order and arguments.

The script checks output order, prompt strings, response strings, ordered instruction IDs, boolean flags, and each overall verdict. It verifies that the combined instruction changes equal the union of individual changes on these inputs. The first four result columns identify the variant, mode and two pass counts. `key105` gives the options and newline flags in that order. `sub_bullets` gives the number of passing checks out of twelve. A signed key denotes a gain or loss relative to base, a suffix such as `.1` denotes the first check, and a lone dot means no changes. The final digest covers one byte per instruction flag (0 or 1) in input order.

Prepared with Codex. See Pyatkin et al., [Generalizing Verifiable Instruction Following](https://arxiv.org/abs/2507.02833), NeurIPS 2025.
