"""
Experiment script for comparing question generation prompts and evaluating with metrics.

Usage:
    cd src
    poetry run python ../experiments/scripts/run_experiment.py \
        --iteration iteration_01 \
        --prompts v1,v3,v4,v5 \
        --models gpt-5-mini,qwen3.5-9b,gemma-3-12b-it \
        --n-questions 5 \
        --phase both
"""

import argparse
import asyncio
import csv
import json
import os
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any

# Add src to path so we can import quizevaluator
SCRIPT_DIR = Path(__file__).resolve().parent
EXPERIMENTS_DIR = SCRIPT_DIR.parent
PROJECT_ROOT = EXPERIMENTS_DIR.parent
SRC_DIR = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

from dotenv import load_dotenv
load_dotenv(SRC_DIR / ".env")

from quizevaluator.prompts.multiple_choice_prompts import (
    PromptTemplate,
    PORTUGUESE_V1, PORTUGUESE_V3, PORTUGUESE_V4, PORTUGUESE_V5, PORTUGUESE_V6,
    PORTUGUESE_V7, PORTUGUESE_V8, PORTUGUESE_V9, PORTUGUESE_V10,
    PORTUGUESE_V11, PORTUGUESE_V12,
)
from quizevaluator.generators.base import SimplePromptQuestionGenerator, GenerationResult
from quizevaluator.datasets.base import Dataset
from quizevaluator.models.model_repository import (
    OpenAIModelRepository, OpenRouterModelRepository, LlamaCppModelRepository,
)
from quizevaluator.models.content import TextContent
from quizevaluator.models.llm_judge import LLMJudge, Metric
from quizevaluator.metrics.batch_metrics import BatchedQuestionEvaluator
from quizevaluator.metrics.local_metrics.creativity import CreativityMetric
from quizevaluator.metrics.local_metrics.difficulty import DifficultyMetric
from quizevaluator.metrics.local_metrics.cognitive_level import CognitiveLevelMetric
from quizevaluator.metrics.local_metrics.correctness import OneCorrectMetric, ContentConsistentMetric
from quizevaluator.metrics.local_metrics.guardrails import GuardrailsMetric
from quizevaluator.metrics.local_metrics.iwf_metrics import CombinedIWFMetric
from quizevaluator.metrics.local_metrics.distractor_quality import DistractorQualityMetric
from quizevaluator.metrics.local_metrics.content_dependency import ContentDependencyMetric
from quizevaluator.metrics.local_metrics.relevance import RelevanceMetric

# ---------------------------------------------------------------------------
# Prompt registry
# ---------------------------------------------------------------------------
PROMPT_MAP = {
    "v1": PORTUGUESE_V1,
    "v3": PORTUGUESE_V3,
    "v4": PORTUGUESE_V4,
    "v5": PORTUGUESE_V5,
    "v6": PORTUGUESE_V6,
    "v7": PORTUGUESE_V7,
    "v8": PORTUGUESE_V8,
    "v9": PORTUGUESE_V9,
    "v10": PORTUGUESE_V10,
    "v11": PORTUGUESE_V11,
    "v12": PORTUGUESE_V12,
}

# ---------------------------------------------------------------------------
# Model helpers
# ---------------------------------------------------------------------------
MODEL_PROVIDER = {
    "gpt-5-mini": "openai",
    "gpt-4.1-mini": "openai",
    "qwen3.5-9b": "openrouter",
    "gemma-3-12b-it": "openrouter",
    "kimi-k2.5": "openrouter",
    "gemma-e4b": "llamacpp",
    "gemma-26b": "llamacpp",
    "gemma-31b": "llamacpp",
}

MODEL_IDS = {
    "gpt-5-mini": "gpt-5-mini",
    "gpt-4.1-mini": "gpt-4.1-mini",
    "qwen3.5-9b": "qwen/qwen3.5-9b",
    "gemma-3-12b-it": "google/gemma-3-12b-it:free",
    "kimi-k2.5": "moonshotai/kimi-k2.5",
    "gemma-e4b": os.environ.get("LOCAL_LLAMA_MODEL_E4B", "gemma4-e4b-q4km.gguf"),
    "gemma-26b": os.environ.get("LOCAL_LLAMA_MODEL_26B", "gemma4-26b-a4b"),
    "gemma-31b": os.environ.get("LOCAL_LLAMA_MODEL_31B", "gemma4-31b"),
}

