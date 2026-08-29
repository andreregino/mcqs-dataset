from pydantic import Field
from typing import Dict, Any
from quizevaluator.models.llm_judge import Metric
from quizevaluator.models.multiple_choice import MultipleChoiceQuestion
from quizevaluator.models.content import Content

class DifficultyMetric(Metric):
    def __init__(self):
        super().__init__("difficulty", "Check if the question is difficult")
    
    def get_prompt_fragment(self) -> str:
        return """
Dificuldade: Classifique a dificuldade considerando o nível educacional numa escala de 1-3:

NOTA IMPORTANTE: Dificuldade NÃO é o mesmo que criatividade. Uma questão pode ser criativa mas fácil, ou pouco criativa mas difícil. Avalie APENAS a dificuldade aqui.

Dificuldade depende de:
- Plausibilidade dos distratores (quão fácil é eliminar alternativas erradas)
- Conhecimento prévio necessário (além do texto fornecido)
- Sutileza dos detalhes do conteúdo exigidos

FÁCIL (1): Informação explícita e central
- Conceitos centrais e bem enfatizados no conteúdo
- Distratores facilmente elimináveis (obviamente errados ou fora do contexto)
- Não requer conhecimento prévio além do texto
- TESTE: Um estudante que leu o texto uma vez com atenção moderada acerta.

MÉDIO (2): Detalhes específicos ou inferência simples
- Informação presente mas não central — requer atenção a detalhes
- Distratores plausíveis que exigem releitura cuidadosa para eliminar
- Pode requerer conexão entre duas partes do texto
- TESTE: Um estudante precisa reler ou pensar por alguns segundos antes de responder.

DIFÍCIL (3): Síntese complexa ou detalhes sutis
- Requer integração de múltiplos conceitos de diferentes partes do conteúdo
- Distratores altamente plausíveis — representam interpretações parcialmente corretas
- Pode requerer conhecimento prévio ou inferência não trivial
- TESTE: Mesmo um estudante atento pode hesitar entre 2-3 alternativas.
"""
    
    def get_response_schema(self) -> Dict[str, Any]:
        return {
            "difficulty_level": (int, Field(ge=1, le=3, description="Nível de dificuldade de 1 a 3")),
            "difficulty_name": (str, Field(description="Nome do nível: FÁCIL, MÉDIO ou DIFÍCIL")),
            "difficulty_reasoning": (str, Field(description="Justificativa da classificação"))
        }
