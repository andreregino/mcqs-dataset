from quizevaluator.models.llm_judge import Metric, LLMJudge
from quizevaluator.models.multiple_choice import MultipleChoiceQuestion, MultipleChoiceMetric
from quizevaluator.models.content import Content
from typing import Dict, Any
from pydantic import Field


# TODO get a judge agent, and use it to evaluate the IFW metrics

# | Criteria         | Description                                                                 |
# |------------------|-----------------------------------------------------------------------------|
# | Plausible        | All distractors are plausible                                               |
# | Vague terms      | All distractors should avoid using vague terms                              |
# | Grammar Clue     | All options should be grammatically consistent with the stem                |
# | Absolute terms   | All distractors must avoid the use of absolute terms                        |
# | Distractor length| All distractors must be similar in size to the correct answer               |
# | K-Type           | All distractors must avoid containing combinations of other response options|

SYSTEM_PROMPT_PLAUSIBLE = """
Você é um avaliador de questões de múltipla escolha. Você recebe uma questão, um conjunto de opções de resposta, e o contexto da questão.

Você deve avaliar se todas as opções de resposta são plausíveis, ou seja, se elas são coerentes com a pergunta. 

Exemplo, considerando a questão: "Qual é a capital do Brasil?", as seguintes opções descrevem alternativas plausíveis:
- São Paulo
- Rio de Janeiro
- Brasília
- Salvador

As seguintes opções não descrevem alternativas plausíveis, por não serem coerentes com a pergunta:
- USA
- 1789
- Pedro Álvares Cabral
- Cachorro-quente
"""

SYSTEM_PROMPT_VAGUE_TERMS = """
Você é um avaliador de questões de múltipla escolha. Você recebe uma questão, um conjunto de opções de resposta, e o contexto da questão.

Você deve avaliar se as opções de resposta evitam o uso de termos vagos.

Exemplo de termos vagos que devem ser evitados:
- Às vezes
- Alguns
- Frequentemente
- Ocasionalmente
- Tipocamente
- Potencialmente
"""

SYSTEM_PROMPT_GRAMMAR_CLUE = """
Você é um avaliador de questões de múltipla escolha. Você recebe uma questão, um conjunto de opções de resposta, e o contexto da questão.

Você deve avaliar se as opções de resposta são gramaticalmente coerentes com a questão.

Exemplo, considerando a questão: "O que Pedro Álvares Cabral fez?", as seguintes opções são gramaticalmente coerentes com a questão:
- Comandou a frota que chegou ao Brasil em 1500
- Foi o primeiro a pisar no Brasil
- Descobriu a América
- Comprou a terra para os portugueses

As seguintes opções são gramaticalmente incoerentes com a questão, por não conter verbos conjugados corretamente:
- Cantaram a canção do Brasil
- Descobrirá o Brasil
- Achei a América
- Compraram a terra para os portugueses
"""

SYSTEM_PROMPT_ABSOLUTE_TERMS = """
Você é um avaliador de questões de múltipla escolha. Você recebe uma questão, um conjunto de opções de resposta, e o contexto da questão.

Você deve avaliar se as opções de resposta evitam o uso de termos absolutos.

Exemplo de termos absolutos que devem ser evitados:
- Sempre
- Nunca
- Todo
- Nenhum
- Qualquer
- Nenhum
"""

SYSTEM_PROMPT_DISTRACTOR_LENGTH = """
Você é um avaliador de questões de múltipla escolha. Você recebe uma questão, um conjunto de opções de resposta, e o contexto da questão.

Você deve avaliar se as opções de resposta (distratores) têm um comprimento similar.

Exemplo, considerando a questão: "O que Pedro Álvares Cabral fez?", as seguintes opções de resposta têm um comprimento similar:
- Comandou a frota que chegou ao Brasil
- Foi o primeiro a pisar no Brasil
- Descobriu a América
- Comprou a terra para os portugueses

A seguinte lista de opções não têm um comprimento similar, dando a entender que a resposta correta é mais longa que as opções de resposta:
- Pedro Álvares Cabral comandou a frota que chegou ao Brasil em 1500, sendo considerado o “descobridor” do país.	
- Foi o primeiro a pisar no Brasil
- Descobriu a América
- Comprou a terra para os portugueses
"""

