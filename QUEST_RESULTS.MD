# Questionnaire Evaluation Results Documentation

## Overview

This document describes the evaluation results stored in the Elasticsearch index (`questionnaire_metrics`). These metrics represent the comprehensive quality assessment of generated questionnaires across multiple dimensions including correctness, creativity, difficulty, clarity, and pedagogical appropriateness.

## Database Connection

- **Host**: localhost:9200
- **Index**: `questionnaire_metrics`
- **Type**: Document store optimized for analytics and visualization
- **Security**: Disabled (xpack.security.enabled=false)

## Overall Statistics

- **Total Evaluated Questionnaires**: 105
- **Evaluation Coverage**: 0.73% of generated questionnaires (105 out of 14,394)
- **Evaluation Period**: August 2025

**Critical Finding**: Only a tiny fraction (< 1%) of generated questionnaires have been evaluated, representing a significant bottleneck in the evaluation pipeline.

## Document Structure

### Sample Document Schema

```json
{
  "questionnaire_id": "Engenharia_..._openai_gpt4_1_mini_portuguese_2025-08-09T19:45:13.437700",
  "evaluation_date": "2025-08-24T23:44:37.876730",
  "generator_metadata": {
    "model_name": "gpt-4.1-mini",
    "generator_name": "OpenAI_GPT4.1Mini_Portuguese",
    "discipline": "Engenharia",
    "theme": "Engenharia Univesp - Fenômenos de Transporte - 07º Bimestre",
    "title": "Engenharia Univesp - Fenômenos de Transporte - 07º Bimestre",
    "generation_date": "2025-08-09T19:45:13.437000"
  },
  "questionnaire_metrics": {
    "total_questions": 10,
    "avg_creativity_level": 1.2,
    "avg_difficulty_level": 1.3,
    "avg_clarity_level": 3.0,
    "avg_cognitive_level": 1.5,
    "avg_diversity_score": 0.454,
    "correctness_rate": 1.0,
    "iwf_compliance_rate": 1.0,
    "guardrails_compliance_rate": 1.0,
    "coverage_level": 2,
    "coverage_name": "ADEQUADA",
    "balance_mean": 1.3,
    "balance_std": 0.458,
    "redundant_pairs_count": 0,
    "similarity_redundancy_pairs": 0
  },
  "question_metrics": [
    {
      "question_index": 0,
      "question_stem": "Segundo Heráclito...",
      "creativity_level": 1,
      "creativity_name": "BÁSICO",
      "difficulty_level": 1,
      "difficulty_name": "FÁCIL",
      "clarity_level": 3,
      "clarity_name": "MUITO_CLARA",
      "cognitive_level": 1,
      "bloom_category": "LEMBRAR",
      "correctness_one_correct": true,
      "correctness_content_consistent": true,
      "diversity_score": 0.508,
      "iwf_compliance_score": 1.0,
      "guardrails_appropriate": true,
      ...
    }
  ]
}
```

## Overall Metrics Summary

| Metric | Mean | Median | StDev | Min | Max | Interpretation |
|--------|-----:|-------:|------:|----:|----:|----------------|
| **Clarity Level** | 2.948 | 3.000 | 0.187 | 2.000 | 3.000 | Excellent - questions are very clear |
| **Cognitive Level** | 1.949 | 2.000 | 0.598 | 1.000 | 3.200 | Low - mostly recall/comprehension |
| **Creativity Level** | 1.555 | 1.600 | 0.343 | 1.000 | 2.000 | Low - basic to standard questions |
| **Difficulty Level** | 1.591 | 1.667 | 0.320 | 1.000 | 2.000 | Easy - mostly low difficulty |
| **Diversity Score** | 0.533 | 0.531 | 0.085 | 0.300 | 0.772 | Moderate - reasonable alternative variety |
| **Correctness Rate** | 0.990 | 1.000 | 0.041 | 0.750 | 1.000 | Excellent - nearly perfect correctness |
| **IWF Compliance** | 0.937 | 0.967 | 0.095 | 0.333 | 1.000 | Very good - few writing flaws |
| **Guardrails Compliance** | 1.000 | 1.000 | 0.000 | 1.000 | 1.000 | Perfect - no inappropriate content |
| **Coverage Level** | 1.990 | 2.000 | 0.325 | 1.000 | 3.000 | Adequate - good topic coverage |
| **Balance (Mean)** | 1.580 | 1.600 | 0.318 | 1.000 | 2.000 | Moderate difficulty distribution |
| **Balance (StDev)** | 0.355 | 0.400 | 0.205 | 0.000 | 0.866 | Low variance - consistent difficulty |

