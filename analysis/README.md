# Exact repeats in 985 archived coding-agent runs

**11 December 2026.** The Gemma runs contain many long streaks. The other archived configurations offer very few examples even at two consecutive steps. These counts help choose where to collect recovery examples. The models ran under different conditions, so this comparison cannot isolate a family effect.

## What was counted

Each cell counts **task runs** with at least one occurrence. Each run contributes at most once per column. The original cohort has 109 distinct tasks. The second cohort is the intersection of two Qwen and two DeepSeek passes on 110 FreshSWE-Py tasks selected from a pool where published Gemma runs failed. It is a difficult subset.

| Task cohort | Archived agent | Runs | Same call anywhere across steps | 2+ consecutive | 3+ consecutive | 5+ consecutive | 10+ consecutive |
|---|---|---:|---:|---:|---:|---:|---:|
| Original | Gemma 4 31B | 218 | 173 | 91 | 78 | 71 | 62 |
| Original | Gemma 4 12B | 218 | 194 | 153 | 129 | 117 | 106 |
| Original | Qwen3.8-27B | 109 | 19 | 1 | 0 | 0 | 0 |
| FreshSWE-Py | Qwen3.8-27B | 220 | 21 | 0 | 0 | 0 | 0 |
| FreshSWE-Py | DeepSeek V4.1 Flash | 220 | 24 | 0 | 0 | 0 | 0 |

An action is a tool name and its parsed arguments with JSON keys sorted. A streak means the same action appeared in each of several consecutive main-agent steps containing tools. Each step contributes at most one occurrence of a given action, including when it contains several calls. Text-only steps and subagents are skipped. The counts also include malformed arguments, legitimate verification and changed results. They measure repetition, with no judgment of usefulness.

**Why include batches?** DeepSeek had 1,082 multi-call steps out of 4,044. Counting just the last call, as in the previous study, can miss repeats. The three-step counts were unchanged when requiring one call per step. No batch contained two identical parsed calls in this screen. The trace format alone cannot establish what was streamed, rejected, retried internally or actually visible to the next model request.

The original Gemma agents used thinking off, temperature 0.2 and a 60-call limit. Qwen used thinking on, temperature 1, a different prompt and 28 calls. DeepSeek used high reasoning effort with a separate proxy and a 28-call allowance. Context handling and clocks differed too. Equal task IDs alone do not make these controlled comparisons. No frequency of near-duplicate searches or multi-step cycles was estimated.

## How much of an apparent recovery might be usable?

This second screen requires **two adjacent single-call steps with the same action and identical nonempty recorded result text**. Only the first such pair per trace is used. After that pair, look for a different single call whose action and result together have not appeared in prior single-call steps. Then exclude patch submission and check whether an alternative appears before an apparent external interruption.

| Gemma 4 | First pair | Later alternative | Excluding submit | Before interruption and excluding submit | Also eventually resolved |
|---|---:|---:|---:|---:|---:|
| 31B | 84 | 82 | 71 | 28 | 7 |
| 12B | 141 | 117 | 115 | 37 | 4 |

An interruption is a budget-warning marker in a result from the pair's second step onward, or a drop between successive positive prompt token counts after the pair. The latter is only a proxy for compaction. A warning returned by a new call comes after that choice. Trace-level result matching skips batched candidates and can miss equivalent results with varying metadata. There is no environment-state check. The alternative could still be a failing edit, a reformulated search or an action that depends on intervening evidence.

**Interpretation.** On 31B, accepting any later different call would give 82 candidates. Requiring a non-submission before an apparent interruption leaves 28. Only seven of those traces eventually solved the task. A resolved trace can still contain a bad next action. This is a feasibility check for label construction, neither a count of verified rescues nor a reproduction of DeLoop. A recovery study should test the alternative from the earlier state.

## Reproduction

[Script](archive_screen.py) · [Counts](archive_counts.json) · [Synthetic tests](../tests/test_archive_screen.py)

The final screen used Explorer CPU job `12615632`. The preliminary job `12615604` excluded multi-call steps from streaks. Both read existing archives. No model was queried. Run the script on an allocated CPU node with Python 3.9+ and the original data mounted.

```sh
python3 -B analysis/archive_screen.py "/scratch/$USER/gemma4/results"
python3 -B -m unittest discover -s tests
```

The script selects the last non-skipped task result in sorted shard order, then intersects task IDs across passes within each cohort. It reads one corresponding trace per task and pass. No paths to task files, task IDs, prompts or model responses are in the saved counts. Unobserved counter keys mean zero. The script prints one labeled JSON object per group. The saved JSON uses those labels as keys.

- `hit_k` counts traces, `runs_k` counts individual streaks, `any_reuse` ignores result changes, and `any_repeat` compares single-call action/result pairs anywhere.
- `identical_pair`, `later_different`, `later_non_submit`, `before_interruption` and `early_candidate_resolved` are the successive columns of the second table.
- As a cross-check, the original Gemma arms reproduced the recorded resolved totals of 72 and 24. Those totals were read from task results. Patches were not regraded.

Configuration records in the adjacent checkouts are `Gemma4_paper_track/loops/arms.tsv`, `Gemma4_paper_track/gate1/gate1.py` and the READMEs in `Gemma4_kaggle_repo/post_train/v31/{qwen_teacher,freshswe,deepseek_freshswe}`. The script needs the private archives to recompute the tables. The synthetic tests run independently.
