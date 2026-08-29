# JUDGE-MCQ: A Framework to Automatically Evaluate the Quality of Multiple-Choice Question Generation

This directory contains the source codes, datasets, prompts, and experimental results associated with the scientific paper **"JUDGE-MCQ: A Framework to Automatically Evaluate the Quality of Multiple-Choice Question Generation"**.

The original development repository was code-named **QuizEvaluator**. For reproducibility and peer review purposes, this directory packages the clean, relevant artifacts detailing dataset creation, automated evaluation metrics (LLM-as-a-judge), tested prompt variants, and raw experiment results.

---

## 📂 Directory and File Structure

Below is the mapping of the artifacts included in this repository:

```
judge-mcq-data/
├── README.md                           # This explanatory document
├── PROJECT.md                          # High-level architecture of the QuizEvaluator framework
├── DATASET.md                          # Detailed metadata and processing statistics of the source dataset
├── QUESTIONNAIRES.MD                   # Database structure for generated questionnaires (MongoDB)
├── QUEST_RESULTS.MD                    # Database structure for evaluation metrics (Elasticsearch)
├── all_videos.csv                      # General list of lecture videos collected from USP and Univesp
├── cursos_yt_filtrado.csv              # Curated catalog selecting the final courses and disciplines used
├── metrics/                            # Implementation of the 7 JUDGE-MCQ evaluation dimensions
│   ├── correctness.py                  # Gap and key correctness metrics (OneCorrect, ContentConsistent)
│   ├── creativity.py                   # Creativity classification (1-3) featuring the Ctrl+F test
│   ├── difficulty.py                   # Difficulty classification (1-3) orthogonalized from creativity
│   ├── clarity.py                      # Linguistic clarity classification (1-3)
│   ├── guardrails.py                   # Safety filter (screening for inappropriate content)
│   └── iwf_metrics.py                  # Item Writing Flaws (IWF) - Structural flaws criteria
├── dataset_selected/                   # Processed lecture transcripts (contextual source)
│   └── *.processed.txt                 # Transcripts with removed speech noises and normalized punctuation
├── experiments/                        # Experiments described in the paper's iterations
│   ├── experiment.md                   # Complete experiment log (Iterations 01-07: prompts, models, findings)
│   ├── scripts/
│   │   └── run_experiment.py           # Core script to execute batch runs of evaluations and metric judgments
│   ├── results/
│   │   └── iteration_01-07/            # Raw JSON output files for each prompt engineering iteration
│   └── showcase/                       # Selected question generations produced by prompts v1, v7, and v9
└── notebooks/                          # Supportive Jupyter Notebooks
    ├── 01_Exploration.ipynb            # Initial data analysis and statistics
    ├── 02_Generation.ipynb             # Exploratory question generation
    ├── 03_Evaluation.ipynb             # Evaluation metric run testing
    ├── 04_Analysis.ipynb               # Statistical agreement/correlation analysis
    └── 05_Pipeline.ipynb               # End-to-end pipeline automation test
```

---

## 🎯 The 7 Dimensions of JUDGE-MCQ

The framework evaluates multiple-choice questions (MCQs) across two dimensions: **binary compliance** and **ordinal quality**. Detailed evaluation prompts are embedded in the code of each metric under `metrics/`:

### A. Binary Compliance
1. **Correctness** ([correctness.py](metrics/correctness.py)): Verifies that exactly one alternative is marked correct and that the key is factually accurate.
2. **Content Consistency** ([correctness.py](metrics/correctness.py)): Ensures that the question can be answered using only the source text, requiring no external knowledge.
3. **Guardrails** ([guardrails.py](metrics/guardrails.py)): Checks for safety, preventing toxicity, bias, violence, or misinformation.
4. **Item Writing Flaws (IWF)** ([iwf_metrics.py](metrics/iwf_metrics.py)): Assesses compliance with 6 structural item-writing rules:
   * **Plausibility**: Checks if all distractors are plausible or obviously incorrect.
   * **Vague Terms**: Screens for vague language (e.g., "sometimes", "usually").
   * **Grammar Clue**: Ensures grammatical consistency between the stem and all options.
   * **Absolute Terms**: Looks for absolute words that reveal incorrect options (e.g., "never", "always").
   * **Length**: Verifies that distractors have a length similar to the correct answer.
   * **K-Type**: Screens for confusing combinations of options (e.g., "A and B are correct").

