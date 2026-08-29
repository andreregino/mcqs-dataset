from pydantic import BaseModel, Field
from typing import Dict, Any, Optional
from quizevaluator.models.multiple_choice import MultipleChoiceQuestion
from quizevaluator.metrics.embedding import EmbeddingModel, cosine_distance
from quizevaluator.models.content import Content
from quizevaluator.models.llm_judge import Metric

class CreativityMetric(Metric):
    def __init__(self):
        super().__init__("creativity", "Check if the question is creative")
    
    def get_prompt_fragment(self) -> str:
        return """
Criatividade: Classifique a criatividade da questão numa escala de 1-3:

BÁSICO (1): Memorização direta
- Pergunta fatos explicitamente declarados, sem interpretação ou análise
- Pode ser respondida com uma simples lembrança de um fato, ou com uma frase curta obtida diretamente do conteúdo.
- "Qual é...", "Quando...", "Quem..."
- TESTE: Se você pode responder fazendo Ctrl+F no texto e copiando um trecho, é BÁSICO.

PADRÃO (2): Compreensão e análise
- Requer explicação ou comparação, apenas uma frase curta não é suficiente.
- Requer entendimento de conceitos do conteúdo, não é suficiente apenas listar fatos.
- "Por que...", "Compare...", "Analise..."
- TESTE: A resposta NÃO pode ser uma frase copiada do texto — requer reformulação ou conexão entre ideias.

CRIATIVO (3): Síntese e aplicação criativa
- Relaciona conceitos do conteúdo de forma não trivial, exercita o conteúdo dentro de contextos diferenciados ou inesperados.
- Cenários hipotéticos: "Imagine se..."
- Perspectivas: "Como conselheiro, você..."
- Analogias e aplicações inovadoras
- TESTE: Responder exige USAR o conhecimento em um contexto novo, não apenas SABER o conhecimento.

ATENÇÃO: Seja rigoroso. Se a questão pode ser respondida localizando uma frase no texto, é BÁSICO (1), mesmo que use palavras sofisticadas.
"""
    
    def get_response_schema(self) -> Dict[str, Any]:
        return {
            "creativity_level": (int, Field(ge=1, le=3, description="Nível de criatividade de 1 a 3")),
            "creativity_name": (str, Field(description="Nome do nível: BÁSICO, PADRÃO ou CRIATIVO")),
            "creativity_justification": (str, Field(description="Justificativa da classificação"))
        }

# Placeholder for the prompt to evaluate the creativity of a question
SYSTEM_MESSAGE_QUESTION_CREATIVITY = """
Classifique a criatividade da questão:

BÁSICO (1): Memorização direta
- Pergunta fatos explicitamente declarados, sem interpretação ou análise
- Pode ser respondida com uma simples lembrança de um fato, ou com uma frase curta obtida diretamente do conteúdo.
- "Qual é...", "Quando...", "Quem..."
- TESTE: Se você pode responder fazendo Ctrl+F no texto e copiando um trecho, é BÁSICO.

PADRÃO (2): Compreensão e análise
- Requer explicação ou comparação, apenas uma frase curta não é suficiente.
- Requer entendimento de conceitos do conteúdo, não é suficiente apenas listar fatos.
- "Por que...", "Compare...", "Analise..."
- TESTE: A resposta NÃO pode ser uma frase copiada do texto — requer reformulação ou conexão entre ideias.

CRIATIVO (3): Síntese e aplicação criativa
- Relaciona conceitos do conteúdo de forma não trivial, exercita o conteúdo dentro de contextos diferenciados ou inesperados.
- Cenários hipotéticos: "Imagine se..."
- Perspectivas: "Como conselheiro, você..."
- Analogias e aplicações inovadoras
- TESTE: Responder exige USAR o conhecimento em um contexto novo, não apenas SABER o conhecimento.

ATENÇÃO: Seja rigoroso. Se a questão pode ser respondida localizando uma frase no texto, é BÁSICO (1), mesmo que use palavras sofisticadas.

Responda em JSON:
{
    "creativity_level": 1 | 2 | 3,
    "level_name": "BÁSICO" | "PADRÃO" | "CRIATIVO",
    "justification": "string"
}
"""

PROMPT_QUESTION_CREATIVITY = """
Considere a questão:
{question}

As alternativas:
{alternatives}

O contexto da questão:
{content}
"""

# async def graph_coverage_and_length_creativity(agent: OpenAIChatCompletionClient, KG: KnowledgeGraph, question: MultipleChoiceQuestion):
#     """
#     Calculate the graph coverage and minimum distance between the nodes that represent the question and the answers in the graph
#     """
#     question_query = question.stem + " " + question.alternatives[question.correct_answer_index]
#     print(question_query)
# 
#     question_graph = await build_knowledge_graph(agent, question_query, additional_identifiers=set(KG.graph.nodes), event_nodes_definitions=KG.event_nodes)
#     coverage_nodes = question_coverage(KG, question_graph)
# 
#     return len(coverage_nodes), calculate_minimum_connection_length(KG.graph, coverage_nodes)


async def min_distance_creativity(embedding_model: EmbeddingModel, question: MultipleChoiceQuestion, content: Content):
    """
    Calculate the minimum distance between the question and the content, as boring questions are those that are close to the content.
    Optimized with batch processing instead of line-by-line embedding generation.
    """	
    # Get question embedding
    question_text = question.stem + " " + question.alternatives[question.correct_answer_index]
    question_embedding = embedding_model.get_embedding(question_text)

    # Get all content lines at once
    content_io = content.get_content_io()
    content_lines = [line.strip() for line in content_io.readlines() if line.strip()]
    content_io.close()  # Close the IO to free resources
    
    if not content_lines:
        return 1.0  # Maximum distance if no content
    
    # Batch process all content embeddings at once for much better performance
    if hasattr(embedding_model, 'encode_batch'):
        # Use batch encoding if available (for EmbeddingSentenceTransformers)
        content_embeddings = embedding_model.encode_batch(content_lines)
    else:
        # Fallback to individual embeddings (for other embedding models)
        content_embeddings = [embedding_model.get_embedding(line) for line in content_lines]
    
    # Vectorized distance calculation
    min_distance = float("inf")
    for content_embedding in content_embeddings:
        distance = cosine_distance(question_embedding, content_embedding)
        min_distance = min(min_distance, distance)

    return min_distance
