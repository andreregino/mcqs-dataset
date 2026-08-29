from pydantic import Field
from typing import Dict, Any, List
from quizevaluator.models.llm_judge import Metric

class ClarityMetric(Metric):
    def __init__(self):
        super().__init__("clarity", "Check the clarity level of the question")
    
    def get_prompt_fragment(self) -> str:
        return """
Clareza: Avalie a clareza da questão numa escala de 1-3:

CONFUSA (1): Ambígua ou mal formulada
- Múltiplas interpretações possíveis
- Erros gramaticais que afetam o sentido
- Informações essenciais em falta

CLARA (2): Bem formulada e compreensível
- Sentido claro, sem ambiguidades que afetem a interpretação
- Gramática correta, sem erros gramaticais que afetam o sentido
- Informações adequadas

MUITO CLARA (3): Exemplar em precisão
- Extremamente precisa
- Linguagem perfeita para o nível
- Gramática perfeita
- Sentido único e claro
- Alternativas claras e sem ambiguidades
- Não há informações em falta
"""
    
    def get_response_schema(self) -> Dict[str, Any]:
        return {
            "clarity_level": (int, Field(ge=1, le=3, description="Nível de clareza de 1 a 3")),
            "clarity_name": (str, Field(description="Nome do nível: CONFUSA, CLARA ou MUITO_CLARA")),
            "clarity_issues_identified": (List[str], Field(description="Lista de problemas identificados")),
            "clarity_explanation": (str, Field(description="Explicação da classificação"))
        }