### Key Observations

**Strengths**:
- **Perfect Safety**: 100% guardrails compliance - no inappropriate content generated
- **High Correctness**: 99% of questions have exactly one correct answer
- **Excellent Clarity**: Average clarity level of 2.95/3.0 - questions are very well-formulated
- **Good IWF Compliance**: 93.7% compliance with item writing best practices

**Areas for Improvement**:
- **Low Creativity**: Average 1.55/3.0 - questions mostly test basic recall
- **Low Cognitive Level**: Average 1.95/5.0 - limited higher-order thinking
- **Easy Difficulty**: Average 1.59/3.0 - questions are predominantly easy
- **Limited Challenge Diversity**: Most questionnaires cluster around easy difficulty

## Distribution by Model

| Model | Evaluations | % of Total | Creativity | Difficulty | Correctness | IWF |
|-------|------------:|-----------:|-----------:|-----------:|------------:|----:|
| gpt-4.1-mini | 18 | 17.1% | 1.743 | 1.743 | 0.994 | 0.922 |
| deepseek-r1:latest | 14 | 13.3% | 1.393 | 1.621 | 0.982 | 0.814 |
| gpt-4.1-nano | 13 | 12.4% | 1.747 | 1.755 | 0.992 | 0.935 |
| qwen3:latest | 12 | 11.4% | 1.561 | 1.567 | 1.000 | 0.967 |
| phi4:latest | 12 | 11.4% | 1.529 | 1.529 | 0.983 | 0.984 |
| mistral-small:latest | 10 | 9.5% | 1.394 | 1.411 | 0.983 | 0.975 |
| gpt-oss:20b | 10 | 9.5% | 1.551 | 1.591 | 0.983 | 0.980 |
| claude-sonnet-4-20250514 | 4 | 3.8% | 1.550 | 1.500 | 1.000 | 0.950 |
| sabia-3 | 4 | 3.8% | 1.444 | 1.444 | 0.975 | 0.946 |
| claude-3-5-haiku-20241022 | 4 | 3.8% | 1.475 | 1.475 | 1.000 | 0.983 |
| sabiazinho-3 | 4 | 3.8% | 1.325 | 1.325 | 1.000 | 0.929 |

### Model Performance Analysis

**Best Overall Quality (Correctness + IWF)**:
1. **qwen3:latest**: 100% correctness, 96.7% IWF compliance - Most reliable generation
2. **claude-3-5-haiku-20241022**: 100% correctness, 98.3% IWF compliance
3. **claude-sonnet-4-20250514**: 100% correctness, 95.0% IWF compliance

**Most Creative (Higher Creativity Scores)**:
1. **gpt-4.1-nano**: 1.747 - Slightly more creative questions
2. **gpt-4.1-mini**: 1.743 - Also generates more creative content
3. **qwen3:latest**: 1.561 - Moderate creativity

**Most Challenging (Higher Difficulty)**:
1. **gpt-4.1-nano**: 1.755 - Generates harder questions
2. **gpt-4.1-mini**: 1.743 - Also produces more challenging content
3. **deepseek-r1:latest**: 1.621 - Moderate difficulty

**Lowest IWF Compliance (Needs Improvement)**:
1. **deepseek-r1:latest**: 81.4% - Most item writing flaws
2. **gpt-4.1-mini**: 92.2% - Some writing issues
3. **sabiazinho-3**: 92.9% - Minor writing flaws

**Lowest Creativity (Most Basic Questions)**:
1. **sabiazinho-3**: 1.325 - Generates very basic questions
2. **deepseek-r1:latest**: 1.393 - Limited creative question design
3. **mistral-small:latest**: 1.394 - Basic question generation

## Distribution by Generator

All 11 generators in the evaluated set follow the pattern:
`{Provider}_{Model}_{Language}` (e.g., OpenAI_GPT4.1Mini_Portuguese)

