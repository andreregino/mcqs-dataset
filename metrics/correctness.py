from pydantic import Field
from typing import Dict, Any, List
from quizevaluator.models.llm_judge import Metric

class OneCorrectMetric(Metric):
    def __init__(self):
        super().__init__("one_correct", "Check if the question has exactly one correct answer")
    
    def get_prompt_fragment(self) -> str:
        return """
Correção - Uma Resposta: Avalie se a questão possui exatamente uma resposta correta.

APROVADO: Exatamente uma alternativa está correta
REPROVADO: Zero alternativas corretas OU múltiplas alternativas corretas

Verifique cuidadosamente:
1. Se existe pelo menos uma alternativa correta
2. Se existe mais de uma alternativa correta  
3. Se nenhuma alternativa está correta
"""
    
    def get_response_schema(self) -> Dict[str, Any]:
        return {
            "correctness_one_correct": (bool, Field(description="True se exatamente uma alternativa está correta")),
            "correctness_one_correct_reason": (str, Field(description="NENHUMA_CORRETA, UMA_CORRETA ou MÚLTIPLAS_CORRETAS")),
            "correctness_one_correct_explanation": (str, Field(description="Explicação detalhada"))
        }


class ContentConsistentMetric(Metric):
    def __init__(self):
        super().__init__("content_consistent", "Check if the question can be answered using only the provided content")
    
    def get_prompt_fragment(self) -> str:
        return """
Correção - Consistência com Conteúdo: Verifique se a questão pode ser respondida usando apenas o conteúdo fornecido.

APROVADO: Todas as informações necessárias estão no conteúdo
REPROVADO: Requer conhecimento externo não fornecido

Critérios específicos:
1. A questão se refere apenas a conceitos mencionados no conteúdo
2. As alternativas de resposta são baseadas em informações do conteúdo
3. Não é necessário conhecimento prévio não mencionado no contexto
4. O contexto contém dados suficientes para distinguir a resposta correta
"""
    
    def get_response_schema(self) -> Dict[str, Any]:
        return {
            "correctness_content_consistent": (bool, Field(description="True se a questão é consistente com o conteúdo")),
            "correctness_content_consistent_reason": (str, Field(description="INCONSISTENTE ou CONSISTENTE")),
            "correctness_content_consistent_explanation": (str, Field(description="Explicação detalhada"))
        }
