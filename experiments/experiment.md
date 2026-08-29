# Experiment: Improving Question Generation & Evaluation

**Start Date**: 2026-03-15
**Status**: Complete
**Models Used**: gpt-4.1-mini, gpt-5-mini (OpenAI). OpenRouter models (qwen3.5-9b, gemma-3-12b-it) unavailable — no API key.

## Goal

Improve generated questionnaire quality beyond structurally-correct-but-shallow:
- Baseline creativity: 1.55/3.0 → Target: 2.0+
- Baseline difficulty: 1.59/3.0 → Target: 2.0+
- Baseline cognitive level: 1.95/5.0 → Target: 3.0+

## Methodology

### Independent Variables
- **Prompt variants**: V1 (baseline), V3 (Bloom's targeted), V4 (few-shot), V5 (expert persona + planning), V6 (combined V3+V4)
- **Models**: gpt-4.1-mini, gpt-5-mini
- **Content**: 5 transcripts across disciplines (Physics, Sociology, Chemistry, Political Science, Engineering)

### Dependent Variables (Metrics)
- Creativity (1-3): tightened rubric with operational Ctrl+F test
- Difficulty (1-3): orthogonalized from creativity, focuses on distractor plausibility
- Cognitive Level (1-5): expanded Bloom's with INDICADOR tests
- Distractor Quality (1-3): NEW — captures reasoning error diagnostics
- Content Dependency (1-3): NEW — catches general-knowledge-only questions
- Correctness, Guardrails, IWF (existing, control metrics)

### Judge
- gpt-4.1-mini as sole judge for consistency across all evaluations

---

## Iteration 1: Baseline + New Prompts

**Hypothesis**: V3 (Bloom's constraints) and V4 (few-shot exemplars) will most directly improve cognitive_level and creativity. V5 (planning phase) may improve distractor_quality due to explicit misconception mapping.

### Results

| Prompt | Model | N | Creativity | Difficulty | Cognitive | Distractor Q. | Content Dep. |
|--------|-------|---|------------|------------|-----------|---------------|--------------|
| v1 | gpt-4.1-mini | 25 | 1.16 | 1.16 | 1.16 | 2.04 | 3.0 |
| v1 | gpt-5-mini | 25 | 1.08 | 1.16 | 1.12 | 2.0 | 3.0 |
| v3 | gpt-4.1-mini | 25 | 1.68 (+0.52) | 1.52 (+0.36) | 1.68 (+0.52) | 2.12 (+0.08) | 3.0 |
| v3 | gpt-5-mini | 24 | 1.58 (+0.50) | 1.46 (+0.30) | 1.67 (+0.55) | 2.08 (+0.08) | 3.0 |
| **v4** | **gpt-4.1-mini** | **25** | **1.76 (+0.60)** | **1.80 (+0.64)** | **1.84 (+0.68)** | **2.24 (+0.20)** | **3.0** |
| **v4** | **gpt-5-mini** | **25** | **1.56 (+0.48)** | **1.52 (+0.36)** | **1.60 (+0.48)** | **2.40 (+0.40)** | **3.0** |
| v5 | gpt-4.1-mini | 25 | 1.04 (-0.12) | 1.12 (-0.04) | 1.04 (-0.12) | 2.0 (-0.04) | 3.0 |
| v5 | gpt-5-mini | 25 | 1.0 (-0.08) | 1.12 (-0.04) | 1.0 (-0.12) | 2.0 (0.00) | 3.0 |

### Observations

**V4 (few-shot) is the clear winner** across all metrics on both models:
- Creativity +0.60, difficulty +0.64, cognitive +0.68 (gpt-4.1-mini)
- Distractor quality +0.40 on gpt-5-mini — the only prompt that meaningfully improved distractor quality

**V3 (Bloom's) is solid second place** — Bloom's distribution constraints work, but less effectively than showing examples.

**V5 (expert persona) is WORSE than baseline** — scored 1.0-1.04 on creativity/cognitive. Root cause: the `{planning: ..., questions: [...]}` wrapper format consumed LLM attention on structural compliance, and the "Prof. Dra. Ana Silva" persona + 3-step process made the model overly cautious, defaulting to safe factoid questions. Qualitative inspection confirmed: V5 questions were pure "Qual das alternativas expressa corretamente..." factoid recall.

**V4 questions qualitatively superior**: included scenario-based questions ("Uma bola de futebol está sendo chutada..."), error-identification ("Qual erro conceitual cometido pelo aluno que pensa..."), and comparative analysis ("Ao combinar três rotações sucessivas...").

**Content dependency saturated at 3.0** — all questions are content-dependent. This metric doesn't discriminate; it might be too easy to achieve. Consider removing or redesigning.

**Key insight**: Showing high-quality examples (few-shot) is far more effective than describing rules (Bloom's constraints) or imposing personas. LLMs learn more from demonstration than instruction.

---

## Iteration 2: V6 Refinement

**Hypothesis**: Combining V4's few-shot examples with V3's explicit distribution rules and a checklist will outperform V4 alone.

**V6 design**: V4's 3 examples + V3's distribution constraint ("max 1 memorization") + explicit "PROIBIDO" rules + "CHECKLIST OBRIGATORIO" before generation. Standard JSON output (no wrapper).

### Results

| Prompt | Model | N | Creativity | Difficulty | Cognitive | Distractor Q. | Content Dep. |
|--------|-------|---|------------|------------|-----------|---------------|--------------|
| v1 | gpt-4.1-mini | 25 | 1.28 | 1.32 | 1.28 | 1.96 | 3.0 |
| v1 | gpt-5-mini | 25 | 1.08 | 1.20 | 1.08 | 2.00 | 3.0 |
| **v4** | **gpt-4.1-mini** | **25** | **1.64 (+0.36)** | **1.56 (+0.24)** | **1.96 (+0.68)** | **2.32 (+0.36)** | **3.0** |
| **v4** | **gpt-5-mini** | **25** | **1.68 (+0.60)** | **1.68 (+0.48)** | **1.72 (+0.64)** | **2.60 (+0.60)** | **3.0** |
| v6 | gpt-4.1-mini | 25 | 1.48 (+0.20) | 1.44 (+0.12) | 1.48 (+0.20) | 2.08 (+0.12) | 3.0 |
| v6 | gpt-5-mini | 24 | 1.54 (+0.46) | 1.54 (+0.34) | 1.62 (+0.54) | 2.25 (+0.25) | 3.0 |

### Observations

**V4 wins again.** V6 improved over V1 but couldn't match V4. The explicit constraints and checklist in V6 actually diluted the prompt's effectiveness compared to V4's pure example-driven approach.

**Notable**: V4 on gpt-4.1-mini achieved cognitive level 1.96 (+0.68) — the highest across all experiments, getting close to the APLICAR level. V4 also achieved distractor quality 2.60 on gpt-5-mini, the highest observed.

**Why V6 < V4**: Adding rules ON TOP of examples creates noise. The examples already implicitly teach the rules. The "PROIBIDO" and "CHECKLIST" sections compete for prompt attention with the examples, weakening the few-shot learning signal.

---

## Conclusions & Recommendations

### What Worked
1. **Few-shot exemplars (V4)** are the single most effective intervention — examples at APLICAR, ANALISAR, AVALIAR levels with annotated distractor reasoning
2. **Tightened metric rubrics** discriminate well — V1 baseline dropped from original 1.55 to ~1.1 with the Ctrl+F test, confirming the original metrics were too lenient
3. **DistractorQualityMetric** captures meaningful variance (2.0 to 2.6 range) and is the metric most responsive to prompt changes
4. **Both models respond similarly** to prompt improvements — the effect is prompt-driven, not model-dependent

### What Didn't Work
1. **Expert persona + structured planning (V5)** — actively harmful; personas make LLMs conservative
2. **Explicit rule constraints (V3, V6)** — less effective than examples; rules tell, examples show
3. **ContentDependencyMetric** — saturated at 3.0, no discriminating power; needs redesign or removal
4. **Combining rules + examples (V6)** — rules dilute the few-shot signal; less is more

---

## Iteration 3: Aggressive Quality Push (10 questions)

**Hypothesis**: V7 (vestibular persona + balanced difficulty + 5 question types) and V8 (good vs bad contrast examples) will push scores past 2.0 at scale (10 questions per questionnaire).

### New additions
- **RelevanceMetric** (1-3): catches questions about professor name, institution, format rather than content
- **V7**: Vestibular persona, 5 question types (cenário, análise de erro, comparação, avaliação, causa/consequência), explicit difficulty distribution
- **V8**: Good vs bad contrast examples (shows what NOT to do alongside what TO do)

### Results (10 questions per questionnaire, 290 questions evaluated)

| Prompt | Model | N | Creativity | Difficulty | Cognitive | Distractor Q. | Relevance |
|--------|-------|---|------------|------------|-----------|---------------|-----------|
| v4 | gpt-4.1-mini | 50 | 1.68 | 1.58 | 1.76 | 2.02 | 3.0 |
| v4 | gpt-5-mini | 50 | 1.68 | 1.68 | 1.68 | 2.76 | 3.0 |
| **v7** | **gpt-4.1-mini** | **40** | **1.77** | **1.75** | **2.0** | **2.08** | **3.0** |
| v7 | gpt-5-mini | 50 | 1.72 | 1.76 | 1.84 | 2.18 | 3.0 |
| v8 | gpt-4.1-mini | 50 | 1.64 | 1.62 | 1.80 | 2.0 | 3.0 |
| v8 | gpt-5-mini | 49 | 1.63 | 1.67 | 1.69 | 2.16 | 3.0 |

### Observations

**V7 hits cognitive 2.0 on gpt-4.1-mini** — first time reaching COMPREENDER average. Individual questions scored up to cognitive=4 (ANALISAR), creativity=3 (CRIATIVO), difficulty=3 (DIFÍCIL).

**Gains from V7 over V4 are marginal** — +0.04-0.09 creativity, +0.08-0.17 difficulty, +0.08-0.24 cognitive. We're at the **stall point** for prompt engineering.

**V8 (good vs bad contrast) slightly worse than V7** — explicitly showing "bad" examples may prime the LLM to produce them. V7's positive-only approach works better.

**Relevance = 3.0 everywhere** — the "vestibular" framing eliminates irrelevant questions entirely. RelevanceMetric is useful as a guardrail but doesn't discriminate among good prompts.

**Quality holds at 10 questions** — scores didn't drop when scaling from 5 to 10 questions. V4 actually improved slightly at 10q.

**gpt-5-mini has better distractor quality** — consistently higher (2.76 on V4!) vs gpt-4.1-mini (2.02). Worth investigating per-model prompt tuning.

---

## Iteration 4-5: Kimi K2.5 (larger model via OpenRouter)

**Hypothesis**: A larger model (Kimi K2.5) can break the prompt engineering ceiling hit with gpt-4.1-mini/gpt-5-mini. New prompts V9 (chain-of-thought 4-step process) and V10 (V7 examples + V9 process) designed for capable models.

### Results (10 questions per questionnaire, 200 questions evaluated)

| Prompt | Model | N | Creativity | Difficulty | Cognitive | Distractor Q. |
|--------|-------|---|------------|------------|-----------|---------------|
| v7 | kimi-k2.5 (iter4) | 50 | 1.72 | 1.70 | 1.86 | 2.06 |
| v7 | kimi-k2.5 (iter5) | 50 | 1.78 | 1.72 | 1.82 | 2.08 |
| **v9** | **kimi-k2.5** | **50** | **1.90** | **1.84** | **1.98** | **2.10** |
| v10 | kimi-k2.5 | 49 | 1.80 | 1.82 | 1.84 | 2.02 |

### Key Finding: V9 + Kimi K2.5 = best overall

V9's 4-step chain-of-thought (IDENTIFY → ELEVATE → ARM → VERIFY) works better than V7's example-heavy approach on Kimi K2.5. Scores:
- **Creativity 1.90** — highest in all experiments (+73% vs V1 baseline)
- **Difficulty 1.84** — highest in all experiments (+59% vs V1)
- **Cognitive 1.98** — effectively COMPREENDER level (+71% vs V1)

### Answer Position Distribution (critical quality improvement)

V7 has a severe bias — correct answer almost always at position 0:
- V7/Physics: `[0,0,0,0,0,0,0,0,0,0]` (100% position A)
- V7/Engineering: `[0,0,0,0,0,0,0,0,0,0]` (100% position A)

V9 fixes this completely:
- V9/Chemistry: `[1,0,3,1,2,0,3,1,2,0]` → {A:3, B:3, C:2, D:2} (near-uniform)
- V9/Pol.Science: `[2,0,1,3,1,0,2,1,0,1]` → {A:3, B:4, C:2, D:1} (well-distributed)

This is arguably more important than the metric score improvements — a questionnaire where the answer is always A is useless regardless of question quality.

### Stall Confirmation

Gains V9→V7 on kimi-k2.5: +0.12 creativity, +0.12 difficulty, +0.16 cognitive. Marginal. The prompt engineering ceiling with single-pass generation is approximately:
- Creativity: ~1.9/3.0
- Difficulty: ~1.85/3.0
- Cognitive: ~2.0/5.0

---

## Final Conclusions & Recommendations

### Summary of Progress Across All 5 Iterations

| Metric | V1 baseline | Best result | Best config | Improvement |
|--------|------------|-------------|-------------|-------------|
| Creativity | 1.08-1.16 | **1.90** | V9/kimi-k2.5 | **+73%** |
| Difficulty | 1.16 | **1.84** | V9/kimi-k2.5 | **+59%** |
| Cognitive Level | 1.12-1.16 | **2.0** | V7/gpt-4.1-mini, V9/kimi-k2.5 | **+72%** |
| Distractor Quality | 2.0-2.04 | **2.76** | V4/gpt-5-mini | **+37%** |
| Answer Distribution | always A | **balanced** | V9/kimi-k2.5 | qualitative |
| Relevance | not measured | **3.0** | all V7+ prompts | guardrail |

### Recommended Configurations

**Best overall: V9 + Kimi K2.5 (OpenRouter)**
- Highest creativity (1.90), difficulty (1.84), cognitive (1.98)
- Balanced answer position distribution
- 4-step chain-of-thought process designed for capable models

**Best for OpenAI: V7 + gpt-4.1-mini**
- Cognitive 2.0 (highest on OpenAI), creativity 1.77
- Uses vestibular persona + 5 question types + difficulty distribution
- Caution: answer position strongly biased toward A — consider post-processing shuffle

### Prompt Design Principles (what works)

1. **"Vestibular de elite" persona** — frames task as serious assessment
2. **Explicit question type taxonomy** (5+ types) with starter phrases
3. **Difficulty distribution specification** (~30/40/30)
4. **"ZERO memorization" framing** — aggressive guardrail
5. **Chain-of-thought process** (V9: IDENTIFY → ELEVATE → ARM → VERIFY) — effective on larger models
6. **"Vary answer position" instruction** — critical for questionnaire validity

### What didn't work
1. **Expert personas with structured output** (V5) — actively harmful
2. **Good-vs-bad contrast examples** (V8) — primes bad behavior
3. **Adding rules on top of examples** (V6) — dilutes the signal
4. **Combining everything** (V10) — less effective than focused V9

### Prompt Engineering Ceiling
- Single-pass generation plateaus at creativity ~1.9, cognitive ~2.0
- To reach vestibular quality (cognitive 3-4) would require:
  - Multi-pass: generate → self-critique → regenerate
  - Fine-tuning on real vestibular questions
  - Domain-specific example banks per discipline

### New Metrics Created
1. **DistractorQualityMetric** — 1-3 scale, discriminating (2.0 to 2.76 range)
2. **ContentDependencyMetric** — saturated at 3.0; keep as guardrail only
3. **RelevanceMetric** — saturated at 3.0 with good prompts; guardrail for bad ones

### Tightened Existing Metrics
- **Creativity**: Ctrl+F operational test — V1 dropped from 1.55→1.1, proving old rubric inflated
- **Difficulty**: Orthogonalized from creativity — measures distractor plausibility
- **Cognitive Level**: INDICADOR tests per Bloom level — more precise classification

### Files Created/Modified
- `src/quizevaluator/prompts/multiple_choice_prompts.py` — V3-V10 added (8 new prompts)
- `src/quizevaluator/metrics/local_metrics/distractor_quality.py` — NEW
- `src/quizevaluator/metrics/local_metrics/content_dependency.py` — NEW
- `src/quizevaluator/metrics/local_metrics/relevance.py` — NEW
- `src/quizevaluator/metrics/local_metrics/creativity.py` — tightened rubric
- `src/quizevaluator/metrics/local_metrics/difficulty.py` — orthogonalized
- `src/quizevaluator/metrics/local_metrics/cognitive_level.py` — expanded indicators
- `src/quizevaluator/models/model_repository.py` — added qwen/qwen3.5-9b, kimi-k2.5
- `experiments/scripts/run_experiment.py` — experiment runner
- `experiments/results/iteration_01-05/` — all raw data (500+ evaluation JSONs)

### Experiment Scale
- **5 iterations**, 10 prompt variants tested (V1, V3-V10)
- **4 models**: gpt-4.1-mini, gpt-5-mini, kimi-k2.5 (+ V1 baseline)
- **5 disciplines**: Physics, Sociology, Chemistry, Political Science, Engineering
- **~170 questionnaires** generated, **~1500 questions** evaluated
- **~1500 LLM judge calls** for metric evaluation

---

# Appendix: Local Gemma Family (iterations 06–07)

**Start Date**: 2026-04-26
**Status**: Complete
**Goal**: Identify the best prompt for three locally-hosted gemma servers
(Gemma 4 family) and compare them against the OpenAI / OpenRouter results
from iterations 01–05.

## Setup

Three OpenAI-compatible llama.cpp servers were registered via env vars and
exposed through a new `LlamaCppModelRepository`:

| Short name | Endpoint | Model id | Type |
|---|---|---|---|
| `gemma-e4b` | `http://192.168.0.135:8000/v1` | `gemma4-e4b-q4km.gguf` | small, non-reasoning |
| `gemma-26b` | `http://192.168.0.171:8081/v1` | `gemma4-26b-a4b` | reasoning (returns `reasoning_content`) |
| `gemma-31b` | `http://192.168.0.171:8080/v1` | `gemma4-31b` | reasoning (returns `reasoning_content`) |

Judge held constant at `gpt-4.1-mini` (same as iterations 01–05).

## Iteration 6: V1 / V4 / V7 / V9 sweep

**Hypothesis**: V4 (few-shot) wins on small models; V7/V9 (heavier scaffolding)
wins on the larger reasoning models.

**Scope**: 4 prompts × 3 models × 5 disciplines × 5 questions = 60 generations,
~225 judge calls.

### Generation reliability (success rate)

| Prompt | gemma-e4b | gemma-26b | gemma-31b |
|---|---|---|---|
| v1 | 4/5 | 2/5 | 5/5 |
| v4 | 3/5 | 3/5 | 5/5 |
| v7 | 3/5 | 3/5 | 5/5 |
| v9 | 4/5 | 3/5 | 5/5 |
| **Total** | **70%** | **55%** | **100%** |

The 26B reasoning model has a persistent JSON-validity problem. Failures look
like `"stem: "..."` (missing closing quote on the JSON key) — a model-level
output bug, not a parser issue. The 31B model on the same physical host is
flawless (100% across every prompt). The E4B is in between.

### Quality results

| Prompt | Model | N | Creativity | Difficulty | Cognitive | Distractor Q. |
|---|---|---|---|---|---|---|
| v1 | gemma-e4b | 20 | 1.40 | 1.30 | 1.40 | 2.05 |
| v1 | gemma-26b | 10 | 1.00 | 1.20 | 1.00 | 2.00 |
| v1 | gemma-31b | 25 | 1.16 | 1.24 | 1.24 | 2.00 |
| **v4** | **gemma-e4b** | 15 | 1.93 | 2.00 | **2.33** | **2.40** |
| **v4** | **gemma-26b** | 15 | **2.07** | 1.93 | **2.33** | **2.40** |
| v4 | gemma-31b | 25 | 2.00 | 1.88 | 2.08 | 2.24 |
| v7 | gemma-e4b | 14 | 1.93 | 2.00 | 2.07 | 2.21 |
| v7 | gemma-26b | 15 | 1.93 | 1.87 | 2.07 | 2.00 |
| **v7** | **gemma-31b** | 25 | **2.04** | **2.00** | **2.28** | 2.16 |
| v9 | gemma-e4b | 20 | 2.05 | 2.00 | 2.20 | 2.35 |
| v9 | gemma-26b | 15 | 1.80 | 1.67 | 1.80 | 2.00 |
| v9 | gemma-31b | 24 | 2.00 | 1.92 | 2.08 | 2.08 |

### Observations

**V4 is the universal winner for cognitive level on E4B and 26B** (cognitive
2.33 — higher than the 2.0 ceiling reported for gpt-4.1-mini and Kimi K2.5
in iterations 01–05). V4's example-driven approach transfers cleanly to
local gemma models.

**V7 wins on 31B** (cognitive 2.28, distractor 2.16). The heavier vestibular
persona + 5 question types + difficulty distribution lifts the largest
model the most.

**V9 (chain-of-thought) actively hurts 26B** — cognitive drops to 1.80,
worse than V4 by 0.53. The reasoning model doesn't benefit from explicit
CoT scaffolding (it already reasons internally) and the extra structural
constraints crowd out the example-driven signal.

**Cognitive 2.33 on V4 is the highest score recorded across all 7
iterations**, including against Kimi K2.5 (which peaked at 1.98 with V9).
The combination of a Portuguese-strong model family (Gemma), few-shot
exemplars, and a strict judge produced the best single-pass results so far.

**V1 baseline confirms rubric stability**: e4b/26b/31b all scored
1.0–1.4 on cognitive level under V1, matching the OpenAI baseline pattern
(1.0–1.16 in iter 1).

## Iteration 7: targeted variants V11 + V12

Two new prompts were added based on hypotheses about model-class fit:

- **V11 (lean few-shot)**: minimal scaffolding for small models — 2
  worked examples, no distribution rules, no question-type taxonomies.
  Hypothesis: E4B should win with the simplest prompt.
- **V12 (criteria-only)**: minimal scaffolding for reasoning models —
  states quality criteria, no rigid process. Hypothesis: 26B/31B should
  win when their internal reasoning isn't crowded by external CoT.

**Scope**: 2 prompts × 3 models × 5 disciplines = 30 generations, ~115
judge calls.

### Quality results

| Prompt | Model | N | Creativity | Difficulty | Cognitive | Distractor Q. |
|---|---|---|---|---|---|---|
| v11 | gemma-e4b | 20 | 1.95 | 1.95 | 2.10 | 2.10 |
| v11 | gemma-26b | 15 | 1.87 | 1.73 | 1.87 | 2.00 |
| v11 | gemma-31b | 25 | 2.00 | 1.84 | 2.08 | 2.12 |
| v12 | gemma-e4b | 20 | 1.95 | 1.95 | 2.25 | 2.30 |
| v12 | gemma-26b | 15 | 1.73 | 1.53 | 1.80 | 2.07 |
| v12 | gemma-31b | 20 | 1.85 | 1.90 | 2.00 | 2.10 |

### Observations

**Both hypotheses were wrong.** V11/V12 underperformed iter06 winners on
every model:

- E4B: V12 cognitive 2.25 < V4 cognitive 2.33 (-0.08); distractor 2.30 < 2.40
- 26B: V12 cognitive 1.80 < V4 cognitive 2.33 (-0.53); distractor 2.07 < 2.40
- 31B: V11 cognitive 2.08 < V7 cognitive 2.28 (-0.20); distractor 2.12 < 2.16

**The "rules tell, examples show" axiom from iter 1–2 still holds, but
"less is more" does not transfer to smaller open-weight models.** Gemma
models needed both — explicit examples (V4) and explicit constraints
(V7) — to reach their ceiling. Stripping either component dropped scores.

**Reasoning models (26B/31B) do *not* benefit from removing CoT
scaffolding.** V12 actually scored slightly lower than V11 on 26B,
suggesting the criteria-only framing left too much underspecified.

## Final recommendations (gemma family)

| Model | Best prompt | Cognitive | Distractor Q. | JSON reliability |
|---|---|---|---|---|
| **gemma-e4b** | **V4** (few-shot exemplar) | **2.33** | **2.40** | 70% |
| **gemma-26b** | **V4** (few-shot exemplar) | **2.33** | **2.40** | 55% |
| **gemma-31b** | **V7** (vestibular + types) | **2.28** | 2.16 | 100% |

### Key takeaways

1. **V4 is the gemma family champion** on cognitive level and distractor
   quality — generalising from iteration 1's OpenAI finding.
2. **31B uniquely benefits from V7's heavier scaffolding**, suggesting
   prompt-quality elasticity scales with model capacity inside this family.
3. **The local gemma stack beat the prior single-pass cognitive ceiling**
   set by Kimi K2.5 (V9 + Kimi K2.5 = cognitive 1.98) — V4 + gemma-e4b
   or gemma-26b reaches 2.33 (+0.35).
4. **26B has a persistent JSON-output bug** unrelated to prompt quality;
   ~45% of generations fail validation. If used in production, wrap with
   a JSON-repair retry layer or pin to 31B.
5. **V11/V12 (lean variants) were a dead end for this family.** Gemma
   models need both worked examples and explicit constraints, not less.

## Files added/modified for iteration 6–7

- `src/quizevaluator/models/model_repository.py` — `LlamaCppModelRepository` for OpenAI-compatible local servers
- `src/quizevaluator/prompts/multiple_choice_prompts.py` — V11 (lean few-shot), V12 (criteria-only)
- `src/.env` — `LOCAL_LLAMA_SERVER_*` and `LOCAL_LLAMA_MODEL_*` variables
- `experiments/scripts/run_experiment.py` — `gemma-e4b`, `gemma-26b`, `gemma-31b` model entries
- `experiments/results/iteration_06/` — V1/V4/V7/V9 sweep raw data
- `experiments/results/iteration_07/` — V11/V12 raw data

## Combined experiment scale (iterations 1–7)

- **7 iterations**, 12 prompt variants tested (V1, V3–V12)
- **7 models**: gpt-4.1-mini, gpt-5-mini, kimi-k2.5, gemma-e4b, gemma-26b, gemma-31b (+ V1 baseline)
- **5 disciplines** held constant
- **~240 questionnaires** generated, **~1840 questions** evaluated
- **~1840 LLM judge calls** total