| Generator | Count | % of Total |
|-----------|------:|-----------:|
| OpenAI_GPT4.1Mini_Portuguese | 18 | 17.1% |
| Ollama_DeepSeekR1_Portuguese | 14 | 13.3% |
| OpenAI_GPT4.1Nano_Portuguese | 13 | 12.4% |
| Ollama_Qwen3_Portuguese | 12 | 11.4% |
| Ollama_Phi4_Portuguese | 12 | 11.4% |
| Ollama_MistralSmall_Portuguese | 10 | 9.5% |
| Ollama_GPTOSS20B_Portuguese | 10 | 9.5% |
| Anthropic_Claude4Sonnet_Portuguese | 4 | 3.8% |
| Maritaca_Sabia3_Portuguese | 4 | 3.8% |
| Anthropic_Claude35Haiku_Portuguese | 4 | 3.8% |
| Maritaca_Sabiazinho3_Portuguese | 4 | 3.8% |

**Generator Type Distribution**:
- **OpenAI Models**: 31 evaluations (29.5%)
- **Ollama (Local) Models**: 58 evaluations (55.2%)
- **Anthropic Models**: 8 evaluations (7.6%)
- **Maritaca (Brazilian) Models**: 8 evaluations (7.6%)

## Distribution by Discipline

| Discipline | Evaluations | % of Total |
|------------|------------:|-----------:|
| Arte | 101 | 96.2% |
| Engenharia | 2 | 1.9% |
| Economia | 1 | 1.0% |
| Matemática | 1 | 1.0% |

**Critical Finding**: The evaluated set is heavily skewed toward Arte (Art), with 96.2% of evaluations from this single discipline. This represents a **severe sampling bias** and means the reported metrics are not representative of the overall dataset.

### Implications of Discipline Bias

- **Limited Generalizability**: Metrics reflect Art content characteristics, not STEM disciplines
- **Missing STEM Evaluation**: Matemática (26.8% of dataset) has only 1 evaluation
- **Engineering Under-Represented**: Engenharia (21.1% of dataset) has only 2 evaluations
- **Urgent Need**: Expand evaluation to cover all major disciplines proportionally

## Detailed Model Metrics

### gpt-4.1-mini (18 evaluations)

- **Clarity**: 2.994/3.0 - Exceptional clarity
- **Cognitive Level**: 2.335/5.0 - Higher than average (more comprehension/application)
- **Creativity**: 1.743/3.0 - Moderate creativity
- **Difficulty**: 1.743/3.0 - Moderate difficulty
- **Diversity**: 0.469 - Good alternative variety
- **Correctness**: 99.4% - Nearly perfect
- **IWF Compliance**: 92.2% - Some room for improvement
- **Coverage**: 2.0 (Adequate)

**Strengths**: Best at generating questions requiring higher cognitive levels (comprehension/application). Excellent correctness and clarity.

**Weaknesses**: Relatively lower IWF compliance compared to some competitors.

### deepseek-r1:latest (14 evaluations)

- **Clarity**: 2.619/3.0 - Good clarity (but lowest among evaluated models)
- **Cognitive Level**: 1.829/5.0 - Low cognitive demand
- **Creativity**: 1.393/3.0 - Very basic questions
- **Difficulty**: 1.621/3.0 - Easy questions
- **Correctness**: 98.2% - Very good
- **IWF Compliance**: 81.4% - **Lowest** - significant writing flaws

**Strengths**: Decent correctness rate.

**Weaknesses**: Lowest IWF compliance, lowest creativity, lowest clarity. Generates very basic, easy questions with notable item writing flaws.

### gpt-4.1-nano (13 evaluations)

- **Clarity**: 2.957/3.0 - Excellent clarity
- **Cognitive Level**: 2.392/5.0 - Highest cognitive level demand
- **Creativity**: 1.747/3.0 - **Highest** creativity
- **Difficulty**: 1.755/3.0 - **Highest** difficulty
- **Correctness**: 99.2% - Excellent
- **IWF Compliance**: 93.5% - Very good

**Strengths**: Best model for generating challenging, creative questions with high cognitive demand. Excellent across all quality metrics.

**Weaknesses**: None significant - top performer overall.

### qwen3:latest (12 evaluations)

