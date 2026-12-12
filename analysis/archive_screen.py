"""Descriptive screen of previous v31 task archives. Prints counts only.

Run with Python 3.9+ on a CPU node. Pass the path to the gemma4/results
directory. No dependencies, model calls, or writes to the archives.
"""
import json
import sys
from collections import Counter
from pathlib import Path


def load_rows(folder):
    """Match the paper's last non-skipped row in sorted shard order."""
    rows = {}
    for path in sorted(folder.glob("shard_*/task_results.jsonl")):
        for line in path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            row = json.loads(line)
            if row.get("error") != "SKIPPED_DEADLINE":
                task = row["instance_id"]
                rows[task] = (path.parent / "traces" / ("trace_" + task + ".json"),
                              bool(row.get("resolved")))
    if not rows:
        raise ValueError("No task results in " + folder.name)
    return rows


def screen(steps):
    """Count repeats across tool-bearing steps, including calls made in batches.

    For result comparisons require single-call steps. The trace does not
    necessarily identify individual results inside a batch.
    """
    counts = Counter(traces=1)
    previous = None
    seen = set()
    seen_actions = set()
    trigger_key = None
    depths = {}
    solo_depth = 0
    interrupted = False
    last_size = 0
    for step in steps:
        if step.get("source") != "agent":
            continue
        if (step.get("extra") or {}).get("author") not in (None, "swe_agent", "swe_baseline_agent"):
            continue
        calls = step.get("tool_calls") or []
        if not calls:
            continue
        counts["tool_steps"] += 1
        counts["calls"] += len(calls)
        counts["batch_steps"] += int(len(calls) > 1)
        keys = [(c["function_name"], json.dumps(c.get("arguments") or {}, sort_keys=True))
                for c in calls if c.get("function_name")]
        counts["unnamed"] += len(calls) - len(keys)
        if len(set(keys)) < len(keys):
            counts["within_step"] = 1
        if seen_actions.intersection(keys):
            counts["any_reuse"] = 1
        seen_actions.update(keys)
        depths = {key: depths.get(key, 0) + 1 for key in keys}
        for depth in depths.values():
            if depth in (2, 3, 5, 10):
                counts["hit_" + str(depth)] = 1
                counts["runs_" + str(depth)] += 1

        result = (step.get("observation") or {}).get("content")
        size = (step.get("metrics") or {}).get("prompt_tokens") or 0
        if trigger_key and 0 < size < last_size:
            interrupted = True
        last_size = size
        warning = isinstance(result, str) and '"budget_warning"' in result
        if len(calls) != 1 or not keys:
            previous = None
            interrupted = interrupted or (trigger_key is not None and warning)
            continue
        key = keys[0]
        name = key[0]
        solo_depth = solo_depth + 1 if previous and key == previous[0] else 1
        if solo_depth == 3:
            counts["solo_hit_3"] = 1
        signature = (key, result) if isinstance(result, str) and result.strip() else None
        if signature is None:
            counts["missing_content"] += 1
        elif signature in seen:
            counts["any_repeat"] = 1
        if trigger_key and key != trigger_key and signature and signature not in seen:
            counts["later_different"] = 1
            if name != "submit_patch":
                counts["later_non_submit"] = 1
                if not interrupted:
                    counts["before_interruption"] = 1
        if signature:
            seen.add(signature)
        if not trigger_key and previous and signature and signature == previous[1]:
            counts["identical_pair"] = 1
            trigger_key = key
            counts["first_pair_" + (name if name in {
                "run_command", "read_file", "edit_file", "write_file"
            } else "other")] = 1
        if trigger_key and warning:
            interrupted = True
        previous = key, signature
    counts["without_tool_steps"] = int(counts["tool_steps"] == 0)
    return counts


def report(label, runs, ids):
    total = Counter(tasks=len(ids))
    for run in runs:
        for task in sorted(ids):
            path, solved = run[task]
            counts = screen(json.loads(path.read_text(encoding="utf-8"))["steps"])
            counts["resolved"] = int(solved)
            if counts["identical_pair"]:
                counts["pair_resolved"] = int(solved)
                counts["early_candidate_resolved"] = int(solved and counts["before_interruption"])
            total.update(counts)
    print(label, json.dumps(total, sort_keys=True), flush=True)


def main(root):
    def group(*names):
        return [load_rows(root / name) for name in names]

    def common(runs):
        return set.intersection(*(set(run) for run in runs))

    gemma = group("loops_ctrl_v31_a100", "loops_ctrl_v31_a100_r2")
    small = group("loops_ctrl_12b_v31_a100", "loops_ctrl_12b_v31_a100_r2")
    teacher = group("qwen38_teacher_v31")
    ids = common(gemma + small + teacher)
    for label, runs in [("prior_31b", gemma), ("prior_12b", small), ("prior_qwen27b", teacher)]:
        report(label, runs, ids)
    qwen = group("fresh_qwen38_s1", "fresh_qwen38_s2")
    deepseek = group("ds_flash_s1", "ds_flash_s2")
    ids = common(qwen + deepseek)
    report("fresh_qwen27b", qwen, ids)
    report("fresh_flash", deepseek, ids)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
