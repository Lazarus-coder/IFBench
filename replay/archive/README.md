# IFBench sample scores across two snapshots

**The archived files and a fresh sample run cover different prompt sets.** The full strict pass count rises from 77 to 82, but among the 288 identical prompts it falls from 77 to 75. Treat the snapshots as separate observations. The scores alone cannot establish why a verdict changed.

## Reproduce

Use [IFBench at 30f101f](https://github.com/Lazarus-coder/IFBench/tree/30f101f64d8e138bb62122ca8c6d941f7a7fbde5) or [upstream 36e538d](https://github.com/allenai/IFBench/tree/36e538d6c7fd293a810c662db36f2e359f87855d). Only the README differs. Run the following from the repository root using the project's installed environment. Use the top-level `data/` files for the inputs. The sample responses are already recorded.

```sh
uv run --frozen python -m run_eval \
  --input_data=data/IFBench_test.jsonl \
  --input_response_data=data/sample_output.jsonl \
  --output_dir=eval
python3 -I -B replay/archive/compare_ifbench.py . eval
```

The first command produces `sample_output-eval_results_{strict,loose}.jsonl` alongside the archived `eval_results_{strict,loose}.jsonl`. It requires IFBench dependencies and the NLTK resources `punkt`, `punkt_tab`, `stopwords` and `averaged_perceptron_tagger_eng`. For offline use, provision those resources first and set `NLTK_DATA` to their parent directory. IFBench attempts downloads if resources are missing.

The comparison alone needs Python 3.10+ and the standard library. Its second argument may point to a separate fresh-output directory. It reads six SHA-256-pinned files, prints counts and identifiers, and makes no network calls. The two local output pairs matched byte for byte. A different digest stops this snapshot check. Different bytes can reflect formatting or environment differences.

## How the rows match

The script checks prompt uniqueness, both modes' ordered instruction IDs and responses, and each overall verdict against its individual checks. The 300 fresh prompts and responses match `data/sample_output.jsonl`, and the instruction lists match `data/IFBench_test.jsonl`. There are only 299 distinct responses, so response text alone is an ambiguous join key.

The primary comparison joins on exact prompt text. All 288 matches have identical responses and ordered instruction IDs across snapshots, for 329 comparable check positions. Archived rows omit historical checker arguments and input keys. Numbers below refer to keys in the current test file.

| Mode and scope | Archived prompts passed | Fresh prompts passed | Archived checks passed | Fresh checks passed |
|---|---:|---:|---:|---:|
| Strict, full files | 77/294 | 82/300 | 93/335 | 100/344 |
| Strict, exact matches | 77/288 | 75/288 | 93/329 | 90/329 |
| Loose, full files | 88/294 | 92/300 | 109/335 | 115/344 |
| Loose, exact matches | 87/288 | 85/288 | 108/329 | 105/329 |

Six archive rows and twelve fresh rows have no exact counterpart. A separate check strips only outer whitespace, mirroring the evaluator's [fallback lookup](https://github.com/allenai/IFBench/blob/36e538d6c7fd293a810c662db36f2e359f87855d/evaluation_lib.py#L177-L194). This uniquely aligns five more pairs at keys 0, 1, 13, 19 and 153. Their responses, instruction IDs and verdicts agree in both modes. Archived line 269 and fresh keys 268–274 remain unmatched. The archived line fails strict and passes loose. All seven fresh prompts pass both.

## Which verdicts differ

Strict and loose have the same five check changes on the exact matches.

| Current key | Instruction | Archive → fresh | Whole prompt |
|---|---|---|---|
| 82, 85 | `format:list` | pass → fail | pass → fail |
| 148 | `ratio:overlap` | fail → pass | fail → pass |
| 163 | `ratio:sentence_type` | pass → fail | pass → fail |
| 214 | `ratio:overlap` | pass → fail | fails in both |

Within the archive, loose grading adds 11 prompt passes and 16 check passes over strict. Within the fresh run it adds 10 prompt passes and 15 check passes. No check switches from pass to fail in either strict-to-loose comparison.

At [key 105](https://github.com/allenai/IFBench/issues/42), `format:options` passes and `format:newline` fails in all four files. The sample therefore fails overall in both modes. Loose grading can consider different response variants per check. These counts describe the recorded sample only.