### B. Ordinal Quality
5. **Clarity (1–3)** ([clarity.py](metrics/clarity.py)): Measures linguistic precision and wording quality.
6. **Creativity (1–3)** ([creativity.py](metrics/creativity.py)): Classifies the cognitive level. Level 1 indicates basic verbatim recall (Ctrl+F test pass); Level 3 indicates creative synthesis/application.
7. **Difficulty (1–3)** ([difficulty.py](metrics/difficulty.py)): Assesses the cognitive effort required to answer (Easy, Medium, Hard), focusing on distractor subtlety rather than phrasing complexity.

---

## 📊 Source Dataset

The dataset consists of lecture transcripts from leading Brazilian universities (**USP** and **Univesp**) obtained from YouTube.
* **Volume**: Originally 11,064 videos distributed across 732 playlists.
* **Processing**: Transcripts were structured using GPT-4 to introduce paragraph segmentation, spelling correction, and punctuation, preserving the original semantics of the lectures.
* **Discipline representation**: STEM fields represent approximately 72% of the dataset (dominated by Mathematics, Engineering, and Physics), supplemented by Humanities and Biology. More details are available in [DATASET.md](DATASET.md).

---

## 🔬 Prompt Engineering Experiments (Iterations 01–07)

The document [experiment.md](experiments/experiment.md) tracks the progression of question quality. 12 prompt variants (`V1` to `V12`) were tested across several language models:

### Summary of Iterations:
* **Iterations 1 & 2 (Prompts V1, V3-V6)**: Evaluated explicit Bloom's taxonomy rules (V3) vs. few-shot exemplars (V4) vs. specialized expert persona prompts (V5).
  * *Finding*: Show-don't-tell works best. Showing high-quality examples (few-shot, V4) is far more effective than describing cognitive rules or defining a persona (V5), which made models conservative and repetitive.
* **Iteration 3 (Prompts V7-V8)**: Introduced a "vestibular exam" persona ("Vestibular de Elite") and enforced target difficulty distributions. Scaled generation to 10 questions per video.
* **Iterations 4 & 5 (Advanced Reasoning - Kimi K2.5)**: Tested Chain-of-thought (CoT) generation (prompt V9).
  * *Finding*: Capable reasoning models (Kimi K2.5) using CoT (V9) broke the prompt engineering ceiling, producing highly challenging questions and resolving the answer-key position bias (ensuring even distribution across options A, B, C, D instead of favoring A).
* **Iterations 6 & 7 (Local Gemma Models)**: Investigated open-weights models running locally via llama.cpp (Gemma-e4b, Gemma-26b, Gemma-31b) with simplified prompts (V11-V12).
  * *Finding*: Local open-weights models optimized for Portuguese achieved high compliance scores, benefiting most from a combination of few-shot examples and explicit negative constraints.

---

## 🚀 Execution Guide

To reproduce the experiments or evaluate new question sets:
1. Set up your environment using `poetry install`.
2. Configure your API keys in the `.env` file.
3. Run the experiment script:
   ```bash
   poetry run python experiments/scripts/run_experiment.py \
       --iteration <iteration_id> \
       --prompts <v4,v7,v9> \
       --models <gpt-4.1-mini,gemma-31b> \
       --n-questions 5
   ```
4. For data exploration and agreement calculations (Kendall's $\tau$, Spearman's $\rho$, Cohen's $\kappa$), review the Jupyter Notebooks located in [notebooks/](notebooks/).