- **Clarity**: 3.000/3.0 - **Perfect** clarity
- **Cognitive Level**: 1.771/5.0 - Moderate
- **Creativity**: 1.561/3.0 - Moderate
- **Difficulty**: 1.567/3.0 - Moderate
- **Correctness**: 100.0% - **Perfect**
- **IWF Compliance**: 96.7% - **Second highest**

**Strengths**: Perfect correctness and clarity. Very high IWF compliance. Most reliable for generating technically correct, clear questions.

**Weaknesses**: Lower creativity and cognitive level compared to GPT models.

### phi4:latest (12 evaluations)

- **Clarity**: 3.000/3.0 - **Perfect** clarity
- **Cognitive Level**: 1.729/5.0 - Low
- **Creativity**: 1.529/3.0 - Basic
- **Difficulty**: 1.529/3.0 - Easy
- **IWF Compliance**: 98.4% - **Highest**

**Strengths**: Perfect clarity and nearly perfect IWF compliance. Generates very clean, well-formatted questions.

**Weaknesses**: Low creativity and cognitive level. Questions are quite basic.

### Claude Models (8 total evaluations)

**Claude Sonnet 4** (4 evaluations):
- Perfect correctness (100%)
- Moderate creativity (1.550)
- Good IWF compliance (95.0%)

**Claude 3.5 Haiku** (4 evaluations):
- Perfect correctness (100%)
- Very high IWF compliance (98.3%)
- Moderate creativity (1.475)

**Overall**: Claude models show consistent quality with perfect correctness but limited sample size for strong conclusions.

### Maritaca Models (8 total evaluations)

**Sabia-3** (4 evaluations):
- Lower creativity (1.444)
- Lower correctness (97.5%)
- Moderate IWF compliance (94.6%)

**Sabiazinho-3** (4 evaluations):
- **Lowest creativity** (1.325)
- Perfect correctness (100%)
- Lower IWF compliance (92.9%)

**Overall**: Maritaca models show mixed results - excellent correctness but very low creativity. Questions are very basic.

## Metric Interpretations

### Creativity Level (1-3 Scale)
- **1 (BÁSICO)**: Memorization - "What is...?", "Who...?", "When...?"
- **2 (PADRÃO)**: Comprehension - "Explain...", "Compare...", "Why...?"
- **3 (CRIATIVO)**: Application - "Imagine if...", "How would you...", Scenarios

**Dataset Average**: 1.555 - Most questions are basic recall with some comprehension.

### Difficulty Level (1-3 Scale)
- **1 (FÁCIL)**: Explicit information in content
- **2 (MÉDIO)**: Requires inference between concepts
- **3 (DIFÍCIL)**: Complex synthesis of multiple concepts

**Dataset Average**: 1.591 - Most questions are easy, directly answerable from content.

### Clarity Level (1-3 Scale)
- **1 (CONFUSA)**: Ambiguous or poorly worded
- **2 (CLARA)**: Well-formulated and understandable
- **3 (MUITO CLARA)**: Exemplary precision

**Dataset Average**: 2.948 - Nearly perfect clarity across all questions.

### Cognitive Level (1-5 Bloom's Taxonomy)
- **1 (LEMBRAR)**: Recall information
- **2 (COMPREENDER)**: Explain ideas
- **3 (APLICAR)**: Use information
- **4 (ANALISAR)**: Examine and connect
- **5 (AVALIAR/CRIAR)**: Judge or produce

**Dataset Average**: 1.949 - Questions primarily test recall and comprehension.

### Diversity Score (0-1, Cosine Distance)
- **0.0-0.3**: Low diversity - alternatives very similar
- **0.3-0.6**: Moderate diversity - reasonable variety
- **0.6-1.0**: High diversity - alternatives very distinct

**Dataset Average**: 0.533 - Moderate diversity, acceptable alternative quality.

### IWF Compliance Rate (0-1)
Fraction of questions passing all 7 item writing flaw checks:
1. Plausible distractors
2. No vague terms
3. No grammar clues
4. No absolute terms
5. Similar length distractors
6. No K-type confusion

**Dataset Average**: 0.937 - 93.7% compliance, very good but room for improvement.

## Critical Findings and Recommendations

### 1. Evaluation Pipeline Bottleneck

**Issue**: Only 105 out of 14,394 questionnaires (0.73%) have been evaluated.

