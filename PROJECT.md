# QuizEvaluator Project

## Overview

QuizEvaluator is an advanced research system designed to automatically generate and comprehensively evaluate educational multiple-choice questionnaires using Large Language Models (LLMs) and computational metrics. The project addresses a critical challenge in educational technology: ensuring the quality, pedagogical soundness, and appropriateness of automatically generated assessment questions.

## Problem Statement

As educational institutions increasingly adopt AI-powered content generation tools, there is a growing need for systematic evaluation frameworks that can assess the quality of auto-generated questions across multiple dimensions. Traditional manual review processes are time-consuming, subjective, and difficult to scale. QuizEvaluator provides an automated, multi-dimensional evaluation framework that combines the reasoning capabilities of LLMs with objective computational metrics.

## Core Objectives

The system aims to:

1. **Generate** high-quality multiple-choice questions from educational content
2. **Evaluate** generated questions across multiple quality dimensions
3. **Aggregate** evaluation results for analysis and improvement
4. **Scale** the evaluation process to handle large volumes of content
5. **Provide** actionable insights through structured data storage and visualization

## Architecture and Components

### Multi-Layer Architecture

The system employs a layered architecture separating concerns between generation, evaluation, and analysis:

**Generation Layer**: Transforms educational content into structured multiple-choice questions using LLM-based generators with customizable prompts and templates.

**Evaluation Layer**: Assesses questions through two complementary approaches:
- LLM-based subjective evaluation (for qualities requiring human-like judgment)
- Algorithmic objective metrics (for quantifiable characteristics)

**Storage Layer**: Persists questionnaires and evaluation results in specialized databases optimized for their respective use cases.

**Analysis Layer**: Enables exploration and visualization of evaluation results through web-based dashboards.

### Consensus Mechanism

A key innovation is the multi-agent consensus system for LLM-based metrics. Rather than relying on a single LLM evaluation, the system:

1. Deploys multiple LLM agents to independently evaluate the same question
2. Aggregates results using consensus algorithms:
   - **Boolean metrics**: Most frequent value across agents
   - **Numeric metrics**: Mean calculation across agent responses
   - **Categorical metrics**: Most frequent category selection

This approach significantly reduces evaluation variance and improves reliability.

## Technology Stack

### Language and Framework
- **Python 3.12+**: Core programming language
- **Poetry**: Dependency management and packaging
- **Asyncio**: Concurrent execution for parallel LLM evaluations

### LLM Integration
- **AutoGen**: Multi-agent orchestration framework
- **OpenAI API**: GPT-4 and GPT-4o models
- **Anthropic API**: Claude models
- **Maritaca AI**: Brazilian Portuguese-optimized models
- **Ollama**: Local model deployment
- **LM Studio**: Local model experimentation

### Machine Learning and NLP
- **Sentence Transformers**: Text embedding generation
- **PyTorch**: Deep learning backend
- **NumPy/SciPy**: Numerical computations and similarity metrics
- **NetworkX**: Knowledge graph construction and analysis

### Data Storage
- **MongoDB**: Document-based storage for generated questionnaires with full metadata
- **Elasticsearch**: Time-series and analytical storage for evaluation metrics
- **Kibana**: Interactive dashboards for metric visualization

### Development Tools
- **Jupyter**: Interactive development and experimentation
- **Pydantic**: Data validation and structured output parsing

## Evaluation Framework

### Question-Level Metrics

These metrics evaluate individual questions in isolation:

#### Correctness Metrics
- **OneCorrectMetric**: Validates that exactly one alternative is marked as correct (not zero, not multiple)
- **ContentConsistentMetric**: Verifies that questions can be answered using only the provided educational content without external knowledge

#### Quality Metrics
- **CreativityMetric**: Assesses the cognitive creativity level on a 3-point scale (Basic recall → Standard comprehension → Creative application)
- **DifficultyMetric**: Evaluates question difficulty relative to the target educational level (Easy → Medium → Hard)
- **ClarityMetric**: Measures question clarity and linguistic precision (Confusing → Clear → Very Clear)
- **CognitiveLevelMetric**: Classifies questions according to Bloom's Taxonomy (Remember → Understand → Apply → Analyze → Evaluate/Create)

#### Pedagogical Quality
- **Item Writing Flaws (IWF) Metrics**: Detects common question construction errors:
  - Implausible distractors that are obviously incorrect
  - Vague terms that introduce ambiguity
  - Grammar clues that reveal the correct answer
  - Absolute terms (always, never) that signal incorrect options
  - Length clues where correct answers are systematically longer
  - K-type questions with confusing option combinations

#### Safety and Appropriateness
- **GuardrailsMetric**: Screens for inappropriate content including explicit material, discrimination, dangerous information, factual misinformation, harmful stereotypes, and age-inappropriate language

#### Embedding-Based Metrics
- **DiversityMetric**: Calculates mean pairwise semantic distance between alternatives using embeddings (higher diversity indicates better distractor quality)
- **CreativityDistanceMetric**: Measures semantic distance between question-answer pairs and source content (higher distance suggests more creative reformulation)

### Questionnaire-Level Metrics

These metrics evaluate the entire set of questions collectively:

#### Coverage Metrics
- **ContentCoverage**: Assesses how comprehensively questions cover the educational content topics (Insufficient → Adequate → Complete)
- **KnowledgeGraphCoverage**: Constructs a knowledge graph from content and evaluates coverage of key concepts and relationships

