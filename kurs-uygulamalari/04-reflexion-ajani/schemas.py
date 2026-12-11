"""LLM'den almak istediğimiz yapılandırılmış çıktının şemaları.

Bu sınıflar modele "araç" olarak sunulur; model cevabını bu şemaya uydurmak
zorunda kalır. Alan açıklamaları (description) modele giden komutun parçasıdır.
"""

from typing import List

from pydantic import BaseModel, Field


class Reflection(BaseModel):
    """Cevabın öz eleştirisi."""

    missing: str = Field(description="Critique of what is missing.")
    superfluous: str = Field(description="Critique of what is superfluous")


class AnswerQuestion(BaseModel):
    """Answer the question."""

    answer: str = Field(description="~250 word detailed answer to the question.")
    reflection: Reflection = Field(description="Your reflection on the initial answer.")
    search_queries: List[str] = Field(
        description="1-3 search queries for researching improvements to address the critique of your current answer."
    )


class ReviseAnswer(AnswerQuestion):
    """Revise your original answer to your question."""

    references: List[str] = Field(
        description="Citations motivating your updated answer."
    )