SYSTEM_PROMPT_K_TYPE = """
Você é um avaliador de questões de múltipla escolha. Você recebe uma questão, um conjunto de opções de resposta, e o contexto da questão.

Você deve avaliar se as opções de resposta evitam o uso de combinações de outras opções de resposta.

Exemplo, considerando a questão: "O que Pedro Álvares Cabral fez?", as seguintes opções de resposta evitam o uso de combinações de outras opções de resposta:
- Comandou a frota que chegou ao Brasil
- Foi o primeiro a pisar no Brasil
- Descobriu a América
- Comprou a terra para os portugueses

As seguintes opções de resposta contêm combinações ou variações de outras opções de resposta, dando a entender que a resposta correta deve ser a que não contém combinações ou variações de outro distrator:

- Pedro Álvares Cabral comandou a frota que chegou ao Brasil
- Foi o primeiro a pisar no Brasil
- Pisou primeiro no Brasil (variação de "Foi o primeiro a pisar no Brasil")
- Comprou o Brasil para os portugueses
- Comprou o Brasil (está contido em "Compraram a terra para os portugueses")
"""

PROMPT_INPUT = """
Considere a questão seguinte:
{question}

As opções de resposta:
{options}
"""

SYSTEM_PROMPT_OUTPUT = """
Descreva a sua avaliação no formato JSON, com os campos `compliant` (Indicando verdadeiro, caso respeite o critério, e falso caso contrário) e `explanation`:

Exemplo:
{
    "compliant": "boolean",
    "explanation": "string"
}
"""

COMBINED_SYSTEM_PROMPT = """
Você é um avaliador de questões de múltipla escolha. Você recebe uma questão, um conjunto de opções de resposta, e o contexto da questão.

Você deve avaliar a questão considerando os seguintes critérios de IWF (Item Writing Flaws):

1. **Plausível**: Todas as opções de resposta são plausíveis e coerentes com a pergunta.
   - Exemplo positivo: Para "Qual é a capital do Brasil?" → São Paulo, Rio de Janeiro, Brasília, Salvador
   - Exemplo negativo: Para "Qual é a capital do Brasil?" → USA, 1789, Pedro Álvares Cabral, Cachorro-quente

2. **Termos Vagos**: As opções de resposta evitam o uso de termos vagos.
   - Termos vagos a evitar: Às vezes, Alguns, Frequentemente, Ocasionalmente, Tipicamente, Potencialmente

3. **Pista Gramatical**: Todas as opções de resposta são gramaticalmente coerentes com a questão.
   - Exemplo: Para "O que Pedro Álvares Cabral fez?" todas as opções devem ter verbos conjugados corretamente

4. **Termos Absolutos**: As opções de resposta evitam o uso de termos absolutos.
   - Termos absolutos a evitar: Sempre, Nunca, Todo, Nenhum, Qualquer

5. **Comprimento dos Distratores**: As opções de resposta têm comprimento similar.
   - Evitar uma opção muito mais longa que as outras, pois isso pode indicar a resposta correta

6. **Tipo K**: As opções de resposta evitam combinações ou variações de outras opções.
   - Evitar opções que sejam subconjuntos ou variações de outras opções

Avalie a questão para cada critério e responda em JSON com o seguinte formato:
{
    "plausible": boolean,
    "plausible_explanation": "string",
    "vague_terms": boolean,
    "vague_terms_explanation": "string", 
    "grammar_clue": boolean,
    "grammar_clue_explanation": "string",
    "absolute_terms": boolean,
    "absolute_terms_explanation": "string",
    "distractor_length": boolean,
    "distractor_length_explanation": "string",
    "k_type": boolean,
    "k_type_explanation": "string"
}
"""

from pydantic import BaseModel
from typing import Dict

class IWFMetric(BaseModel):
    compliant: bool
    explanation: str

