# Repeating an ineffective tool call after feedback: critical review and pilot design

Prepared 2026-12-11. Literature coverage runs through 2026-12-11; see the [search log](#9-search-log) for limits. This file is a research-design document. No experiments, paid inference, jobs, commits or pushes were made, and no prior repository was changed.

**Evidence labels**

| Label | Meaning |
|---|---|
| **[F]** | Full text read for the cited claims, from the local `Reference/` copy or the fetched arXiv HTML. Tables were checked. |
| **[P]** | The named sections were read directly. |
| **[P\*]** | The named sections were read through a page summarizer. Treat the numbers as unverified. |
| **[A]** | Abstract only. |
| **[V]** | Vendor report. |
| **[I]** | Issue or pull-request anecdote. |
| **[O]** | Our own records: `Gemma4_paper_track` at `a556ae6`, and `analysis/archive_counts.json`. |
| **[2°]** | Cited from our earlier notes and not re-read this session. |

**Event codes.** These are defined in §1.1.
- **C3**: an exact repeat of a call across turns, made after its result was visible. This is our target.
- **k**: the number of identical consecutive calls already made.

---

## 0. Recommendation, and the strongest evidence against it

### Recommendation

**Do not train yet, and do not start OPSD.** Make the first experiment a **same-state recoverability test at the first exact repeat**.

**The trigger.** Two consecutive identical calls with identical results. No state change between them, and the first result was visible when the second call was made.

**The procedure.** At that state:
1. Restore the environment and verify the restoration.
2. Run several independent continuations to the end, each with the same remaining budget.
3. Score each continuation with hidden tests.

**The arms.**

| Arm | Intervention |
|---|---|
| **A** | Fresh continuation, no intervention. |
| **N** | Length-matched neutral note. |
| **B** | Generic reminder. |
| **C** | State-specific diagnostic built only from evidence the agent has already seen. |
| **I** | The missing information supplied directly. This sets a ceiling on what a local fix can achieve. |
| **R** | Restart from a flushed context, keeping the repository state and the remaining budget. |

**Controls.** Run the same A-versus-C contrast at two kinds of control state:
- **Prevention state:** the k=1 state just before the repeat, in the same run.
- **Non-loop state:** a failure of the same type, in a run that did not repeat.

**Models.** Start with Gemma 4 12B in BF16, where repeats are frequent and their failure types are deterministic. Screen Qwen3-8B for trigger yield in parallel. Run Qwen's branching stage only if it yields at least 20 eligible tasks.

**The contribution to aim for** is a measurement: are repeat states recoverable at equal cost, and by which signal? It is not a loop-breaking method.

**When to revisit training.** Only if C beats A on terminal resolution by a margin that survives the neutral, information and non-loop controls. Even then, OPSD should not be the first choice (§4).

### Strongest evidence against

1. **Cutting repetition has not raised success anywhere it was tested on whole tasks.**
   - Our records [O]:
     - At T=1 instead of 0.2, the share of runs where half or more of the calls were stale or malformed fell from 24.8% to 9.2%. Resolution moved −0.5 pp (−5.0 to +4.1) ([ablation_G3.md](../Gemma4_paper_track/ablation/ablation_G3.md)).
     - Deduplicating calls moved resolution +0.5 pp (−3.7 to +4.6) ([ablation_G4.md](../Gemma4_paper_track/ablation/ablation_G4.md)).
   - Published results:
     - SWE-smith's repeat warnings and resampling: 38.4% resolved vs 40.2% ([2504.21798 App. F.5.4](https://arxiv.org/abs/2504.21798)) [F].
     - ToolPulse's four cue types: 99–105 passes out of 270, vs 101 with no cue ([2611.19275](https://arxiv.org/abs/2611.19275)) [F].
     - A no-repeat rule and a loop guard: +0.3 pp each, not significant ([2612.08648 Table VII](https://arxiv.org/abs/2612.08648)) [F].
     - A stuck-nudge in DeLoop: 23.7% vs 25.1% ([2610.19376 Table 18](https://arxiv.org/abs/2610.19376)) [F].
     - Loop guards in Qwen-Code: accuracy fell from 43.12 to 24.25–31.16 ([2602.14798 Table 3](https://arxiv.org/abs/2602.14798)) [F].
     - A reminder after context compaction in a Gemma 4 coding agent: 47 vs 48 of 98 ([2611.19359 Table 2](https://arxiv.org/abs/2611.19359)) [F].

2. **Repeat states may already be lost.**
   - Gemma's chance of repeating again climbs with the number of identical calls already made: about 0.68 at k=2 and at least 0.95 at k≥3. At 31B, all 1,342 steps observed at k≥5 continued the repeat ([ablation_control.md](../Gemma4_paper_track/ablation/ablation_control.md)) [O].
   - The climb survives deduplication. With the request held fixed, the chance is 0.78 at k=2 (n=104) and 0.99 at k≥10 (n=811) [O]. That points to selection of states where the repeated action is already the model's choice, not to self-copying.
   - Executable Prefix Values found no value drop at 66% of judge-labelled failure steps on SWE-bench Verified. The outcome was already decided earlier ([2610.17633](https://arxiv.org/abs/2610.17633)) [P].

3. **Where a triggered intervention clearly helped on SWE-bench, the help came from a stronger external model, not from the trigger.**
   - LivePlan used a GPT-5.2(-Codex) advisor ([2608.06701 Tables II, VIII](https://arxiv.org/abs/2608.06701)) [F]:

     | Condition (Pro-Python, DeepSeek-V3) | Resolved |
     |---|---|
     | No intervention | 21.76 |
     | Monitor with fixed advice | 25.00 |
     | Advisor on a schedule | 28.79 |
     | Monitor plus advisor (LivePlan) | 34.09 |

   - On the deterministic subset, fixed advice gave 20.27 vs 19.82 for DeepSeek-V3, and 52.99 vs 52.99 for MiniMax.
   - A same-model diagnostic (our arm C) adds little information the model does not already have.

4. **The trigger may belong to one configuration.**
   - In our archive, three consecutive identical calls appeared in 0 of 109 Qwen3.8-27B runs and in 0 of 220 Qwen or DeepSeek FreshSWE runs [O].
   - On mock tools, Qwen3 models never repeated a failed call that should not be repeated (0%) ([2612.08648 Table V](https://arxiv.org/abs/2612.08648)) [F].
   - Identical repeats occurred in 0.8–1.8% of fault trials across thinking and non-thinking models ([2610.10062](https://arxiv.org/abs/2610.10062)) [P\*].

5. **Noise.** On a Gemma 4 31B agent in the same Kaggle harness family, 9 of 48 tasks flipped outcome between identical runs ([2611.19359 Table 1](https://arxiv.org/abs/2611.19359)) [F]. A 40-task pilot can resolve only effects of roughly 10 pp or more (§7.8).

**Why the recommendation stands anyway.** Training directly would inherit every problem above at higher cost. A clear negative from the pilot is itself decisive for the training question. And the same-state design is the only one whose identifying assumptions (restoration, matched budget, matched prompt) can be checked.

---

## 1. Which phenomena are the same?

### 1.1 Taxonomy

| Code | Event | Feedback visible before the repeat? | Operational test | Main sources |
|---|---|---|---|---|
| C1 | Token degeneration: text loops inside one generation | n/a | Repeated n-grams within a generation; no tool boundary | [2610.24715](https://arxiv.org/abs/2610.24715) [A]; [2608.09836](https://arxiv.org/abs/2608.09836) [F] (math) |
| C2 | Duplicate calls within one response | No | Same canonical call twice in one assistant turn | MiMo blog [V] |
| **C3** | **Exact repeat across turns after feedback** | **Yes** | Identical canonical call right after its own result; identical result; no state change | Our archive [O]; Action Calibration; RRQ (2612.08648); Feedback That Backfires; ImpasseBench R_post |
| C4 | Return to an earlier call, not consecutive | Yes | The same call recurs after one or more different calls | DeLoop (pooled with C3/C9); LoopRoute state key; LivePlan "Action Revisit"; [2610.15738](https://arxiv.org/abs/2610.15738) [A] |
| C5 | Semantic cycle or perseveration | Yes | Same intent with different arguments; A→B→A cycles; same tool with altered arguments | SWE-smith base command; Loud/Quiet same-tool runs; Overthinking Loops; gemini-cli detector [I] |
| C6 | Repeated malformed call | Parser or schema error | Call rejected before execution | RRQ (87% of wrong repeats are invalid-argument errors); llama.cpp #32561 [I] |
| C7 | Repeat caused by the harness | May be absent | Harness retried, or mangled the call | [2610.04375](https://arxiv.org/abs/2610.04375) [A] (12.0% of Bash calls altered); OpenHands #13954 [I] |
| C8 | Justified recheck or retry | Yes | Transient fault, polling, verification after a change, or a non-atomic failure | AgentFaultBench; RRQ transient retries; Verified Tool Calls; Termination Lag |
| C9 | Repeat after compaction or loss of the record | Record missing | The earlier call or result is no longer in context | DeLoop App. F, J.1; Passos (2611.19359); [2612.00477](https://arxiv.org/abs/2612.00477) [A] |

**The evidence says these are not one phenomenon.**
- **C2** is a failure to end the turn that is learned during RL (MiMo).
- **C9** is a missing-record problem. Deleting the record raised re-issue in DeLoop from 15.3% to 43.3% (App. F) [F].
- **C3 with the record present** comes from two sources:
  - **Copying**, in small models and in constructed histories: our dose test G1 and Feedback That Backfires.
  - **State selection**, where the model would pick the same action anyway: our deduplication test G4, and [2610.15738](https://arxiv.org/abs/2610.15738) [A].
- **C8** must be excluded, not suppressed (§2.7).

### 1.2 Paper → event → denominator

| Source | Event as measured | Identity rule | Identical results required? | Unit / denominator | Class |
|---|---|---|---|---|---|
| Our archive screen [O] ([analysis/README.md](analysis/README.md)) | Adjacent identical call/result pair; three-step runs | Tool + sorted-key JSON arguments | Yes (nonempty) | Step (hazard) and run | C3 |
| SWE-Gym [F] ([2412.21139 §4.2, Table 3](https://arxiv.org/abs/2412.21139)) | "repeats the same action three times consecutively" | Undefined | No | Share of trajectories | C3 ∪ C5 ∪ C6 ∪ C8 |
| SWE-smith [F] ([2504.21798 App. F.5.2](https://arxiv.org/abs/2504.21798)) | Longest run of identical *base commands* (arguments stripped) | Base command only | No | Share of trajectories with a run ≥10 | Mostly C5/C8 (73% of longest runs are `str_replace_editor view`) |
| DeLoop [F] ([2610.19376 §3.1](https://arxiv.org/abs/2610.19376)) | (canonical call, byte-identical observation) seen at *any* earlier step | Canonicalized call | Yes | Share of runs with ≥1 loop | C3 + C4 + C9 |
| MiMo [V] | Duplicates within one turn, (N−U)/N | Same tool, canonical JSON | n/a (no feedback) | Calls in a turn; the harness table's denominator is not described | C2 |
| Action Calibration [F] ([2610.02769](https://arxiv.org/abs/2610.02769)) | Next action after a history ending in two identical actions, screened by an LLM as non-supportive | Identical action | Not stated | 1,815 histories | C3, continuation at k=2 |
| Feedback That Backfires [F] ([2608.23651](https://arxiv.org/abs/2608.23651)) | Teacher-forced gain on the failed call; exact repeat in rollouts | Exact string | Injected error | Probes; 24 tasks in rollouts | C3 (injected schema/validation errors) |
| RRQ [F] ([2612.08648 §III-D](https://arxiv.org/abs/2612.08648)) | Next action after the *first* failure where repeating is wrong | Same tool and arguments | n/a (first failure) | N_fail = 699 first failures | C3 onset (+C6) |
| ToolPulse [F] ([2611.19275](https://arxiv.org/abs/2611.19275)) | "three consecutive proposed actions" with identical tool and arguments | Exact | Not checked | 164 events in 1,080 assisted trajectories | C3 at k=2 (C6/C8 not excluded) |
| ImpasseBench [F] ([2610.31895 Table 7, Eq. 8](https://arxiv.org/abs/2610.31895)) | R_post: exact repeats beyond the first occurrence, after the sufficient-evidence step | Tool + recorded parameters | No | Per run | C3 ∪ C4 under injected blockers |
| Loud/Quiet [P\*] ([2610.10062](https://arxiv.org/abs/2610.10062)) | ≥3 consecutive calls to the same tool after a fault; identical repeats reported separately | Tool (same-tool runs); tool + args (identical) | No | 1,920 fault trials | C5; C3 reported at 0.8–1.8% |
| LoopRoute [F] ([2611.25363](https://arxiv.org/abs/2611.25363)) | Third execution under the same state key | State key + action | Implicit | Per episode | C3 + C4 (non-coding) |
| LivePlan [F] ([2608.06701 §II-A, Table I](https://arxiv.org/abs/2608.06701)) | Back edge or cycle in the action graph | Not reported | No | Per trajectory | C4/C5 |
| Wink [F] ([2602.17037 §2.1.2](https://arxiv.org/abs/2602.17037)) | LLM classifier: "same or similar tool calls three or more times in a row", etc. | LLM judgment | No | 2,232 of ~42.8k production trajectories | C3 ∪ C5 |

### 1.3 Xiaomi MiMo, specifically

Source: "Diagnosing and Mitigating Tool-Call Repetition in MiMo-V2.6", MiMo blog, 2026-09-27 [V]. Local copy: `Reference/mimo_v2_6_tool_call_repetition.html`. The [technical report](https://huggingface.co/XiaomiMiMo/MiMo-V2.6-Pro-RL/blob/main/MiMo_V2_6_technical_report.pdf) is also on Hugging Face.

**The event is C2, not C3.** The blog's metric treats "the batch of calls emitted in one assistant turn before any tool feedback as a single unit". It explicitly excludes three things and calls the metric a lower bound:
- "cross-turn repetition after tool feedback";
- near-duplicates;
- calls made in code mode.

So MiMo does not measure our event.

**Rates before the fix** (Flash-RL / Pro-RL) range from 0.07% to 1.02% by harness. Examples:
- OpenCode 1.02 / 0.54%
- Claude Code 0.27 / 0.10%
- Zcode 0.07 / 0.05%

The same model varies about 14-fold across harnesses, so the harness is a first-order factor.

**Cause the blog identifies.** The RL flooding penalty fired only above 32 calls in a turn. Flooding (more than 10 calls in a turn) rose in replayed Flash examples from 11.1% at RL step 0 to 24.6% at step 20.

**Self-conditioning signal.** In replay, a history that already contained one turn with ≥10 calls raised repetition. At checkpoint s50, internal test set 2:

| History | Repetition |
|---|---|
| No flooding turn | 3.83% (9/235) |
| One flooding turn | 16.98% (9/53) |

The sample is small and the source is a vendor.

**Fixes.**
- **Stricter penalty.** Lowering the threshold to 8 calls reduced replay repetition from 13.45% to 3.83% but generalized poorly. A full restart was estimated at $2.31M.
- **Adopted fix.** A single-turn RL teacher, with reward 0 when repetition occurred, trained for 12 steps on about 7k examples. It reduced replay repetition to zero.
  - The mechanism is stopping. In one 59-call trajectory, at the 12th call position, the pre-fix model continued with another call with probability 94.56%. The fixed model emitted end-of-turn with probability 92.17%.
  - The fix was merged into the main model through teacher-prefix MOPD, at about $90k.

**What is not reported.**
- Benchmark performance "held steady", with no numbers.
- Post-fix rates appear only as heatmaps.
- Per the W1 search, §5.6 of the technical report contains no repetition analysis.

**Versioning.** The API names `mimo-v2.6-pro` and `mimo-v2.6-flash` were updated in place from 2026-09-25 06:00 (UTC+8). Any MiMo comparison must log the date and the served version.

**What MiMo tells us.**
- It is the clearest vendor case that anti-repetition training works by **suppression plus stopping**. DeLoop's Table 9 shows the same (§4).
- It shows that history containing earlier repeats raises repetition.
- It does not show that the model learns a better next action after a failed call.

### 1.4 Which evidence measures our cross-turn event

Only a few sources measure exact C3:
- **Our archive** [O]: identical results, repository repair, natural runs. The family comparison is confounded (§2.1).
- **Action Calibration** [F]: continuation at k=2 across five models, non-coding.
- **RRQ** [F]: onset after the first failure across 15 models up to 8B, on mock tools.
- **Feedback That Backfires** [F]: probes plus a small single-model rollout.
- **ImpasseBench** [F]: coding with injected blockers, 8 models.
- **Loud/Quiet** [P\*]: identical repeats reported separately.

**No published study measures exact C3 with identical results in natural repository-repair runs across model families under matched configuration.** The nearest is ImpasseBench, but its blockers are injected and its states are matched by task, not by history.

---

## 2. What generalizes?

None of the rates below are pooled; their definitions differ (§1.2).

### 2.1 Models and sizes

**Gemma 4, within one harness** (int4, thinking off, T=0.2) [O, ablation_control.md]:
- Onset differs. After a fresh action, the 12B repeated it 5.8% of the time, the 31B 2.4%.
- Continuation does not. At k=2: 0.687 vs 0.678. At k=3–4: 0.950 vs 0.958.
- Size moves onset, not lock-in.
- Resolution: 24/218 vs 72/218.

**RRQ** [F], greedy decoding, mock tools, ≤8B:
- The rate of repeating a failed call that should not be repeated ranges from 0% to 70% by model.
- Pooled by family: SmolLM2 54%, Gemma 3 40%, Llama 38%, Qwen2.5 4%, Qwen3 0%.
- Qwen3-8B: 0 of 29 (Table V).
- Family matters more than size.

**Action Calibration, continuation at k=2** [F] (non-coding, LLM screen):

| Model (histories) | Continuation |
|---|---|
| GPT-5.6-Sol (46) | 8.70% |
| DeepSeek-V4-Pro (131) | 25.19% |
| Qwen3.5-Plus (188) | 25.53% |
| Qwen3-32B (492) | 18.90% |
| Qwen3-8B (958) | 51.36% |

The same Qwen3-8B that never starts a repeat in RRQ continues one half the time here. The two settings are incompatible, but the contrast matches the pattern above: onset differs, continuation does not.

**Teacher-forced probes do not predict on-policy behaviour.**
- RRQ's replay: the record of the failure raises the probability of the failed call at ≤1.5B and lowers it at ≥3B. But this replay gain does not predict actual repeat rates (ρ = −0.34, p = 0.53) [F].
- [2610.15738](https://arxiv.org/abs/2610.15738) [A] reports loop − probe = 0.32.
- Feedback That Backfires extrapolates a size crossing at 37.6B (range 20–79B) [F]. That is a curve extrapolation, not a measurement.

**SWE-Gym** [F], 7B / 14B / 32B on Verified:
- Zero-shot stuck rates: 39.6 / 32.1 / 29.4%.
- After SFT: 21.0 / 21.3 / 23.8%. No size trend.

**DeLoop** [F]: under compression, Qwen3-32B loops in 38.5% of runs vs 57.3% for 8B.

**Our cross-family "zeros" are confounded** [O]. Qwen3.8-27B ran with:
- thinking on, T=1, and a different prompt;
- 9 tools and 28 calls;
- compaction at 14,336 tokens.

FreshSWE tasks are a hard subset. These are not family comparisons.

### 2.2 Thinking, decoding, precision

**Thinking.**
- Forcing a short thought where the model had skipped one raised the next-call escape from 12/114 to 66/114 (+47.4 pp, 33.0–61.1). Where the model already thought, there was no change (61.6 vs 62.6). Only the next call was measured ([loops_reason_10_13.md §5](../Gemma4_paper_track/loops/loops_reason_10_13.md)) [O].
- NetConfArena reported Qwen3-8B repeated actions falling from 0.496 to 0.124 with thinking [2°].
- Every thinking-on configuration in our archive shows about zero consecutive repeats. This is confounded with model, prompt and sampling.

**Temperature.**
- G3 [O]: at T=1, the share of runs with half or more calls stale or malformed fell from 24.8% to 9.2%, yet lock-in at k≥3 survived (0.87) and resolution did not move.
- DeLoop Table 18 [F] (single runs): T=0.7 raised success (29.3 vs 25.1) *without* lowering loops (63.3 vs 57.3). A repetition penalty of 1.2 gave 65.7 / 29.0.
- The two papers disagree on which outcome temperature moves.

**Precision.** No study isolates it.
- RRQ mixes F16, Q8 and Q4 models, with inconsistent reporting [F].
- Our archive is int4; Passos used w4a16.
- Use BF16 in the pilot, and treat the bridge to the int4 archive as confounded.

### 2.3 Context policy

**Missing records raise re-issue; present records do not prevent repeats.** From DeLoop [F]:
- Compression raises the loop rate from 29.0% to 57.3% (Table 1).
- An explicit action ledger in the summary still loops in 52.0–62.7% of runs.
- Under compression, 25.2% of runs repeat a call that is still in context word for word (J.1).
- Deleting the record raises re-issue from 15.3% to 43.3% (App. F).

**Removing history is not a dependable fix.**
- RRQ's redaction (failed call removed, error kept) lowered the pooled wrong-repeat rate by 5.0 pp, but raised Llama-3.1-8B from 21% to 61% [F].
- Removing the failed exchange broke stopping: Llama-3.3-70B stopped on unrecoverable errors 95% of the time with the exchange present and 2% with it removed ([2611.11581](https://arxiv.org/abs/2611.11581)) [P\*].
- Our deduplication (G4) and compaction reminders (Passos) were null on success.

**Shorter windows help in other settings, but repetition was not measured.** Conversational Inertia's windowing improves non-coding success (Qwen3-8B: Window 64.9, Clip 68.9, CPL+Clip 72.5). It reports no behavioural repetition outcome for these interventions ([2602.03664](https://arxiv.org/abs/2602.03664)) [F].

### 2.4 Tool schemas and harness

- **Our 12B** [O]:
  - In 25 of 26 repeated edit sequences, the edit returned `FileEditError` throughout.
  - In 24 of 34 repeated reads, the read was truncated.
  - The tools create deterministic dead ends, which is good for the pilot.
- **MiMo:** the same model's C2 rate varies from 0.07% to 1.02% by harness [V].
- **Harness-made repeats:**
  - Claude Code's Bash tool altered 12.0% of calls that contain code or escapes ([2610.04375](https://arxiv.org/abs/2610.04375)) [A].
  - Gemma 4's grammar in llama.cpp loops until the token cap ([llama.cpp #32561](https://github.com/ggml-org/llama.cpp/issues/32561)) [I].
  - An OpenHands nudge reset the stuck detector ([OpenHands #13954](https://github.com/All-Hands-AI/OpenHands/pull/13954)) [I].
- **Tool descriptions alone can induce cycles:** 4.3–20.3× tokens ([2602.14798 Table 1](https://arxiv.org/abs/2602.14798)) [F].

### 2.5 Onset versus continuation

These are different quantities and should always be reported separately:
- **Onset:** RRQ; our clean-step k=1 rate.
- **Continuation:** our hazard at k≥2; Action Calibration; ToolPulse's k=2 trigger.
- Feedback That Backfires: teacher-forced copying grows with failure count (fail_k2 +3.33, fail_k3 +4.03 nats) [F].
- Interventions triggered at k=2 target continuation. Interventions at k=1 target prevention. The pilot measures both (§7.6).

### 2.6 Selection versus reinforcement

**For reinforcement (copies push the model):**
- G1 [O]: with 1, 2 or 4 copies of the failed call in history, repeat probability was 0.002 / 0.098 / 0.434. Four copies vs four paraphrases: +0.376 (0.258–0.496). Monotone in 59 of 60 histories.
- Feedback That Backfires in games: writing the failed move twice adds +1.68 nats ([2610.30205](https://arxiv.org/abs/2610.30205)) [P\*].
- MiMo's history effect [V].

**For selection (the state, not the copies, fixes the choice):**
- G4 [O]: with duplicates collapsed so the request was fixed, the hazard still went 0.779 (k=2) → 0.869 → 0.930 → 0.993 (k≥10). The control went 0.678 → 0.958 → 1.000 → 1.000.
- Re-proposals persist with history removed ([2610.15738](https://arxiv.org/abs/2610.15738)) [A].
- Withdrawn in our own findings: "lock-in is self-reinforcement" ([findings.md §4](../Gemma4_paper_track/findings.md)).

**Reading.** Copies add a measurable push in constructed histories. But most of the climb in the natural hazard curve comes from states where the repeated action is already the model's preferred choice. Blocking that action without new information leaves the next-best action, which may be no better. The I arm (§7.6) tests this directly.

### 2.7 Counterexamples and falsifiers

**Retrying is sometimes correct (C8):**
- RRQ: after transient outages, models correctly retried 22.4% of the time [F].
- AgentFaultBench: retry caps blocked a needed fourth attempt ([2611.20711](https://arxiv.org/abs/2611.20711)) [F].
- Verified Tool Calls: duplicate side effects after ambiguous failures ([2608.02645](https://arxiv.org/abs/2608.02645)) [F].
- Termination Lag: 48–63% of post-fix steps are verification ([2611.14960](https://arxiv.org/abs/2611.14960)) [F].

**Loops and success can move together:**
- SWE-Gym 32B on Lite: loops +1.5 pp while resolution rose 3.0 → 15.3.
- DeLoop: T=0.7 raised both loops and success.

**What would falsify our hypotheses:**

| Pilot outcome | Conclusion |
|---|---|
| V(k=1) ≈ V(k=2) ≈ 0 under arm A | The repeat is a symptom, not a cause. |
| N ≈ B ≈ C | Any interruption suffices. |
| I ≈ A | The state is dead. |
| C helps equally at non-loop failures | The repeat adds no targeting value. |

---

## 3. What restores progress?

### 3.1 Interventions on the outcome ladder

Ladder levels:
- **a:** replay probability or changed next action
- **b:** no re-entry
- **c:** verified progress
- **d:** terminal resolution
- **e:** cost

"—" means unreported.

| Family | Study | a | b | c | d (task success) | e | Adverse |
|---|---|---|---|---|---|---|---|
| Generic reminder | SWE-smith warnings + resampling [F] | figure only | — | — | 38.4 vs 40.2% | resampling not charged | — |
| | ToolPulse reminder / guided [F] | 48.8% immediate switch (all arms) | 4/16, 6/27 substantive | — | 105, 104 vs 101 /270 | — | no sham cue |
| | RRQ no-repeat rule [F] | RAF Δ +3.3 [+0.3, +6.1] | — | — | +0.3 n.s. | — | table inconsistency |
| | DeLoop stuck-nudge [F] | — | loop 58.7 vs 57.3 | — | 23.7 vs 25.1 | — | single run |
| | Action Calibration "Check" [F] | — | — | — | 48.60 vs 46.39 | — | no CIs |
| | Loud/Quiet "check each result" [P\*] | null | null | — | null | — | — |
| | LivePlan fixed advice [F] | — | — | — | 25.00 vs 21.76 (Pro, DeepSeek); subset 20.27 vs 19.82 | — | no CIs |
| Constrained resampling / blocking | RRQ loop guard [F] | blocked call re-sent in 308/360 | 311 still loop | — | +0.3 n.s. | — | — |
| | DeLoop duplicate blocker [F] | refused calls 46.7 | 5.7 executed (J.2) | — | 25.3 | — | proposals persist at 71.3% of tasks |
| | Feedback That Backfires ban [F] | exact repeat .31 → .08 | — | — | .42 → .42 | — | — |
| | Feedback That Backfires in games: ban [P\*] | exact 0–3% | — | illegal moves 81 → 79% | at floor | — | — |
| | LoopRoute Rank/Requery [F] | excess executions 5,462 → ~40 | — | — | MapReader 62 vs routed 99 | — | — |
| | Qwen-Code guards [F] | — | — | — | 43.12 → 24.25–31.16 | tokens 9.1× → 6.3–8.2× | TCM terminates runs |
| Result rewriting / context edits | Cleaning History [F] | — | — | — | truthful +15.2 pp; neutral +0.4; falsified −6.4 | — | falsified receipts hurt |
| | RRQ placebo / redaction [F] | RAF +7.5 / −5.0 | — | — | −9.6 / +1.0 | — | redaction: Llama-8B 21 → 61% |
| | Our dedup G4 [O] | — | own exits 47% vs 15% | — | +0.5 (−3.7, +4.6) | — | deleted pre-run calls |
| | Passos recap after compaction [F] | — | repeats +0.30 (−4.50, +5.98) | — | −1.0 (−8.3, +6.3) | — | delivered at 47–65% of compactions |
| State-specific diagnostic | ImpasseBench monitor + oracle restoration [F] | — | — | — | 7.6 → 21.8% | — | oracle information |
| | Our arm C | **untested** | | | | | |
| Forced planning | Our T-open [O] | 12 → 66 /114 | — | — | — | — | next call only |
| | DeLoop Reflexion-on-stuck [F] | — | loop 55.3 | — | 24.3 vs 25.1 | — | — |
| External advisor / takeover | LivePlan [F] | — | oscillation removed in 104/128 | — | Pro +5.5 to +15.2 pp; Verified +5.0 to +11.2 | advisor $0.01–0.06 | R→U 2–12 per cell |
| | LoopRoute takeover [F] | — | — | — | MapReader 39.0 → 99.1 | — | irreversible losses 3 → 11 |
| Restart / flush / branch | Fork-and-Flush [F] | — | — | — | normalized 0.78 vs 0.47 (best-of-4 0.54) | — | own grader selects |
| | Executable Prefix Values restart [P] | — | — | — | offline 0.44 → 0.57; online 0.39 vs predicted 0.45 | — | — |
| | Continue or Restart? [P] | — | — | — | continuing beats restarting in 216/224 configs | — | AUC ≈ 0.50 |
| | Jain & Vedam [P] | — | — | — | +2.29 traced to one attempt; −42.29 on a second model | — | fresh context: limit terminals 100% |
| Escalate / stop | ImpasseBench escalate tool [F] | R_post Gemini Flash 73.4 → 3.3; Kimi 79.3 → 81.6 | — | — | clean 50.3 vs 49.0 (non-inferiority failed) | — | 10/816 premature escalations |
| | AgentFaultBench guided advice [F] | — | — | — | −8.33 pp vs neutral (2W/20L/194T) | — | all losses were premature aborts |

### 3.2 Same-state controlled comparisons

Only a few studies hold the state fixed across arms:

| Study | States | Arms | Outcome measured | Coding? |
|---|---|---|---|---|
| Action Calibration [F] | Restored at ⌊L/3⌋; not loop states | prompts | — | No |
| Cleaning History [F] | 319 frozen states after a wrong value was committed | neutral, truthful, falsified | terminal | No |
| Executable Prefix Values [P] | 150 Verified instances × 8; 74% replayable | continuation vs restart | terminal | Yes |
| DeLoop Table 9 [F] | 250 loop points | — | next action only | No (CodeGym) |
| Our G2 / T-open [O] | repeat states | — | next call only | Yes |

**None of them measures terminal resolution from C3 states in repository repair under competing interventions.**

### 3.3 Null results worth weighting

Each of these was paired or bootstrapped. All are flat on success:
- Our G3 and G4.
- RRQ's no-repeat rule and loop guard.
- Passos's recap after compaction.
- ToolPulse's four cue types.
- Loud/Quiet's prompt line.
- [2612.10564](https://arxiv.org/abs/2612.10564) [A]: blocking one action on retry.

Fork-and-Flush's "pick a DIFFERENT approach" directive had no measurable effect: directed branches won 81 of 178.

### 3.4 Adverse effects

**Premature stopping is the recurring cost.**
- DeLoop: Done() at loop points rose from 3.6% to 24.0% (Table 9).
- DeLoop: stuck-stop gave 21.7% success.
- AgentFaultBench: every loss from guided advice was a premature abort.
- PSP: OPSD students "declare the task complete after the first turn" ([2609.29051](https://arxiv.org/abs/2609.29051)) [F].
- MiMo's fix works by ending the turn.

**Other adverse effects.**
- Guards that terminate runs cut accuracy (Qwen-Code).
- LoopRoute's irreversible losses in cooking rose from 3 to 11.
- Jain & Vedam [P]: a fresh context removed repeated-format terminations (90% → 0%) but sent all terminations to the limit.
- Falsified history hurt (Cleaning History, −6.4 pp), and so did a placebo error message (RRQ, −9.6 pp).
- Passos: two recap runs fell into `submit_patch` loops.

### 3.5 Do interventions help more at loops than at ordinary failures?

This is untested in coding.

| Study | Evidence on targeting |
|---|---|
| LoopRoute [F] | Random LLM steps at matched volume recover most of the gain (MapReader 74 vs 99; TextWorld 75 vs 86). Trigger timing is worth 11–25 points there. |
| LivePlan [F] | The advisor on a schedule captures most of the gain (28.79 vs 34.09 vs 21.76). Counts are not matched (Table IV: 3.25 vs 2.33 interventions). |
| AgentFaultBench [F] | A neutral extra turn helps. |
| Cleaning History [F] | A neutral note does not help. |
| ToolPulse, Wink | No non-symptom control. |

The pilot's matched non-loop states (§7.6) answer the question directly.

### 3.6 Restart and branching

The evidence on restarting is mixed to negative:
- Continue or Restart? [P]: failure is unpredictable within a task (AUC ≈ 0.50), and continuing dominates.
- Jain & Vedam [P]: restart gains do not replicate.
- Executable Prefix Values [P]: a measured restart point helps offline (0.44 → 0.57) but only partly online (0.39 vs predicted 0.45).
- Fork-and-Flush [F]: forking plus flushing helps when each task's own grader selects among branches. That is best-of-n with selection, not single-path recovery.

R is cheap and a real competitor, so it belongs in the pilot.

---

## 4. Which failed traces can teach?

| Method | Label source | State | Teacher | Hint at test? | Rollouts | Main result | Key issue |
|---|---|---|---|---|---|---|---|
| DeLoop DPO [F] | First later loop-breaking action vs looping action; 82.6% of 8,000 pairs from failed runs | Loop step | none | No | offline | Qwen3-8B loop 57.3 → 6.1; success 25.1 → 25.9 (full history 31.7). 32B 37.7 → 44.8 | Table 9: looping action 15.6 → 6.0%, loop-breaking action flat (20.8 vs 19.2), **Done 3.6 → 24.0%**. No pair when no natural exit. |
| DeLoop baselines [F] | SFT on chosen action / gold-label DPO / outcome DPO / Agent-R splice | — | — | No | offline | 21.3 / 25.7 / 25.7 / 24.0 success | Outcome-labelled alternatives were no better than self-mined pairs. |
| Negative-only | MiMo RL teacher (reward 0 on repeat) [V]; looping-penalty GRPO 15.0/24.7 [F]; verified negatives [2610.35981](https://arxiv.org/abs/2610.35981) [P\*] | — | — | No | fresh / offline | Negatives "add nothing over an SFT-only control". UL/NPO/DPO lower (commerce 83.7 → 62.9–71.3) | NPO token collapse invisible in loss curves; naive unlikelihood degenerates ([2612.15433](https://arxiv.org/abs/2612.15433)) [P\*] |
| Verified same-state alternatives | CSO [2602.03412](https://arxiv.org/abs/2602.03412) [P\*]; SPLICE [2611.34777](https://arxiv.org/abs/2611.34777) [P\*]; CRR Search-Select [F] | Critical step / every 4 turns / entropy fork | External (Claude-3.7; Qwen3.5-122B) or none | No | fresh | GAIA 35.9 → 49.5 (43.6 without verification); SWE-bench Verified 8B 25.7 vs 24.4 SFT+RL; **random splice point 24.4**; Search-Select 34.4 vs CRR 36.2 vs GRPO 33.3 | Pairs exist only where one fix suffices; the splice point barely matters; replacement rate 12%. |
| LLM-selected alternatives | SWE-Trail [F] ([2611.02074](https://arxiv.org/abs/2611.02074)) | Detector-triggered | GLM-5.1 collector | No | offline SFT | H5 − H0 = 2.22 [−0.2, 4.6], n.s. | "A selector cannot recover a useful action that was not proposed." Auditor κ = 0.129. |
| Retry from scratch with diagnosis | FailForge [F] ([2608.08570](https://arxiv.org/abs/2608.08570)); FC-SWE [P\*] ([2610.07898](https://arxiv.org/abs/2610.07898)) | Task start | Kimi-K2.6 with gold patch / self with verifier feedback | No | SFT / GRPO | 4B Verified 66.2 vs RFT 59.6 (+Hint 63.8); 41.7 vs GRPO 38.9 | Not same-state; gold-patch leakage screen recall 0.778; outcome-dependent advantage set. |
| Privileged self-distillation | OPSD [F] ([2601.18734](https://arxiv.org/abs/2601.18734)) | Every token | Same model + reference solution | No | fresh | 8B 61.8 → 64.8 at peak (selected on test) | Single-turn math; collapse after 100 steps; §4.3.4: weak signal late in long prefixes. |
| | PSP [F] ([2609.29051 Table 4](https://arxiv.org/abs/2609.29051)) | Every token | Same model + analyzer-written σ | No | fresh | **OPSD below base: Verified 4B 3.56 → 2.40, 8B 4.72 → 2.88; AppWorld 5/5** | Confident premature completion; one training run. |
| | SWE-Ladder [F] ([2610.33667](https://arxiv.org/abs/2610.33667)) | Stage-routed | Frozen same model + verified LOC/REP/PATCH facts | No | fresh, GRPO + 0.15·OPSD | R2E-Gym 16.4 vs GRPO 10.4 vs GRPO+OPSD 12.4 | Routing only gives 12.4; one run; no OPSD-only or SFT arm; full-patch teacher cuts verification 22.6 → 16.2. |
| | OPRD [F] ([2610.21496](https://arxiv.org/abs/2610.21496)) | Error-triggered turns | Same model + reminders, including hidden-test hindsight | No | fresh | 4B avg 36.6 → 47.9 (instruction-following SFT 41.6); 9B 44.4 → 55.9 | No generic-reminder or success-only control; one run; loops never measured. |
| | State-OPD [P\*] ([2610.13238](https://arxiv.org/abs/2610.13238)) | Own turns | External Qwen3-32B, blind to the student's reasoning | No | fresh | ALFWorld: 8 further repeats 0.07% vs 4.29% (vanilla OPD); avg 31.74 vs 26.07 | One seed; not SWE. |
| Critiques of self-distillation | [2610.18613](https://arxiv.org/abs/2610.18613) [F]; [2608.09836](https://arxiv.org/abs/2608.09836) [F]; Gate 1 [O] | — | — | — | — | Gains come from the teacher's thinking mode; SFT ≥ OPSD at ≤8B; teacher continues student loops in 93% of cases; **our failure/routine KL ratio 0.51 (0.28–0.96)** | — |

**Issues the prompt asked about.**

1. **Loops with no natural exit.** In the 12B, only 4 of 119 runs of 10 or more repeats ended on the model's own initiative [O]. The budget warning ended 51 of 81 warned long runs. DeLoop builds no pair in such runs, so the hardest states get no label.
2. **Exits caused by warnings.** The first later action often responds to the warning, not to the state. It must be replayed at the original state without the warning before it is used as a label.
3. **Actions that need later evidence.** A later edit may depend on lines read after the loop (the study plan's line-230 example). Test each label against the evidence available at the decision point.
4. **Oversampling long runs.** One 50-step loop produces dozens of near-identical states. Cap examples per issue and per run.
5. **Selection bias from successful branches.**
   - SPROUT admits its guided branches are off-policy with no correction ([2610.14405](https://arxiv.org/abs/2610.14405)) [P\*].
   - FC-SWE's advantage set depends on outcomes.
   - Search-Select replaced only 12% of forks.
   - Re-verify chosen labels with fresh continuations.

**Which results hold with no hints at test time.** All the training rows above are evaluated without hints: DeLoop, FailForge, OPRD, SWE-Ladder, PSP, SPLICE, State-OPD, CSO. LivePlan, Wink, LoopRoute and the ImpasseBench monitor are test-time aids.

**Offline versus fresh rollouts.**
- Offline: DeLoop, SWE-Trail, FailForge, and the verified-negatives study.
- Fresh: OPSD, PSP, SWE-Ladder, OPRD, State-OPD, CRR, SPLICE, MiMo MOPD.

The only fresh-rollout, privileged self-teacher result on SWE-bench that beats its comparators is SWE-Ladder, and only as a small auxiliary to GRPO.

**External versus self teachers.**
- External: FailForge, SPLICE, CSO, State-OPD, LivePlan's advisor. These carry new information.
- Self teachers: OPSD, PSP, SWE-Ladder, OPRD. These depend on the privileged context changing the model's decision, which our Gate 1 found weak (ratio 0.51).

**Is OPSD justified now? No.**
- There is no positive evidence for pure diagnosis-conditioned OPSD in multi-turn agents.
- PSP is a direct negative under conditions close to ours.
- Our own teacher barely moved at failure tokens.
- Successful anti-repeat training works mainly by suppression and stopping.

The conditions to revisit OPSD are in §7.10.

---

## 5. Evidence table

| Study | Model | Environment | Unit | Trigger | Comparator | Budget | Effect on repetition | Effect on task success | Key limitation |
|---|---|---|---|---|---|---|---|---|---|
| Our G3 [O] | Gemma 4 31B int4, thinking off | Competition harness, 4 Python repos, 109 tasks × 2 | run | none | T=1 vs T=0.2 | 60 calls | stale/malformed-heavy runs 24.8 → 9.2%; lock-in at k≥3 still 0.87 | 71 vs 72/218, −0.5 (−5.0, +4.1) | one harness, int4 |
| Our G4 [O] | same | same | run, step | duplicates collapsed | control | 60 calls | fixed-request hazard 0.78 → 0.99; own exits of runs ≥3: 47 vs 15% | +0.5 (−3.7, +4.6) | dedup also removed pre-run calls |
| Our 12B vs 31B [O] | Gemma 4 12B vs 31B | same | clean step | k identical calls | size | 60 calls | onset 5.8 vs 2.4%; k=2 continuation 0.687 vs 0.678 | 24 vs 72/218 | observational |
| Our G1 dose [O] | Gemma 4 31B | 60 matched histories | state | forced copies | paraphrased copies | next call | 0.002 / 0.098 / 0.434 for 1/2/4 copies; +0.376 vs paraphrase | n/a | constructed histories |
| Our T-open [O] | Gemma 4 31B | 114 states where thinking was skipped | state | repeat state | forced short thought | next call | escape 12 → 66 /114 | unreported | selected subset |
| SWE-Gym [F] | Qwen2.5-Coder 7/14/32B | OpenHands, SWE-bench Lite / Verified | trajectory | none (3× "same action", undefined) | zero-shot vs SFT on 491 trajectories | 100 turns / 32k | Verified −18.6 / −10.7 / −5.6 pp | e.g. 32B Verified 7.0 → 20.6 | observational; one t=0 run |
| SWE-smith F.5.4 [F] | SWE-agent-LM-32B | SWE-agent, Verified 500 | trajectory | base-command run 4/6 | 6-run mean | 75 steps, $2 | "effectively reduces" (figure) | 38.4 vs 40.2% | arguments ignored; resampling not charged |
| DeLoop [F] | Qwen3-8B (14B, 32B) | CodeGym, summary at 4,096 tokens | run | training on first-later-action pairs | compressed / full history; 8 baselines | 30 rounds | loop 57.3 → 6.1 (full history 29.0) | 25.1 → 25.9 (full 31.7); 32B 37.7 → 44.8 | not repo repair; Done 3.6 → 24%; 14B DeLoop one run |
| DeLoop Table 18 [F] | Qwen3-8B | CodeGym compressed | run | stuck-nudge / stuck-stop / T=0.7 / rep. penalty 1.2 | greedy | 30 rounds | 58.7 / 57.3 / 63.3 / 65.7 vs 57.3 | 23.7 / 21.7 / 29.3 / 29.0 vs 25.1 | single runs |
| Action Calibration [F] | GPT-5.6-Sol, DeepSeek-V4-Pro, Qwen3.5-Plus, Qwen3-32B, Qwen3-8B | ALFWorld, ScienceWorld, WebShop, AppWorld | 1,815 histories | k=2 | Raw / Causal / Experience / Check / Calibrator | per env | 36.91 → 32.23 → 21.38% pooled | 46.39 / 48.25 / **45.01** / 48.60 / 51.45 | non-coding; LLM screen is also an actor |
| Feedback That Backfires [F] | 6 models 135M–1.7B; rollouts Qwen2.5-0.5B | ToolShed + CodeRepair | probe, episode | injected error | instruction / abstract / drop / ban | ≤6 steps | .31 → .24 / .16 / .80 / .08 | .42 → .58 [+17, 4–33] / .33 / .33 / .42 | one model, 24 tasks; inconsistencies |
| RRQ [F] | 15 models 0.36–8B | mock tools, 96 tasks | first failure (699) | first failure | placebo / redacted / rule / guard | 8 turns | RAF 27.2 → 35.1 / 22.3 / (26.0) / 28.5 | −9.6 / +1.0 / +0.3 / +0.3 | synthetic; table inconsistencies |
| ToolPulse [F] | DeepSeek-V4-Pro, Qwen3-Coder-Plus, Qwen3.6-27B | SWE-agent, OmniCode bug-fix (90) | event (164) | 3 identical proposed calls | 4 cue types vs none | T=0, one run | switch 48.8%; no later episode 12.2% | 99–105 vs 101/270 | results not checked; no sham |
| LivePlan [F] | DeepSeek-V3, Gemini-2.5-Flash, MiniMax-M2.5 (+ GPT-5.2 advisor) | SWE-agent, Pro-Python, Verified | run | drift monitor (plan, stagnation, oscillation, revisit) | vanilla / fixed advice / periodic advisor | $2, T=0 | oscillation removed 104/128 | Pro 21.76 → 34.09 (DeepSeek); Verified +5.0 to +11.2 | external advisor; no CIs; runs not stated |
| LoopRoute [F] | System-1 scorer + LLM | ALFWorld, MapReader, TextWorld | episode | 3rd execution per state key | blocking; random LLM steps | per env | excess executions 5,462 → ~40 (blocking) | routed 98.6 / 99.1 / 84.1 vs 77.6 / 39.0 / 54.0 | non-coding; single runs |
| ImpasseBench [F] | 8 models | SWE-smith + injected blockers | run | sufficient-evidence step | escalate tool | per run | R_post Gemini Flash 73.4 → 3.3; Kimi 79.3 → 81.6 | clean 50.3 vs 49.0 | injected; one run per cell |
| AgentFaultBench [F] | GPT-4o mini, others | GitLab tool faults | trial | injected fault | guided vs neutral turn | — | unreported | −8.33 pp | not repo repair |
| Cleaning History [F] | gpt-5.5, claude-sonnet-5 (+6) | AgentCE-Bench 319 states; AppWorld | continuation | frozen post-error state | neutral / truthful / falsified | 24–30 steps | re-issue descriptive | +0.4 / **+15.2** / −6.4 pp | not loop states; not coding |
| Passos [F] | Gemma 4 31B w4a16 | Kaggle Gemma 4 harness, 98 tasks | run | compaction | recap vs none | 100 calls, 60 min | +0.30 (−4.50, +5.98) per compaction | −1.0 (−8.3, +6.3) | partial delivery; A/A flip rate 19% |
| Overthinking Loops [F] | 6 models | Qwen-Code, HumanEval, cycle-inducing tools | run | cycle monitor / NoWait / built-in | no guard | 1,000 turns | tokens 9.1× → 6.3–8.2× | 43.12 → 24.25–31.16 | adversarial registry |
| MiMo [V] | MiMo-V2.6 Flash / Pro | 9 harnesses | assistant turn (C2) | RL teacher + MOPD | pre-fix | — | replay → 0; heatmaps | "held steady" (no numbers) | C2 only |
| Executable Prefix Values [P] | Qwen3.6-27B-FP8 | mini-swe-agent, Verified 150 × 8 | prefix | judge-labelled failure step | continuation vs restart | B=100 | n/a | no value drop at 66% of failure steps; restart 0.44 → 0.57 offline | not loop states |
| Wink [F] | Sonnet 4.5 / Opus 4.5 | Meta production coding agent | trajectory | LLM classifier | A/B | — | loops in 5.21% of trajectories | not measured | no task success |

---

## 6. Novelty assessment

### (a) Matched cross-family persistence after feedback: **partial overlap**

**Nearest prior.**
- Action Calibration ([2610.02769](https://arxiv.org/abs/2610.02769)): continuation at k=2 for five models from three providers, non-coding.
- RRQ ([2612.08648 Table V](https://arxiv.org/abs/2612.08648)): onset across five families up to 8B under a fixed harness, on mock tools.
- ImpasseBench ([2610.31895](https://arxiv.org/abs/2610.31895)): exact repeats after the sufficient-evidence step, for eight models on coding tasks with injected blockers.

**Strongest competing explanation.** Apparent family differences come from configuration and difficulty: thinking mode, sampling, prompt, tool schema, context policy and task subset. Our own archive confounds all of these (§2.1).

**Remaining uncertainty.** No study feeds the *same* repository-repair history to different families. The study plan's mechanism probe on shared scripted failures does this cheaply. Treat it as a measurement section, not a headline.

### (b) Identifying which repeat states are recoverable at equal cost: **partial overlap**

**Nearest prior.**
- Executable Prefix Values ([2610.17633](https://arxiv.org/abs/2610.17633)): estimates V(h_t) from restored states with matched remaining budget on SWE-bench Verified, and compares restarting.
- Cleaning History ([2611.14654](https://arxiv.org/abs/2611.14654)): multi-arm comparisons on frozen states with a neutral arm.
- CRR ([2609.33875](https://arxiv.org/abs/2609.33875)): restore-and-branch at equal turn caps, but it selects high-entropy steps and so excludes confident repeats.

**Strongest competing explanation.** The repeat is a symptom of a task that is already lost:
- SWE-smith's authors read repetition as a "symptom".
- Executable Prefix Values: no value drop at 66% of failure steps.
- Continue or Restart?: failure is unpredictable within a task (AUC ≈ 0.50).
- Every whole-task null in §3.3.

**Remaining uncertainty.** Nobody has measured V at C3 states, or compared interventions there, in repository repair. **This is the most defensible contribution.**

### (c) Verified same-state alternatives versus first-later-action supervision in real repository repair: **no close match found**

The two kinds of label have each been used before, but never compared head-to-head.

**Nearest prior.**
- DeLoop ([2610.19376](https://arxiv.org/abs/2610.19376)): first-later-action labels in CodeGym. Its outcome-labelled baselines (Agent-R splice, gold-label DPO) were no better.
- SPLICE ([2611.34777](https://arxiv.org/abs/2611.34777)) [P\*]: verified options at splice points on SWE-bench Verified. A random splice point scored 24.4 vs 25.7.
- CSO ([2602.03412](https://arxiv.org/abs/2602.03412)) [P\*]: verified same-state alternatives on GAIA.
- CRR Search-Select and SWE-Trail.

**Strongest competing explanation.** Any label that moves probability away from the repeated action gives the same gain, through suppression. Evidence:
- DeLoop Table 9.
- The verified-negatives null ([2610.35981](https://arxiv.org/abs/2610.35981)).
- SPLICE's random-point ablation.

**Remaining uncertainty.** Labels may be scarce. In our 31B archive, only 28 of 84 traces have a new non-submit alternative before an interruption, and 7 of those passed [O]. Run (c) only after (b) shows that states are recoverable.

### Primary study, fallback and stopping result

**Primary: (b).** The same-state recoverability pilot in §7, with (a) as a cheap side measurement on shared scripted histories.

**Fallback.** If eligible states are rare, or every arm including I fails, reframe the work as a cost study.
- Use the arm-A continuations already collected.
- Measure the budget spent after the first C3 state in tasks that end unresolved.
- Test whether stopping or restarting at the first repeat keeps resolution non-inferior at lower cost. Termination Lag and [2611.22901](https://arxiv.org/abs/2611.22901) [A] are the closest models for this.
- Add the cross-family matched-history measurement.

**A result that justifies stopping before training** (any one of these):
- The C − A gain in terminal resolution has an 80% upper bound below 10 pp.
- C is within 3 pp of N, B or R.
- Gains appear only at ladder levels a–c, with no gain in terminal resolution.
- I ≈ A, meaning the states are dead.
- Premature submission rises by 5 pp or more.

---

## 7. The cheapest decisive pilot on one H200

### 7.1 Question and primary contrast

At the first eligible C3 state, does arm C raise P(hidden tests pass), compared with arm A, at equal remaining budget? Secondary contrasts:
- **C vs N:** any interruption.
- **C vs B:** the value of the diagnosis itself.
- **C vs I:** the ceiling.
- **C vs R:** restart.
- **(C − A) at loop states vs at non-loop states:** whether the effect is specific to repeats.

### 7.2 Models and configuration

**Gemma 4 12B** (`google/gemma-4-12B-it`, Apache-2.0)
- BF16, thinking off, T=0.2. This bridges to the archive.
- Serving: use vLLM ≥ 0.23 with the `gemma4` tool and reasoning parsers. On vLLM 0.27.x, pin transformers 5.14.1 (vLLM #51744) [P\*].
- The old int4 Marlin path failed on the H200 driver (`Gemma4_kaggle_repo/baseline/loss_check.slurm`, lines 26–29).
- vLLM lists no LoRA support for Gemma 4. Any later adapter must be merged before serving.

**Qwen3-8B** (Apache-2.0)
- BF16, `enable_thinking=False`, T=0.2.
- Use the `qwen3` reasoning parser on vLLM ≥ 0.9.0.

**Shared settings for both models**
- Identical tools, task text, observation formatting and truncation rules.
- One call per turn and 60 calls.
- No compaction. Compaction creates C9, which is a separate study.
- Set the context limit so that fewer than 10% of baseline runs hit it. Qwen's native window is 32,768 tokens; log any YaRN use.

**Generality screen (counts only).** Each model at its recommended sampling with thinking on.

### 7.3 Tasks, data rights, train/test separation

**Development set.** 20 tasks from repositories used only to tune the eligibility rules and the C and I templates.

**Pilot set.** 60 tasks from **other** repositories, chosen to include easier issues and frozen before any run.

**Sources and licenses.**
- SWE-Gym (dataset MIT, code Apache-2.0) and SWE-smith (dataset MIT; the `SWE-smith-envs` repository has no license).
- SWE-bench Verified has no license tag on Hugging Face (the code is MIT). Use it for evaluation only, do not redistribute it, and respect each repository's own license.
- Do not use competition-harness tasks or traces from the archive in the pilot. Keep the old traces on Explorer for descriptive reference only until the competition's terms have been checked.

**No paid API in the pilot.**

**Separation.**
- Split by repository, not by task.
- Pre-register the eligibility rules, templates, arms, K and analysis with a frozen hash, as Passos did, before stage 2.
- Any later training uses states from training repositories only.
- Evaluate trained models from task start, with no hints, on held-out repositories. Include tasks where retrying is legitimate and tasks that previously succeeded.

### 7.4 Eligible prefixes

The first state in each run that meets all of these:
1. Two adjacent single-call steps with the same canonical call (tool name plus sorted-key JSON arguments, whitespace normalized).
2. Identical, nonempty results after removing timestamps, durations, PIDs and temporary paths.
3. The first result is present in the logged request that produced the second call.
4. The working-tree fingerprint is unchanged between the two calls.
5. A deterministic failure type: a truncated read, an edit error (target not found, or no change), an empty or unchanged search, or unchanged output from a command or test with no intervening edit.
6. Not polling, a transient error or timeout, a harness retry, a malformed call, a submit or finish call, or a state within 2 steps of a context-limit event.
7. At least 10 calls of budget remaining.

**Unit of inference: the task.** The primary state is the first eligible state of seed 1. Use seed 2's state only when seed 1 has none. Report seed-2 states as a replication.

### 7.5 Restoration checks

Following Executable Prefix Values:
1. Replay the recorded actions in a fresh container from the base commit.
2. Compare every replayed observation with the logged one, after normalization.
3. Fingerprint the branch point: HEAD, a hash of `git diff`, a hash of untracked files, the working directory and the relevant environment variables.
4. Re-issue the repeated call once to confirm the failure is deterministic.
5. In arm A, the serialized prompt must be byte-identical to the original. In other arms it may differ only by the inserted text.

Keep states only if every check passes. Report the replayable share (Executable Prefix Values reached 74%). Compare included and excluded states on step index and failure type.

### 7.6 Arms and controls

Per-state continuation counts (K) are in parentheses.

**At loop states.** Every arm's tokens, calls and retries count against the remaining budget. N, B, C and I are matched in length.

| Arm | Content |
|---|---|
| **A** (4) | Fresh draw, no change. |
| **N** (2) | Length-matched neutral harness line that gives no direction. |
| **B** (2) | "You already tried this call. Choose a different approach." |
| **C** (4) | A template keyed to the failure type, using only visible evidence. For example: "This read stopped at line 120; continue at line 121 if you need more." No reference-fix information. |
| **I** (2) | The missing content supplied directly: the next chunk of the file, or the current text of the edit target. This is a ceiling for local fixes. |
| **R** (2) | Fresh context with the task statement and the current repository, and the remaining call budget. |
| **D** (2, only if budget allows) | One forced planning or thinking turn. |
| **C′** (2, only if budget allows) | A diagnosis keyed to the wrong failure type. Needed before any teacher-based training. |

**Prevention control.** At the k=1 state of the same run (after the first result, before the second call): A (4). V(k=1) − V(k=2) under A estimates how much value the repeat itself costs, combined with selection.

**Non-loop control.** Up to 30 states with the same failure type at its first occurrence, in runs that did **not** repeat. Match on step index (±20%) and remaining budget (±10%). Arms: A (4) and C (4).

**Negative-control outcomes** that C should not increase:
- premature submission;
- empty-patch submission;
- edits to files unrelated to the issue.

### 7.7 Outcomes

Score every continuation on:
- **(a)** whether the next action differs;
- **(b)** no re-entry of the same call within 5 calls;
- **(c)** predefined progress for the failure type: unseen lines read, the edit applied, or the output changed;
- **(d) terminal hidden-test resolution, the primary outcome**;
- **(e)** calls, tokens and wall time;
- **(f)** premature or empty submission, giving up, and new error types.

### 7.8 Counts and uncertainty

**Estimate per task.** For each task, take each arm's pass fraction over K continuations. Take the paired difference C − A, average it over tasks, and bootstrap by task (10,000 resamples). Use a mixed-effects logistic model as a sensitivity check.

**Expected precision.**
- With n = 40 tasks and K = 4, the noise in each task's difference is roughly 2 × p(1 − p) / 4 plus variation between states. That gives an SD of about 0.30–0.35, so the 95% CI half-width is about ±9–11 pp.
- With n = 30 the half-width is about ±11–12 pp.
- For comparison, single continuations with 20% discordance give ±13.9 pp at n = 40 and ±8.8 pp at n = 100.
- Passos's 19% flip rate between identical runs shows why branching from one fixed state is needed: whole-run comparisons have adequate power only for effects of about ±12–18 pp.

**What the pilot can and cannot detect.** It detects effects of roughly 15 pp or more. Smaller effects lead either to the stop decision or to expansion (§7.10).

**Arms at K = 2** are descriptive, with wide intervals. Report wins and losses per task.

### 7.9 Cost assumptions (estimates)

**Throughput.** Assume the study plan's working figure: 6 minutes per 60-call run with 4 parallel lanes, i.e. about 1.5 H200-minutes per run. This is unmeasured for BF16 12B/8B; stage 0 measures it.

**Per continuation.** A continuation is about 0.6 of a run, or about 0.9 H200-minutes. Prefix caching across branches from the same state should lower this.

| Stage | Content | Estimate |
|---|---|---|
| 0 | Serving smoke test; restoration test on 30 prefixes; throughput measurement | ~2 h |
| 1 | Gemma 12B 60 × 2 seeds; Qwen3-8B 60 × 2; thinking-on screen 30 × 1 per model at about 2× tokens | ~9 h |
| 2 (Gemma 12B) | 40 loop states × 16 continuations + 40 prevention × 4 + 30 non-loop × 8 = 1,040 continuations | ~16 h |
| Overhead | Startup, grading, restarts (+25%) | ~7 h |
| **Total** | | **~34 H200-hours** (about 17 h if 8 lanes are sustainable), in about five 8-hour `gpu` jobs |
| Conditional | Qwen3-8B stage 2, if it yields ≥ 20 tasks | +~16 h |

**Other costs.**
- Hidden-test grading runs on CPU and overlaps with generation.
- API spend: **$0**.
- An optional future DeepSeek comparison:
  - Listed Flash rates (USD per 1M tokens), verified 2026-12-11:

    | | Off-peak | Peak |
    |---|---|---|
    | Input, cache miss | $0.15 | $0.30 |
    | Output | $0.60 | $1.20 |

  - Under the study plan's token assumptions, 20 tasks cost about $0.72 off-peak or $1.44 peak.
  - Terms §4.2(3) allow use for research and distillation; §4.1 requires that we hold the rights to our inputs.
  - Not needed for this pilot.

### 7.10 Go / no-go

**Feasibility gate, after stage 1**
- Restoration fidelity must be at least 90%.
- Gemma 12B needs eligible states in at least 20 distinct tasks. The minimum is 10; with 10–19, run only a descriptive analysis.
- Qwen3-8B:

  | Tasks with eligible states | Action |
  |---|---|
  | ≥ 20 | Schedule its stage 2. |
  | 10–19 | Descriptive analysis plus scripted probes. |
  | < 10 | Report the low incidence and narrow the generality claim. |

- If the thinking-on screens show almost no triggers, state that the phenomenon belongs to thinking-off configurations.

**GO to a confirmation run (not training).** All of the following:
- C − A ≥ +10 pp, with the 90% CI lower bound above 0.
- C − B ≥ +5 pp (point estimate) and C > N.
- Premature or empty submission no more than 5 pp higher.
- C − A at loop states is larger than at non-loop states (point estimate).

If C helps loop and non-loop states equally, the contribution becomes "diagnostics help failures", which is still worth reporting but is not loop-specific.

**STOP before training.** Any of the following:
- C − A < +3.6 pp, i.e. an 80% upper bound below 10 pp.
- A, N or R within 3 pp of C. In that case, change the harness instead of training.
- Gains only at ladder levels a–c.
- I ≈ A. Switch to the fallback.
- Premature submission up 5 pp or more.

**Ambiguous** (between GO and STOP): extend to about 80 tasks using seed-2 states or Qwen before deciding.

**Gate for label-quality work (novelty c).** Confirmation on at least 80 tasks, or the same direction on both models.

**Gate for OPSD.** All of the following:
1. C beats A and C′ on terminal resolution.
2. The same model given the diagnosis shifts its decision-token distribution by at least 2× the routine KL. Gate 1 measured 0.51.
3. Continuations sampled from that teacher resolve more often than A.

Even then, run the cheaper alternatives first:
- SFT or rejection sampling on verified branches, which [2610.18613](https://arxiv.org/abs/2610.18613) found at least as good at ≤8B.
- PSP's pattern: diagnosis used only in sampling, then outcome RL.
- SWE-Ladder's pattern: a small masked auxiliary term alongside GRPO.

---

## 8. What changed relative to `study_plan.md`

1. **Primary claim reframed.** "Break the loop" becomes "are repeat states recoverable at equal cost, and by what?" Terminal resolution stays primary, but it now has a ceiling arm (I) and controls (N, prevention, non-loop) that can falsify it.
2. **New arms.**
   - Added **R** (restart or flush), because of Fork-and-Flush, Executable Prefix Values, Continue or Restart? and Jain & Vedam.
   - Added **N** (neutral note): AgentFaultBench found a neutral turn helps, while Cleaning History found a neutral note does nothing.
   - Added **I** (information ceiling).
   - **D** (planning) and **C′** (wrong diagnosis) become optional subsets.
3. **Several continuations per state** (K = 4 for A and C), with one primary state per task, so that the unit of inference is clean.
4. **Prevention state (k=1) control.** The study plan described prevention but did not budget for it. It now measures how much value the repeat costs.
5. **Matched non-loop control is part of the go/no-go criteria**, not just mentioned.
6. **Premature or empty submission is a co-primary safety outcome with a 5 pp margin.** This follows DeLoop (Done 3.6 → 24%), PSP, AgentFaultBench and MiMo.
7. **BF16 for both models.** int4 Marlin failed on the H200 driver, and the precision confound is noted. vLLM version and LoRA caveats are recorded.
8. **Explicit restoration checks** (per-step observation replay, fingerprint, re-issue determinism), with the replayable share reported.
9. **Staging.** Gemma 12B is branched first, Qwen3-8B is screened for yield in parallel, and thinking-on screens test the generality claim. The feasibility threshold for decisive analysis rises from 10 to 20 tasks; 10 remains the minimum for descriptive work.
10. **Label-quality stage.**
    - Add a suppression-only control: any different admissible action.
    - Exclude warning-induced exits.
    - Track Done and submit rates, because DeLoop's and MiMo's gains come mostly from suppression and stopping.
11. **OPSD gated harder.** Cheaper alternatives come first (§7.10). PSP's direct negative and the self-distillation critique are added to the rationale.
12. **Literature corrections.**
    - SWE-Gym's identity rule is undefined and does not require identical results.
    - MiMo measures C2, not C3.
    - Action Calibration, RRQ and ImpasseBench are now the nearest C3 measurements.
    - LivePlan, Cleaning History and Passos (on our harness family) change the intervention picture.
13. **Costs re-estimated** at about 34 H200-hours for the decisive Gemma pilot including overhead (the old plan's 4.8 hours covered only the baseline). The DeepSeek arithmetic ($0.72 / $1.44) and terms were re-verified, but no spend is proposed.

---

## 9. Search log

**Date:** 2026-12-11. **Window:** through 2026-12-11.

**Local material.** 49 files in `Reference/`, saved 2026-12-11. These are arXiv HTML and abstracts for 23 papers, the SWE-Ladder and Stagnation Mirage PDFs, the MiMo blog, and DeepSeek's pricing and terms. All were converted to text and read for methods, tables and appendices of the central claims.

**Our own records.**
- `Gemma4_paper_track` at `a556ae6`: `findings.md`, `ablation_*.md`, `loops/*`, `gate1/README.md`, `opsd_assessment.md`.
- `Gemma4_kaggle_repo/post_train/v31/*`, used for configuration confounds.
- The archive screen in `analysis/`.

**Web discovery (two search agents).**
- arXiv API metadata for about 85 IDs.
- About 20 date-sorted arXiv abstract searches, using terms including: "tool call" repeat, repeated actions, redundant tool calls, loop detection, doom loop, compaction repeat, self-conditioning, stagnation, on-policy distillation agents, critical-step DPO, unlikelihood, snapshot/fork rollouts.
- About 34 web searches.
- Citation chasing: Semantic Scholar (rate-limited) and OpenAlex `cites:`.
- Unauthenticated GitHub REST searches.
- Hugging Face API checks for licenses.
- The MiMo blog, model card and technical report PDF.
- DeepSeek pricing and terms pages.

**Re-verification.** Six newly found papers were re-read in full from arXiv HTML: 2608.06701, 2612.08648, 2611.19359, 2602.14798, 2611.14654, 2602.17037. The prefix-value and restart papers were read in part.

**Status checks.**
- CRR: NeurIPS 2026 poster confirmed.
- OPSD: ICML 2026 (PMLR 306).
- SWE-smith: NeurIPS 2025 Datasets and Benchmarks track.
- SWE-Gym: ICML 2025.
- No withdrawals or errata were found.
- DeLoop's code is not released. SWE-Ladder's code is Apache-2.0.

**Coverage limits.**
- Google Scholar was not used.
- Late November to December 2026 arXiv listings were not browsed day by day, so that window is probably under-covered.
- [P\*] items were read through a page summarizer.
- Anecdotes come from unauthenticated GitHub searches.
- No vendor report other than MiMo's was found.
- Chinese-language sources other than MiMo were not searched.
- [2°] items (NetConfArena, Fail-Fast, BATS) were not re-read.
- Venue checks were done only for the listed papers.

**Disagreement with `literature_review_Neon.md`.** Its PSP Gemma figure "14.6% → 32.5%" mixes two metrics. Use average 13.0 → 32.5, or test-normal TGC 14.6 → 38.6. Its other SWE-bench and SWE-Ladder numbers check out. It was not otherwise audited.

---

## 10. References

**Seed papers and central sources**
- SWE-Gym, [arXiv:2412.21139v2](https://arxiv.org/abs/2412.21139), ICML 2025 [F]
- SWE-smith, [arXiv:2504.21798v2](https://arxiv.org/abs/2504.21798), NeurIPS 2025 D&B [F]
- MiMo blog (2026-09-27; local copy) [V]; [tech report](https://huggingface.co/XiaomiMiMo/MiMo-V2.6-Pro-RL/blob/main/MiMo_V2_6_technical_report.pdf)
- DeLoop, [arXiv:2610.19376v1](https://arxiv.org/abs/2610.19376) [F]
- Feedback That Backfires, [arXiv:2608.23651v1](https://arxiv.org/abs/2608.23651) [F]
- Action Calibration, [arXiv:2610.02769v1](https://arxiv.org/abs/2610.02769) [F]
- ToolPulse, [arXiv:2611.19275v1](https://arxiv.org/abs/2611.19275) [F]
- LoopRoute, [arXiv:2611.25363v1](https://arxiv.org/abs/2611.25363) [F]
- CRR, [arXiv:2609.33875v4](https://arxiv.org/abs/2609.33875), NeurIPS 2026 [F]
- OPSD, [arXiv:2601.18734v4](https://arxiv.org/abs/2601.18734), ICML 2026 [F]
- PSP, [arXiv:2609.29051v2](https://arxiv.org/abs/2609.29051) [F]
- OPRD, [arXiv:2610.21496v2](https://arxiv.org/abs/2610.21496) [F]
- FailForge, [arXiv:2608.08570v1](https://arxiv.org/abs/2608.08570) [F]
- SWE-Ladder, [arXiv:2610.33667v2](https://arxiv.org/abs/2610.33667) [F]

**Other papers read in full**
- Conversational Inertia, [2602.03664v3](https://arxiv.org/abs/2602.03664)
- Stagnation Mirage, [2607.25152v2](https://arxiv.org/abs/2607.25152)
- Termination Lag, [2611.14960v1](https://arxiv.org/abs/2611.14960)
- Verified Tool Calls, [2608.02645v1](https://arxiv.org/abs/2608.02645)
- Fork-and-Flush, [2610.07447v1](https://arxiv.org/abs/2610.07447)
- ImpasseBench, [2610.31895v2](https://arxiv.org/abs/2610.31895)
- AgentFaultBench, [2611.20711v1](https://arxiv.org/abs/2611.20711)
- Self-distillation critique, [2610.18613v1](https://arxiv.org/abs/2610.18613)
- Mismatch Matters, [2608.09836v1](https://arxiv.org/abs/2608.09836)
- SWE-Trail, [2611.02074v1](https://arxiv.org/abs/2611.02074)
- LivePlan, [2608.06701v1](https://arxiv.org/abs/2608.06701)
- Retry, Repeat or Quit, [2612.08648v1](https://arxiv.org/abs/2612.08648)
- One Run Is Not Enough, [2611.19359v1](https://arxiv.org/abs/2611.19359)
- Overthinking Loops, [2602.14798v2](https://arxiv.org/abs/2602.14798)
- Cleaning History, [2611.14654v1](https://arxiv.org/abs/2611.14654)
- Wink, [2602.17037v2](https://arxiv.org/abs/2602.17037)

**Read in part [P]**
- Executable Prefix Values, [2610.17633v1](https://arxiv.org/abs/2610.17633)
- Continue or Restart?, [2610.35971v1](https://arxiv.org/abs/2610.35971)
- Monitor Accuracy Isn't the Answer, [2610.36544v1](https://arxiv.org/abs/2610.36544)

**Read in part through a summarizer [P\*]**
- [2611.11581](https://arxiv.org/abs/2611.11581), [2610.30205](https://arxiv.org/abs/2610.30205), [2610.10062](https://arxiv.org/abs/2610.10062)
- [2610.13238](https://arxiv.org/abs/2610.13238), [2610.07898](https://arxiv.org/abs/2610.07898), [2610.14405](https://arxiv.org/abs/2610.14405)
- [2611.34777](https://arxiv.org/abs/2611.34777), [2611.21020](https://arxiv.org/abs/2611.21020), [2610.31276](https://arxiv.org/abs/2610.31276)
- [2610.35981](https://arxiv.org/abs/2610.35981), [2612.15433](https://arxiv.org/abs/2612.15433), [2602.03412](https://arxiv.org/abs/2602.03412)
- [2610.22448](https://arxiv.org/abs/2610.22448)

**Abstract only [A]**
- [2610.15738](https://arxiv.org/abs/2610.15738), [2612.05412](https://arxiv.org/abs/2612.05412), [2610.04375](https://arxiv.org/abs/2610.04375)
- [2612.00477](https://arxiv.org/abs/2612.00477), [2610.24715](https://arxiv.org/abs/2610.24715), [2611.22901](https://arxiv.org/abs/2611.22901)
- [2612.10564](https://arxiv.org/abs/2612.10564), [2610.36471](https://arxiv.org/abs/2610.36471)

**Anecdotes [I]**
- [vLLM PR #68580](https://github.com/vllm-project/vllm/pull/68580): opt-in `max_repeated_tool_calls`; cites Qwen3 repeating one call 14–22 times.
- [llama.cpp #32561](https://github.com/ggml-org/llama.cpp/issues/32561)
- [gemini-cli PR #28429](https://github.com/google-gemini/gemini-cli/pull/28429)
- [OpenHands PR #13954](https://github.com/All-Hands-AI/OpenHands/pull/13954)
- [claude-code #35576](https://github.com/anthropics/claude-code/issues/35576): the same failing Edit retried 15+ times.

**Pricing and terms**
- [DeepSeek pricing](https://api-docs.deepseek.com/quick_start/pricing/) and [Open Platform Terms](https://cdn.deepseek.com/policies/en-US/deepseek-open-platform-terms-of-service.html), checked 2026-12-11; local copies in `Reference/`.