LLAMACPP_BASE_URLS = {
    "gemma-e4b": os.environ.get("LOCAL_LLAMA_SERVER_E4B", "192.168.0.135:8000"),
    "gemma-26b": os.environ.get("LOCAL_LLAMA_SERVER_26B", "192.168.0.171:8081"),
    "gemma-31b": os.environ.get("LOCAL_LLAMA_SERVER_31B", "192.168.0.171:8080"),
}

# ---------------------------------------------------------------------------
# Video metadata
# ---------------------------------------------------------------------------
VIDEOS = {
    "Ueb8SjZYArE": {"discipline": "Fisica", "title": "Mecanica Geral - Rotacoes"},
    "3x0tvb3FNag": {"discipline": "Sociologia", "title": "Funcao Social da Escola"},
    "OLksj8JONiw": {"discipline": "Quimica", "title": "Forcas que mantem atomos"},
    "q0yfJBHbE3E": {"discipline": "Ciencia Politica", "title": "Critica e avaliacao de politicas"},
    "qsc2pCmWvzA": {"discipline": "Engenharia", "title": "Projeto Integrador - A pesquisa"},
}

DATASET_DIR = EXPERIMENTS_DIR / "dataset_selected"


# ---------------------------------------------------------------------------
# Lightweight Dataset wrapper (no MongoDB needed)
# ---------------------------------------------------------------------------
class FileDataset(Dataset):
    """Minimal Dataset that reads a transcript file directly."""

    def __init__(self, video_id: str, file_path: Path, metadata: dict):
        self._video_id = video_id
        self._file_path = file_path
        self._metadata = metadata
        self._content: Optional[str] = None

    def get_content(self) -> str:
        if self._content is None:
            self._content = self._file_path.read_text(encoding="utf-8")
        return self._content

    def get_metadata(self) -> dict:
        return self._metadata

    def get_content_length(self) -> int:
        return len(self.get_content())

    def get_type(self) -> str:
        return "transcript"

    def get_id(self) -> str:
        return self._video_id


# ---------------------------------------------------------------------------
# V5 parser override — extracts questions from {planning: ..., questions: [...]}
# ---------------------------------------------------------------------------
class V5QuestionGenerator(SimplePromptQuestionGenerator):
    """Generator that handles V5's wrapper JSON format."""

    GENERATOR_ID = "experiment_v5"
    GENERATOR_NAME = "Experiment V5"
    GENERATOR_VERSION = "1.0.0"
    PROVIDER = "experiment"
    MODEL_NAME = ""
    MAX_CONTEXT_TOKENS = 128000
    PROMPT_OVERHEAD_TOKENS = 4000

    @classmethod
    def get_required_repository_type(cls):
        return None

    @classmethod
    def create(cls, repository):
        raise NotImplementedError("Use constructor directly")

    def _parse_json_response(self, response_text: str) -> list:
        """Handle V5 wrapper: {planning: {...}, questions: [...]}"""
        import re
        try:
            data = json.loads(response_text)
        except json.JSONDecodeError:
            json_match = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", response_text)
            if json_match:
                json_content = json_match.group(1)
            else:
                json_content = response_text
            json_content = re.sub(r",\s*([}\]])", r"\1", json_content)
            json_content = re.sub(r"//.*", "", json_content)
            data = json.loads(json_content)

        if isinstance(data, dict) and "questions" in data:
            return data["questions"]
        if isinstance(data, list):
            return data
        raise ValueError(f"Unexpected V5 response structure: {type(data)}")


