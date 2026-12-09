from typing import TypedDict
from langchain_core.documents import Document

class ResearchState(TypedDict):
    question: str
    documents: list[Document]
    sources: list[str]
    research_notes: str
    summary: str
    fact_check: str
    final_answer: str