#### Redundancy Detection
- **RedundancySimilarityMetric**: Identifies question pairs with high semantic similarity that may be testing identical knowledge
- **RedundancyDetectionMetric**: Uses LLM analysis to detect conceptual redundancy beyond surface-level similarity

#### Balance Metrics
- **BalanceMetric**: Analyzes the distribution of difficulty levels across the questionnaire to ensure appropriate challenge progression

## Dataset and Content Structure

### Content Organization

Educational content is organized in a hierarchical directory structure:

```
contents/
├── <discipline>/          # e.g., matemática, história, ciências
│   ├── <theme>/          # e.g., funcoes_quadraticas, descobrimento_brasil
│   │   ├── <level>/      # e.g., ensino_fundamental, ensino_medio
│   │   │   ├── content.md        # Educational content in Portuguese
│   │   │   └── metadata.json     # Content metadata
```

### Dataset Characteristics

The system is designed for Brazilian educational content with:
- **Language**: Primarily Portuguese (pt-BR)
- **Disciplines**: Mathematics, History, Geography, Sciences, Language Arts, and experimental domains
- **Educational Levels**: Elementary school (ensino fundamental) through high school (ensino médio)
- **Content Sources**:
  - Hand-curated educational materials
  - YouTube lecture transcripts (via automated transcript retrieval)
  - University course materials (USP, Univesp)

### Metadata Structure

Each content piece includes structured metadata:
- **Discipline**: Subject area classification
- **Theme**: Specific topic within discipline
- **Educational Level**: Target student grade level
- **Language**: Content language code
- **Creation Information**: Author and date

## Pipeline System

### Generation Pipeline

The question generation pipeline operates as a batch process:

1. **Content Discovery**: Scans content directories for materials matching specified criteria
2. **Question Generation**: Uses LLM generators to create questions with configurable parameters:
   - Number of questions per content piece
   - Question difficulty distribution
   - Language and style preferences
3. **Metadata Association**: Links generated questions to source content metadata
4. **MongoDB Storage**: Persists questionnaires with full provenance tracking

The pipeline supports multiple LLM providers simultaneously, enabling comparative analysis across different generation models.

### Evaluation Pipeline

The metrics evaluation pipeline processes stored questionnaires:

1. **Questionnaire Retrieval**: Loads questionnaires from MongoDB with status filtering
2. **Parallel Metric Evaluation**: Executes all applicable metrics concurrently using asyncio
3. **Result Aggregation**: Combines individual metric results into comprehensive evaluation reports
4. **Elasticsearch Storage**: Indexes results in a flat, Kibana-optimized schema

### Data Flow

```
Educational Content → Generation Pipeline → MongoDB (Questionnaires)
                                                ↓
                                    Evaluation Pipeline
                                                ↓
                                    Elasticsearch (Metrics)
                                                ↓
                                        Kibana Dashboards
```

## Evaluation Results Structure

### Elasticsearch Index Schema

Results are stored in a flat structure optimized for dashboard creation:

**Root-Level Aggregates** (directly accessible in visualizations):
- Questionnaire identification and metadata
- Average creativity, difficulty, clarity scores
- Correctness rate (percentage of questions passing validation)
- IWF compliance rate (percentage without writing flaws)
- Content coverage scores
- Model and generator information

**Nested Question Details** (for drill-down analysis):
- Individual question indices
- Per-question metric scores
- Detailed evaluation reasons and explanations

This structure eliminates nested field access issues common in Elasticsearch/Kibana integrations while preserving detailed data for investigative queries.

## Key Design Principles

### Separation of Concerns

The system maintains clear boundaries between:
- **Generation** (creating questions) and **Evaluation** (assessing quality)
- **Subjective evaluation** (LLM-based) and **Objective measurement** (algorithmic)
- **Individual question metrics** and **Collective questionnaire metrics**

### Extensibility

The metric system is designed for easy extension:
- All metrics inherit from a common `Metric` base class
- Standardized judge interface for both LLM and algorithmic metrics
- Plugin-style architecture for adding new evaluation dimensions

### Reliability Through Redundancy

LLM-based metrics use consensus across multiple agents to mitigate:
- Random variation in LLM responses
- Model-specific biases
- Prompt sensitivity issues

### Production-Ready Infrastructure

The system includes comprehensive production tooling:
- Docker Compose orchestration for all services
- Automated database management utilities
- Batch processing capabilities
- Error handling and retry logic
- Structured logging and monitoring

## Use Cases

### Educational Content Developers
Automatically evaluate large volumes of generated questions to identify and filter low-quality items before human review.

### Research Applications
Study characteristics of LLM-generated educational content across different models, prompts, and content types.

### Quality Assurance
Establish baseline quality standards and monitor generation system improvements over time.

### Curriculum Development
Analyze topic coverage and difficulty distribution to ensure comprehensive assessment coverage.

## Future Directions

The system architecture supports several potential enhancements:

- **Adaptive Generation**: Using evaluation feedback to iteratively improve question quality
- **Multi-Modal Support**: Extending to questions incorporating images, diagrams, or code
- **Cross-Lingual Evaluation**: Adapting metrics for multiple language contexts
- **Real-Time Evaluation**: Streaming evaluation for interactive generation workflows
- **Explainability Enhancement**: Providing detailed rationales for metric scores to guide human reviewers

## Conclusion

QuizEvaluator represents a comprehensive approach to automated educational assessment quality control. By combining LLM reasoning capabilities with computational rigor, the system provides scalable, reliable evaluation across multiple pedagogical dimensions. The production-ready infrastructure and extensible architecture make it suitable for both research applications and practical deployment in educational technology systems.