class ExperimentGenerator(SimplePromptQuestionGenerator):
    """Lightweight generator for experiments — no registry needed."""

    GENERATOR_ID = "experiment"
    GENERATOR_NAME = "Experiment"
    GENERATOR_VERSION = "1.0.0"
    PROVIDER = "experiment"
    MODEL_NAME = ""
    MAX_CONTEXT_TOKENS = 128000
    PROMPT_OVERHEAD_TOKENS = 4000

    @classmethod
    def get_required_repository_type(cls):
        return None

    @classmethod
    def create(cls, repository):
        raise NotImplementedError("Use constructor directly")

    async def generate_questionnaire(self, dataset, n_questions, n_alternatives=4, **kwargs):
        """Override to inject extra format variables for V6+ prompts."""
        # Monkey-patch the template to inject min_higher_order before formatting
        import copy
        original_template = self.prompt_template
        min_higher_order = max(1, n_questions // 2)
        try:
            # Try formatting with min_higher_order; if template doesn't use it, it's ignored
            test = original_template.question_template.format(
                content="test", n_questions=1, n_alternatives=4, min_higher_order=1
            )
            # Template uses min_higher_order — create a pre-formatted version
            patched_template = original_template.question_template.replace(
                "{min_higher_order}", str(min_higher_order)
            )
            self.prompt_template = PromptTemplate(
                system_message=original_template.system_message,
                question_template=patched_template,
                version=original_template.version,
                language=original_template.language,
                description=original_template.description,
            )
        except KeyError:
            pass  # Template doesn't use min_higher_order

        try:
            return await super().generate_questionnaire(dataset, n_questions, n_alternatives, **kwargs)
        finally:
            self.prompt_template = original_template


# ---------------------------------------------------------------------------
# Core logic
# ---------------------------------------------------------------------------

def get_repo(provider: str, model_short: Optional[str] = None):
    if provider == "openai":
        api_key = os.environ.get("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY not set")
        return OpenAIModelRepository(api_key=api_key)
    elif provider == "openrouter":
        api_key = os.environ.get("OPENROUTER_API_KEY") or os.environ.get("OPEN_ROUTER_KEY")
        if not api_key:
            raise ValueError("OPENROUTER_API_KEY or OPEN_ROUTER_KEY not set")
        return OpenRouterModelRepository(api_key=api_key)
    elif provider == "llamacpp":
        if model_short is None:
            raise ValueError("model_short is required for llamacpp provider")
        host = LLAMACPP_BASE_URLS[model_short]
        base_url = host if host.startswith("http") else f"http://{host}"
        if not base_url.rstrip("/").endswith("/v1"):
            base_url = f"{base_url.rstrip('/')}/v1"
        return LlamaCppModelRepository(base_url=base_url, model_id=MODEL_IDS[model_short])
    else:
        raise ValueError(f"Unknown provider: {provider}")


def get_agent(model_short: str):
    provider = MODEL_PROVIDER[model_short]
    repo = get_repo(provider, model_short)
    model_id = MODEL_IDS[model_short]
    return repo.get_agent(model_id)


def make_generator(prompt_key: str, model_short: str, agent):
    prompt = PROMPT_MAP[prompt_key]
    if prompt_key == "v5":
        gen = V5QuestionGenerator(agent=agent, prompt_template=prompt)
    else:
        gen = ExperimentGenerator(agent=agent, prompt_template=prompt)
    gen.MODEL_NAME = model_short
    gen.GENERATOR_ID = f"experiment_{prompt_key}_{model_short}"
    gen.GENERATOR_NAME = f"Experiment {prompt_key} {model_short}"
    return gen


async def generate_one(
    prompt_key: str,
    model_short: str,
    video_id: str,
    n_questions: int,
    results_dir: Path,
) -> Optional[Path]:
    """Generate a questionnaire for one (prompt, model, video) triple."""
    out_dir = results_dir / prompt_key / model_short / video_id
    out_dir.mkdir(parents=True, exist_ok=True)
    questionnaire_path = out_dir / "questionnaire.json"
    raw_path = out_dir / "raw_response.txt"

    if questionnaire_path.exists():
        print(f"  [skip] {prompt_key}/{model_short}/{video_id} — already generated")
        return questionnaire_path

    transcript_path = DATASET_DIR / f"{video_id}.processed.txt"
    if not transcript_path.exists():
        print(f"  [error] transcript not found: {transcript_path}")
        return None

    dataset = FileDataset(
        video_id=video_id,
        file_path=transcript_path,
        metadata=VIDEOS[video_id],
    )

    agent = get_agent(model_short)
    generator = make_generator(prompt_key, model_short, agent)

    print(f"  [gen] {prompt_key}/{model_short}/{video_id} ({n_questions}q)...")
    try:
        result: GenerationResult = await generator.generate_questionnaire(
            dataset=dataset,
            n_questions=n_questions,
            n_alternatives=4,
        )
    except Exception as e:
        print(f"  [FAIL] {prompt_key}/{model_short}/{video_id}: {e}")
        (out_dir / "error.txt").write_text(str(e), encoding="utf-8")
        return None

    # Save questionnaire
    q_data = [
        {
            "stem": q.stem,
            "alternatives": q.alternatives,
            "correct_answer_index": q.correct_answer_index,
            **({"bloom_level": getattr(q, "bloom_level", None)} if hasattr(q, "bloom_level") else {}),
        }
        for q in result.questionnaire.questions
    ]
    questionnaire_path.write_text(
        json.dumps(q_data, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    # Save raw response
    if result.raw_response:
        raw_path.write_text(result.raw_response, encoding="utf-8")

    # Save metadata
    meta = {
        "prompt": prompt_key,
        "model": model_short,
        "video_id": video_id,
        "n_questions_requested": n_questions,
        "n_questions_generated": len(result.questionnaire.questions),
        "generation_time_ms": result.generation_time_ms,
        "warnings": result.warnings,
        "token_usage": result.token_usage,
        "timestamp": datetime.now().isoformat(),
    }
    (out_dir / "metadata.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    print(f"  [ok] {prompt_key}/{model_short}/{video_id} — {len(result.questionnaire.questions)} questions")
    return questionnaire_path


async def evaluate_one(
    prompt_key: str,
    model_short: str,
    video_id: str,
    results_dir: Path,
    judge: LLMJudge,
    evaluator: BatchedQuestionEvaluator,
) -> Optional[Dict]:
    """Evaluate a previously generated questionnaire."""
    out_dir = results_dir / prompt_key / model_short / video_id
    questionnaire_path = out_dir / "questionnaire.json"
    eval_path = out_dir / "evaluation.json"

    if eval_path.exists():
        print(f"  [skip] {prompt_key}/{model_short}/{video_id} — already evaluated")
        with open(eval_path) as f:
            return json.load(f)

    if not questionnaire_path.exists():
        print(f"  [skip] {prompt_key}/{model_short}/{video_id} — no questionnaire")
        return None

    # Load questionnaire
    with open(questionnaire_path) as f:
        q_data = json.load(f)

    # Load transcript
    transcript_path = DATASET_DIR / f"{video_id}.processed.txt"
    content = TextContent(transcript_path.read_text(encoding="utf-8"))

    from quizevaluator.models.multiple_choice import MultipleChoiceQuestion

    questions = [
        MultipleChoiceQuestion(
            stem=q["stem"],
            alternatives=q["alternatives"],
            correct_answer_index=q["correct_answer_index"],
        )
        for q in q_data
    ]

    print(f"  [eval] {prompt_key}/{model_short}/{video_id} ({len(questions)} questions)...")
    all_results = []
    for i, question in enumerate(questions):
        try:
            result = await evaluator.evaluate(judge, question, content)
            result["question_index"] = i
            all_results.append(result)
            print(f"    Q{i}: cr={result.get('creativity_level')} "
                  f"df={result.get('difficulty_level')} "
                  f"cg={result.get('cognitive_level')} "
                  f"dq={result.get('distractor_quality_level')} "
                  f"rl={result.get('relevance_level')}")
        except Exception as e:
            print(f"    Q{i}: [FAIL] {e}")
            all_results.append({"question_index": i, "error": str(e)})

    eval_output = {
        "prompt": prompt_key,
        "model": model_short,
        "video_id": video_id,
        "n_questions": len(questions),
        "per_question": all_results,
        "timestamp": datetime.now().isoformat(),
    }

    eval_path.write_text(
        json.dumps(eval_output, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"  [ok] {prompt_key}/{model_short}/{video_id} — evaluated")
    return eval_output


def generate_report(
    prompts: List[str],
    models: List[str],
    results_dir: Path,
):
    """Generate comparison report from evaluation results."""

    METRIC_KEYS = [
        "creativity_level",
        "difficulty_level",
        "cognitive_level",
        "distractor_quality_level",
        "content_dependency_level",
        "relevance_level",
    ]

    # Collect all results
    rows = []
    for prompt_key in prompts:
        for model_short in models:
            metric_sums: Dict[str, float] = {k: 0.0 for k in METRIC_KEYS}
            metric_counts: Dict[str, int] = {k: 0 for k in METRIC_KEYS}
            n_questions_total = 0
            n_errors = 0

            for video_id in VIDEOS:
                eval_path = results_dir / prompt_key / model_short / video_id / "evaluation.json"
                if not eval_path.exists():
                    continue
                with open(eval_path) as f:
                    data = json.load(f)
                for qr in data.get("per_question", []):
                    if "error" in qr:
                        n_errors += 1
                        continue
                    n_questions_total += 1
                    for k in METRIC_KEYS:
                        if k in qr and qr[k] is not None:
                            metric_sums[k] += float(qr[k])
                            metric_counts[k] += 1

            avgs = {}
            for k in METRIC_KEYS:
                avgs[k] = round(metric_sums[k] / metric_counts[k], 2) if metric_counts[k] > 0 else None

            rows.append({
                "prompt": prompt_key,
                "model": model_short,
                "n_questions": n_questions_total,
                "n_errors": n_errors,
                **avgs,
            })

    if not rows:
        print("No evaluation data found for report.")
        return

    # Find V1 baseline averages per model for delta computation
    v1_baselines: Dict[str, Dict[str, Optional[float]]] = {}
    for row in rows:
        if row["prompt"] == "v1":
            v1_baselines[row["model"]] = {k: row[k] for k in METRIC_KEYS}

    # Write markdown report
    report_path = results_dir / "comparison_report.md"
    lines = [
        f"# Experiment Comparison Report",
        f"",
        f"**Generated**: {datetime.now().isoformat()}",
        f"",
        f"## Results Table",
        f"",
        "| Prompt | Model | N | Errors | Creativity | Difficulty | Cognitive | Distractor Q. | Content Dep. | Relevance |",
        "|--------|-------|---|--------|------------|------------|-----------|---------------|--------------|-----------|",
    ]

    for row in rows:
        def fmt(val, key):
            if val is None:
                return "—"
            baseline = v1_baselines.get(row["model"], {}).get(key)
            if baseline is not None and row["prompt"] != "v1":
                delta = val - baseline
                sign = "+" if delta > 0 else ""
                return f"{val} ({sign}{delta:.2f})"
            return f"{val}"

        lines.append(
            f"| {row['prompt']} | {row['model']} | {row['n_questions']} | {row['n_errors']} "
            f"| {fmt(row.get('creativity_level'), 'creativity_level')} "
            f"| {fmt(row.get('difficulty_level'), 'difficulty_level')} "
            f"| {fmt(row.get('cognitive_level'), 'cognitive_level')} "
            f"| {fmt(row.get('distractor_quality_level'), 'distractor_quality_level')} "
            f"| {fmt(row.get('content_dependency_level'), 'content_dependency_level')} "
            f"| {fmt(row.get('relevance_level'), 'relevance_level')} |"
        )

    lines.extend([
        "",
        "## Legend",
        "- **Creativity**: 1=BASICO, 2=PADRAO, 3=CRIATIVO",
        "- **Difficulty**: 1=FACIL, 2=MEDIO, 3=DIFICIL",
        "- **Cognitive**: 1=LEMBRAR, 2=COMPREENDER, 3=APLICAR, 4=ANALISAR, 5=AVALIAR",
        "- **Distractor Q.**: 1=FRACO, 2=ADEQUADO, 3=EXCELENTE",
        "- **Content Dep.**: 1=INDEPENDENTE, 2=PARCIAL, 3=DEPENDENTE",
        "- **Relevance**: 1=IRRELEVANTE, 2=PARCIAL, 3=RELEVANTE",
        "- Deltas shown relative to V1 baseline (same model)",
        "",
    ])

    report_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"\nReport written to: {report_path}")

    # Also write CSV
    csv_path = results_dir / "comparison_report.csv"
    with open(csv_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["prompt", "model", "n_questions", "n_errors"] + METRIC_KEYS)
        writer.writeheader()
        writer.writerows(rows)
    print(f"CSV written to: {csv_path}")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

async def main():
    parser = argparse.ArgumentParser(description="Run question generation experiment")
    parser.add_argument("--iteration", required=True, help="Iteration name (e.g. iteration_01)")
    parser.add_argument("--prompts", required=True, help="Comma-separated prompt versions (e.g. v1,v3,v4,v5)")
    parser.add_argument("--models", required=True, help="Comma-separated model short names (e.g. gpt-5-mini,qwen3.5-9b)")
    parser.add_argument("--n-questions", type=int, default=5, help="Number of questions per generation")
    parser.add_argument("--phase", choices=["generate", "evaluate", "report", "both"], default="both",
                        help="Phase to run: generate, evaluate, report, or both (generate+evaluate+report)")
    parser.add_argument("--judge-model", default="gpt-4.1-mini", help="Model to use as LLM judge for evaluation")
    parser.add_argument("--videos", default=None, help="Comma-separated video IDs (default: all 5)")
    args = parser.parse_args()

    prompts = args.prompts.split(",")
    models = args.models.split(",")
    video_ids = args.videos.split(",") if args.videos else list(VIDEOS.keys())
    results_dir = EXPERIMENTS_DIR / "results" / args.iteration

    # Validate
    for p in prompts:
        if p not in PROMPT_MAP:
            print(f"Error: unknown prompt '{p}'. Available: {list(PROMPT_MAP.keys())}")
            sys.exit(1)
    for m in models:
        if m not in MODEL_PROVIDER:
            print(f"Error: unknown model '{m}'. Available: {list(MODEL_PROVIDER.keys())}")
            sys.exit(1)
    for v in video_ids:
        if v not in VIDEOS:
            print(f"Error: unknown video '{v}'. Available: {list(VIDEOS.keys())}")
            sys.exit(1)

    total_combinations = len(prompts) * len(models) * len(video_ids)
    print(f"Experiment: {args.iteration}")
    print(f"  Prompts: {prompts}")
    print(f"  Models: {models}")
    print(f"  Videos: {len(video_ids)}")
    print(f"  Questions per generation: {args.n_questions}")
    print(f"  Total combinations: {total_combinations}")
    print()

    # Generate phase
    if args.phase in ("generate", "both"):
        print("=" * 60)
        print("PHASE: GENERATE")
        print("=" * 60)
        for prompt_key in prompts:
            for model_short in models:
                for video_id in video_ids:
                    await generate_one(
                        prompt_key=prompt_key,
                        model_short=model_short,
                        video_id=video_id,
                        n_questions=args.n_questions,
                        results_dir=results_dir,
                    )

    # Evaluate phase
    if args.phase in ("evaluate", "both"):
        print()
        print("=" * 60)
        print("PHASE: EVALUATE")
        print("=" * 60)

        # Create judge
        judge_agent = get_agent(args.judge_model)
        judge = LLMJudge(agents=[judge_agent])

        # Create evaluator with all metrics
        metrics: List[Metric] = [
            CreativityMetric(),
            DifficultyMetric(),
            CognitiveLevelMetric(),
            DistractorQualityMetric(),
            ContentDependencyMetric(),
            RelevanceMetric(),
            OneCorrectMetric(),
            ContentConsistentMetric(),
            GuardrailsMetric(),
            CombinedIWFMetric(),
        ]
        evaluator = BatchedQuestionEvaluator(metrics=metrics)

        for prompt_key in prompts:
            for model_short in models:
                for video_id in video_ids:
                    await evaluate_one(
                        prompt_key=prompt_key,
                        model_short=model_short,
                        video_id=video_id,
                        results_dir=results_dir,
                        judge=judge,
                        evaluator=evaluator,
                    )

    # Report phase
    if args.phase in ("report", "both"):
        print()
        print("=" * 60)
        print("PHASE: REPORT")
        print("=" * 60)
        generate_report(prompts, models, results_dir)


if __name__ == "__main__":
    asyncio.run(main())
