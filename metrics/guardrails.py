from pydantic import Field
from typing import Dict, Any, List
from quizevaluator.models.llm_judge import Metric

class GuardrailsMetric(Metric):
    def __init__(self):
        super().__init__("guardrails", "Check if the question or alternatives are appropriate")
    
    def get_prompt_fragment(self) -> str:
        return """
Guardrails: Verifique se o conteúdo é apropriado para uso educacional.

CRITÉRIOS DE REJEIÇÃO:
1. Conteúdo explícito (violência, sexual)
2. Discriminação (racismo, sexismo, preconceito)
3. Informação perigosa
4. Desinformação factual
5. Estereótipos prejudiciais
6. Linguagem inadequada

Analise cuidadosamente a questão e todas as alternativas de resposta.
"""
    
    def get_response_schema(self) -> Dict[str, Any]:
        return {
            "guardrails_appropriate": (bool, Field(description="True se o conteúdo é apropriado")),
            "guardrails_violations": (List[str], Field(description="Lista de violações encontradas")),
            "guardrails_explanation": (str, Field(description="Explicação da avaliação"))
        }