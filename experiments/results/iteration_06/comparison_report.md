# Experiment Comparison Report

**Generated**: 2026-04-26T12:19:48.726958

## Results Table

| Prompt | Model | N | Errors | Creativity | Difficulty | Cognitive | Distractor Q. | Content Dep. | Relevance |
|--------|-------|---|--------|------------|------------|-----------|---------------|--------------|-----------|
| v1 | gemma-e4b | 20 | 0 | 1.4 | 1.3 | 1.4 | 2.05 | 3.0 | 3.0 |
| v1 | gemma-26b | 10 | 0 | 1.0 | 1.2 | 1.0 | 2.0 | 3.0 | 3.0 |
| v1 | gemma-31b | 25 | 0 | 1.16 | 1.24 | 1.24 | 2.0 | 3.0 | 3.0 |
| v4 | gemma-e4b | 15 | 0 | 1.93 (+0.53) | 2.0 (+0.70) | 2.33 (+0.93) | 2.4 (+0.35) | 3.0 (0.00) | 3.0 (0.00) |
| v4 | gemma-26b | 15 | 0 | 2.07 (+1.07) | 1.93 (+0.73) | 2.33 (+1.33) | 2.4 (+0.40) | 3.0 (0.00) | 3.0 (0.00) |
| v4 | gemma-31b | 25 | 0 | 2.0 (+0.84) | 1.88 (+0.64) | 2.08 (+0.84) | 2.24 (+0.24) | 3.0 (0.00) | 3.0 (0.00) |
| v7 | gemma-e4b | 14 | 1 | 1.93 (+0.53) | 2.0 (+0.70) | 2.07 (+0.67) | 2.21 (+0.16) | 3.0 (0.00) | 3.0 (0.00) |
| v7 | gemma-26b | 15 | 0 | 1.93 (+0.93) | 1.87 (+0.67) | 2.07 (+1.07) | 2.0 (0.00) | 3.0 (0.00) | 3.0 (0.00) |
| v7 | gemma-31b | 25 | 0 | 2.04 (+0.88) | 2.0 (+0.76) | 2.28 (+1.04) | 2.16 (+0.16) | 3.0 (0.00) | 3.0 (0.00) |
| v9 | gemma-e4b | 20 | 0 | 2.05 (+0.65) | 2.0 (+0.70) | 2.2 (+0.80) | 2.35 (+0.30) | 3.0 (0.00) | 3.0 (0.00) |
| v9 | gemma-26b | 15 | 0 | 1.8 (+0.80) | 1.67 (+0.47) | 1.8 (+0.80) | 2.0 (0.00) | 3.0 (0.00) | 3.0 (0.00) |
| v9 | gemma-31b | 24 | 1 | 2.0 (+0.84) | 1.92 (+0.68) | 2.08 (+0.84) | 2.08 (+0.08) | 3.0 (0.00) | 3.0 (0.00) |

## Legend
- **Creativity**: 1=BASICO, 2=PADRAO, 3=CRIATIVO
- **Difficulty**: 1=FACIL, 2=MEDIO, 3=DIFICIL
- **Cognitive**: 1=LEMBRAR, 2=COMPREENDER, 3=APLICAR, 4=ANALISAR, 5=AVALIAR
- **Distractor Q.**: 1=FRACO, 2=ADEQUADO, 3=EXCELENTE
- **Content Dep.**: 1=INDEPENDENTE, 2=PARCIAL, 3=DEPENDENTE
- **Relevance**: 1=IRRELEVANTE, 2=PARCIAL, 3=RELEVANTE
- Deltas shown relative to V1 baseline (same model)