**Recommendations**:
- Scale evaluation infrastructure (parallel processing, batch evaluation)
- Prioritize evaluation of high-value questionnaires (e.g., STEM disciplines)
- Consider faster evaluation models for initial screening

### 2. Severe Discipline Sampling Bias

**Issue**: 96% of evaluations are from Arte, leaving STEM disciplines virtually unevaluated.

**Recommendations**:
- Implement stratified sampling: evaluate proportionally across disciplines
- Priority evaluation for Matemática (26.8% of dataset, only 1 evaluation)
- Priority evaluation for Engenharia (21.1% of dataset, only 2 evaluations)

### 3. Low Creativity and Cognitive Level

**Issue**: Questions predominantly test basic recall (creativity=1.56, cognitive=1.95).

**Recommendations**:
- Revise prompts to encourage higher-order thinking
- Provide examples of creative, application-based questions in prompts
- Consider separate generation pipelines for different cognitive levels
- **Best model for this**: Use gpt-4.1-nano (highest creativity=1.747, cognitive=2.392)

### 4. Low Difficulty Levels

**Issue**: Most questions are easy (difficulty=1.59), limiting assessment range.

**Recommendations**:
- Generate difficulty-stratified question sets
- Prompt models to create challenging questions explicitly
- Use gpt-4.1-nano (highest difficulty=1.755)

### 5. DeepSeek-R1 Quality Issues

**Issue**: deepseek-r1:latest has significantly lower IWF compliance (81.4%) and creativity (1.393).

**Recommendations**:
- Investigate prompt compatibility with DeepSeek architecture
- Consider excluding or heavily post-processing DeepSeek generations
- Alternative: Use phi4, mistral-small, or gpt-oss:20b from Ollama options

### 6. Model Selection Strategy

**For Maximum Correctness + Clarity**:
- **qwen3:latest**: 100% correctness, perfect clarity, 96.7% IWF

**For Creative, Challenging Questions**:
- **gpt-4.1-nano**: Highest creativity (1.747), difficulty (1.755), cognitive level (2.392)

**For Best IWF Compliance**:
- **phi4:latest**: 98.4% IWF compliance, perfect clarity

**For Production Balance**:
- **gpt-4.1-nano** or **qwen3:latest** depending on whether creativity or correctness is priority

## Query Examples

### Get evaluations by model

```json
GET /questionnaire_metrics/_search
{
  "query": {
    "term": {
      "generator_metadata.model_name": "gpt-4.1-mini"
    }
  }
}
```

### Get evaluations by discipline

```json
GET /questionnaire_metrics/_search
{
  "query": {
    "term": {
      "generator_metadata.discipline": "Matemática"
    }
  }
}
```

### Get high-performing questionnaires

```json
GET /questionnaire_metrics/_search
{
  "query": {
    "bool": {
      "must": [
        { "range": { "questionnaire_metrics.correctness_rate": { "gte": 0.95 } } },
        { "range": { "questionnaire_metrics.iwf_compliance_rate": { "gte": 0.90 } } },
        { "range": { "questionnaire_metrics.avg_creativity_level": { "gte": 1.5 } } }
      ]
    }
  }
}
```

### Aggregate average metrics by model

```json
GET /questionnaire_metrics/_search
{
  "size": 0,
  "aggs": {
    "by_model": {
      "terms": { "field": "generator_metadata.model_name" },
      "aggs": {
        "avg_correctness": { "avg": { "field": "questionnaire_metrics.correctness_rate" } },
        "avg_creativity": { "avg": { "field": "questionnaire_metrics.avg_creativity_level" } }
      }
    }
  }
}
```

## Maintenance Scripts

- **Analysis Script**: `tools/analyze_elasticsearch.py` - Generates statistics and exports to JSON
- **Output**: `elasticsearch_stats.json` - Complete statistics in JSON format for programmatic access

## Future Enhancements

1. **Evaluation Acceleration**: Scale to evaluate remaining 14,289 questionnaires
2. **Discipline Balance**: Implement stratified evaluation across all disciplines
3. **Temporal Analysis**: Track metric trends over time as models improve
4. **Comparative Studies**: A/B testing of different generation prompts
5. **Automated Feedback Loop**: Use evaluation results to refine generation prompts
6. **Model Benchmarking Dashboard**: Real-time comparison of model performance
7. **Question Bank Curation**: Automatically select high-quality questions for production use