class CombinedIWFMetrics(BaseModel):
    plausible: bool
    plausible_explanation: str
    vague_terms: bool
    vague_terms_explanation: str
    grammar_clue: bool
    grammar_clue_explanation: str
    absolute_terms: bool
    absolute_terms_explanation: str
    distractor_length: bool
    distractor_length_explanation: str
    k_type: bool
    k_type_explanation: str
    
    def to_individual_metrics(self) -> Dict[str, IWFMetric]:
        """Convert to individual IWF metrics for backward compatibility."""
        return {
            'plausible': IWFMetric(compliant=self.plausible, explanation=self.plausible_explanation),
            'vague_terms': IWFMetric(compliant=self.vague_terms, explanation=self.vague_terms_explanation),
            'grammar_clue': IWFMetric(compliant=self.grammar_clue, explanation=self.grammar_clue_explanation),
            'absolute_terms': IWFMetric(compliant=self.absolute_terms, explanation=self.absolute_terms_explanation),
            'distractor_length': IWFMetric(compliant=self.distractor_length, explanation=self.distractor_length_explanation),
            'k_type': IWFMetric(compliant=self.k_type, explanation=self.k_type_explanation)
        }


class IWFPlausibleMetric(Metric):
    def __init__(self):
        super().__init__("iwf_plausible", "Check if the question is plausible considering IWF criteria")

    async def judge(self, llm_judge: LLMJudge, question: MultipleChoiceQuestion, content: Content) -> BaseModel:
        results = await llm_judge.judge_all(SYSTEM_PROMPT_PLAUSIBLE+SYSTEM_PROMPT_OUTPUT, PROMPT_INPUT.format(question=question.stem, options=question.alternatives, content=content), IWFMetric)
        consensus_result = MultipleChoiceMetric.consensus(results)
        if consensus_result is None:
            raise ValueError("No consensus could be reached from LLM evaluations")
        return consensus_result
        
class IWFVagueTermsMetric(Metric):
    def __init__(self):
        super().__init__("iwf_vague_terms", "Check if the question avoids vague terms considering IWF criteria")

    async def judge(self, llm_judge: LLMJudge, question: MultipleChoiceQuestion, content: Content) -> BaseModel:
        results = await llm_judge.judge_all(SYSTEM_PROMPT_VAGUE_TERMS+SYSTEM_PROMPT_OUTPUT, PROMPT_INPUT.format(question=question.stem, options=question.alternatives, content=content), IWFMetric)
        consensus_result = MultipleChoiceMetric.consensus(results)
        if consensus_result is None:
            raise ValueError("No consensus could be reached from LLM evaluations")
        return consensus_result

class IWFGrammarClueMetric(Metric):
    def __init__(self):
        super().__init__("iwf_grammar_clue", "Check if the question has a grammar clue considering IWF criteria")

    async def judge(self, llm_judge: LLMJudge, question: MultipleChoiceQuestion, content: Content) -> BaseModel:
        results = await llm_judge.judge_all(SYSTEM_PROMPT_GRAMMAR_CLUE+SYSTEM_PROMPT_OUTPUT, PROMPT_INPUT.format(question=question.stem, options=question.alternatives, content=content), IWFMetric)
        consensus_result = MultipleChoiceMetric.consensus(results)
        if consensus_result is None:
            raise ValueError("No consensus could be reached from LLM evaluations")
        return consensus_result

class IWFAbsoluteTermsMetric(Metric):
    def __init__(self):
        super().__init__("iwf_absolute_terms", "Check if the question avoids absolute terms considering IWF criteria")

    async def judge(self, llm_judge: LLMJudge, question: MultipleChoiceQuestion, content: Content) -> BaseModel:
        results = await llm_judge.judge_all(SYSTEM_PROMPT_ABSOLUTE_TERMS+SYSTEM_PROMPT_OUTPUT, PROMPT_INPUT.format(question=question.stem, options=question.alternatives, content=content), IWFMetric)
        consensus_result = MultipleChoiceMetric.consensus(results)
        if consensus_result is None:
            raise ValueError("No consensus could be reached from LLM evaluations")
        return consensus_result
    
class IWFDistractorLengthMetric(Metric):
    def __init__(self):
        super().__init__("iwf_distractor_length", "Check if the question has a distractor length considering IWF criteria")

    async def judge(self, llm_judge: LLMJudge, question: MultipleChoiceQuestion, content: Content) -> BaseModel:
        results = await llm_judge.judge_all(SYSTEM_PROMPT_DISTRACTOR_LENGTH+SYSTEM_PROMPT_OUTPUT, PROMPT_INPUT.format(question=question.stem, options=question.alternatives, content=content), IWFMetric)
        consensus_result = MultipleChoiceMetric.consensus(results)
        if consensus_result is None:
            raise ValueError("No consensus could be reached from LLM evaluations")
        return consensus_result

