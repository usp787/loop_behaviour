# Start a literature review on repeated tool calls in coding agents

Use this as the first message in a new session in `loop_behaviour`.

> Read `literature_review_prompt.md` and carry out the review it describes. Treat our proposed contribution as a hypothesis to challenge.

---

You are starting a fresh research session. Conduct a critical literature review through the date of this session. Write `literature_review.md` in this repository and give me a short decision memo in chat. Search the web and primary literature. This session is for research and study design. Leave the prior repositories unchanged and do not run experiments, use paid inference, queue jobs, commit or push.

## Research problem

I study coding agents that repeat an ineffective tool call **after receiving its result**. I have access to one H200 at a time on Northeastern's Explorer cluster. Local models around 8–12B are practical. An inexpensive external API may provide a comparison if the inputs and terms permit. This project is independent of the former Kaggle venue, deadline and submission format.

**Main question.** When a coding agent repeats an unsuccessful action, can we identify a different action that increases the probability of passing the task tests from that same state under the same remaining budget? Can the agent learn this behavior and retain it when the intervention is removed?

Read these local files before searching.

1. `study_plan.md` and `analysis/README.md` here. Inspect `analysis/archive_screen.py` if the definitions matter. Treat these as preliminary research notes.
2. In the adjacent `../Gemma4_paper_track` checkout, read `findings.md` §§2–7, including the withdrawn claims, and check key numbers against `ablation/ablation_G1.md` through `ablation_G4.md` and `ablation/ablation_control.md`.
3. For the training hypothesis read `loops/loops_reason_10_13.md` §9, `gate1/README.md` and `opsd_assessment.md` §1 there. Treat `loops/literature.md` as a dated search seed. The early deduplication replay sometimes removed pre-loop history. Do not use its headline reduction as clean causal evidence.
4. If needed, the adjacent `../Gemma4_kaggle_repo/post_train/v31/` READMEs for `qwen_teacher`, `freshswe` and `deepseek_freshswe` describe why the archived comparisons are confounded. If a checkout is unavailable, state the limitation and continue with accessible evidence.

The earlier study found that temperature and context changes altered repetition with little measured change in resolution. A forced planning step looked promising in selected one-step replays. Whole-task recovery remains uncertain. The newer archive screen found large differences across configurations. These observations motivate hypotheses and do not establish family-specific causes.

## Questions to answer

1. **Which phenomena are the same?** Separate text degeneration, duplicates within one assistant response, exact cross-turn repeats after feedback, nonconsecutive returns, semantic cycles, malformed calls, automatic harness retries, justifiable rechecks and repeated work after compaction. Map each paper to a precise event and denominator. Examine Xiaomi MiMo specifically. What evidence actually measures our cross-turn event?
2. **What generalizes?** Compare models, sizes, thinking modes, decoding, context policy, quantization, tool schemas and tasks. Distinguish the chance of starting a repeat from the chance of continuing after k identical calls. Look for controls that separate selection of already sticky states from causal reinforcement by repeated text. Identify credible counterexamples and explain what would falsify each account.
3. **What restores progress?** Compare reminders, constrained resampling, result rewriting, state-specific diagnostics, forced planning, context edits, tool redesign, restarting and branching. Distinguish replay probabilities, changed behavior, no re-entry, verified progress, terminal resolution and cost. Find same-state controlled comparisons, null results and adverse effects such as premature stopping. Ask whether an intervention would help equally at ordinary non-loop failures.
4. **Which failed traces can teach?** Compare first-later-action preference pairs, corrected continuations, negative-only training, on-policy self-distillation (OPSD), feedback-conditioned teachers and RL. Examine loops without natural exits, exits caused by warnings, actions that require later evidence, oversampling of long runs and selection bias from successful branches. Which results hold with no hints at test time? Separate offline training from fresh student rollouts and external teachers from self-teaching.
5. **What is left to contribute?** Try to disprove the novelty of (a) matched cross-family persistence after feedback, (b) identifying which repeat states are recoverable at equal cost, and (c) testing verified same-state alternatives against first-later-action supervision for real repository repair. Identify the strongest competing explanation and nearest prior result for each. Recommend one primary study, one fallback and a result that would justify stopping before training.

## Search strategy and evidence

Start with the works below. Follow citations in both directions, especially papers released since October 2026. Search beyond the seed list using terms such as “stuck in loop”, “tool-call repetition”, “action recurrence”, “trajectory stagnation”, “repeated base command”, “action calibration”, “harness feedback”, “counterfactual rollout replay”, “loop recovery” and “on-policy reminder distillation”. Include negative studies and evidence outside coding when it tests a mechanism.

- [SWE-Gym](https://arxiv.org/abs/2412.21139), [SWE-smith](https://arxiv.org/abs/2504.21798), [MiMo-V2.6 report](https://mimo.xiaomi.com/blog/mimo-v2-6-tool-call-repetition), [DeLoop](https://arxiv.org/abs/2610.19376).
- [Feedback That Backfires](https://arxiv.org/abs/2608.23651), [Action Calibration](https://arxiv.org/abs/2610.02769), [ToolPulse](https://arxiv.org/abs/2611.19275), [LoopRoute](https://arxiv.org/abs/2611.25363), [Counterfactual Rollout Replay](https://arxiv.org/abs/2609.33875).
- [OPSD](https://arxiv.org/abs/2601.18734), [PSP](https://arxiv.org/abs/2609.29051), [OPRD](https://arxiv.org/abs/2610.21496), [FailForge](https://arxiv.org/abs/2608.08570), [SWE-Ladder](https://arxiv.org/abs/2610.33667).

Check paper identities, versions and publication status. Read the relevant methods, tables and appendices for every central claim. Cite primary links inline with section, table or figure numbers. Label abstract-only evidence, vendor reports and issue anecdotes. Include a short search log with date and coverage limits. Do not pool rates across incompatible definitions or infer causality from trajectories that happened to end well.

## Deliverables

- Open with a recommendation and the strongest evidence against it.
- Provide a compact evidence table with model, environment, unit, trigger, comparator, budget, effect on repetition, effect on task success and key limitation. Use “unreported” for missing outcomes.
- Include a novelty assessment for the three proposed contributions. Use **already demonstrated**, **partial overlap**, or **no close match found** with a primary source and remaining uncertainty.
- End with the cheapest decisive pilot on one H200. Specify matched controls, negative controls, eligible prefixes, restoration checks, independent task counts, uncertainty, cost assumptions, data rights, train/test separation and go/no-go criteria. Treat any GPU-hour or API-cost forecast as an estimate. Verify current primary pricing and terms if recommending paid use.
- In chat, explain what changed relative to `study_plan.md`, which experiment should run first and whether OPSD is justified yet.
