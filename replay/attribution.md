# IFBench saved responses

This analysis uses [IFBench Evaluation Results by Shisa AI](https://huggingface.co/datasets/shisa-ai/eval-IFBench-results/blob/3249cd8f6624a1c1a00b7d084214cffdb189ad51/README.md), revision `3249cd8f6624a1c1a00b7d084214cffdb189ad51`. Shisa AI releases the results under the [Open Data Commons Attribution License 1.0](https://opendatacommons.org/licenses/by/1-0/). Benchmark prompts come from [Ai2's IFBench](https://github.com/allenai/IFBench#licensing), released under ODC-BY-1.0 for research and education. The model cards in the manifest identify separate model terms. The replay publishes counts, changed key identifiers, verdict digests and file provenance. It does not redistribute model answers.

Shisa AI and Ai2 request citation of Valentina Pyatkin, Saumya Malik, Victoria Graf, Hamish Ivison, Shengyi Huang, Pradeep Dasigi, Nathan Lambert, and Hannaneh Hajishirzi. [Generalizing Verifiable Instruction Following](https://arxiv.org/abs/2507.02833). NeurIPS 2025, volume 38.

## Selection

The manifest covers a convenience sample of 10 model files. We screened 15 JSONL files whose public model cards listed Apache-2.0 or MIT. We kept each file with one nonblank string response for every matched prompt. This selection tests verifier behavior and does not establish model rankings or represent all archived runs.

- The filenames in the manifest are local paths relative to the repository root. Each raw download URL is pinned to the same Shisa AI revision. The manifest records SHA-256 checksums of the unmodified files. Each file was also checked against the Git blob identifier or LFS SHA-256 in the publisher's metadata.
- The benchmark is `data/IFBench_test.jsonl`, SHA-256 `d2ada7da94a38cfe406351614c4e686846ed2da6d1b339db95fa5ead19554a4a`. Use the original JSON strings in the `prompt` and `response` fields. Join by exact prompt equality with no trimming, normalization, fuzzy matching or row-position fallback. Whitespace stripping was used only to detect blank responses.
- All 15 files had 294 distinct prompts. Each matched exactly the same 288 of 300 benchmark prompts. Exclude six unmatched source rows per file. Benchmark keys without an exact match were 0, 1, 13, 19, 153 and 268 through 274. Do not count missing prompts as verifier failures.
- The selected files provide 2,880 model-prompt observations. Among them are 2,853 distinct prompt-response pairs. Seventeen observations have exactly the same response as the corresponding prompt in the bundled `sample_output.jsonl` (nine distinct pairs). Retain each observation when comparing runs.
- [Five screened runs](excluded.tsv) had blank or null responses on the shared prompt set. Counts were 1 for Qwen3-235B-A22B-Instruct-2507, 79 for Qwen3-8B, 58 for gpt-oss-120b, 134 for gpt-oss-20b and 80 for MiniCPM4.1-8B.