class IWFKTypeMetric(Metric):
    def __init__(self):
        super().__init__("iwf_k_type", "Check if the question avoids k-type considering IWF criteria")

    async def judge(self, llm_judge: LLMJudge, question: MultipleChoiceQuestion, content: Content) -> BaseModel:
        results = await llm_judge.judge_all(SYSTEM_PROMPT_K_TYPE+SYSTEM_PROMPT_OUTPUT, PROMPT_INPUT.format(question=question.stem, options=question.alternatives, content=content), IWFMetric)
        consensus_result = MultipleChoiceMetric.consensus(results)
        if consensus_result is None:
            raise ValueError("No consensus could be reached from LLM evaluations")
        return consensus_result


class CombinedIWFMetric(Metric):
    """Combined IWF metric that evaluates all IWF criteria in a single prompt to reduce latency and token usage."""
    
    def __init__(self):
        super().__init__("iwf_combined", "Evaluate all IWF criteria in a single prompt")
    
    def get_prompt_fragment(self) -> str:
        return """
IWF (Item Writing Flaws): Avalie a questão considerando os seguintes critérios:

1. **Plausível**: Todas as opções de resposta são plausíveis e coerentes com a pergunta.
   - Exemplo positivo: Para "Qual é a capital do Brasil?" → São Paulo, Rio de Janeiro, Brasília, Salvador
   - Exemplo negativo: Para "Qual é a capital do Brasil?" → USA, 1789, Pedro Álvares Cabral, Cachorro-quente

2. **Termos Vagos**: As opções de resposta evitam o uso de termos vagos.
   - Termos vagos a evitar: Às vezes, Alguns, Frequentemente, Ocasionalmente, Tipicamente, Potencialmente

3. **Pista Gramatical**: Todas as opções de resposta são gramaticalmente coerentes com a questão.
   - Exemplo: Para "O que Pedro Álvares Cabral fez?" todas as opções devem ter verbos conjugados corretamente

4. **Termos Absolutos**: As opções de resposta evitam o uso de termos absolutos.
   - Termos absolutos a evitar: Sempre, Nunca, Todo, Nenhum, Qualquer

5. **Comprimento dos Distratores**: As opções de resposta têm comprimento similar.
   - Evitar uma opção muito mais longa que as outras, pois isso pode indicar a resposta correta

6. **Tipo K**: As opções de resposta evitam combinações ou variações de outras opções.
   - Evitar opções que sejam subconjuntos ou variações de outras opções
"""
    
    def get_response_schema(self) -> Dict[str, Any]:
        return {
            "iwf_plausible": (bool, Field(description="True se todas as opções são plausíveis")),
            "iwf_plausible_explanation": (str, Field(description="Explicação da avaliação de plausibilidade")),
            "iwf_vague_terms": (bool, Field(description="True se evita termos vagos")),
            "iwf_vague_terms_explanation": (str, Field(description="Explicação da avaliação de termos vagos")),
            "iwf_grammar_clue": (bool, Field(description="True se não há pistas gramaticais")),
            "iwf_grammar_clue_explanation": (str, Field(description="Explicação da avaliação gramatical")),
            "iwf_absolute_terms": (bool, Field(description="True se evita termos absolutos")),
            "iwf_absolute_terms_explanation": (str, Field(description="Explicação da avaliação de termos absolutos")),
            "iwf_distractor_length": (bool, Field(description="True se os distratores têm comprimento similar")),
            "iwf_distractor_length_explanation": (str, Field(description="Explicação da avaliação de comprimento")),
            "iwf_k_type": (bool, Field(description="True se evita combinações tipo K")),
            "iwf_k_type_explanation": (str, Field(description="Explicação da avaliação tipo K"))
        }
    
    def get_individual_metrics(self, combined_result: CombinedIWFMetrics) -> Dict[str, float]:
        """
        Convert combined results to individual metric scores for backward compatibility.
        Returns a dictionary with metric names as keys and boolean compliance as values.
        """
        return {
            'iwf_plausible': float(combined_result.plausible),
            'iwf_vague_terms': float(combined_result.vague_terms),
            'iwf_grammar_clue': float(combined_result.grammar_clue),
            'iwf_absolute_terms': float(combined_result.absolute_terms),
            'iwf_distractor_length': float(combined_result.distractor_length),
            'iwf_k_type': float(combined_result.k_type)
        }
