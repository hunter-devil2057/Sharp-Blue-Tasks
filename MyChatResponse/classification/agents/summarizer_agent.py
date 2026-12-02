from langchain_core.prompts import ChatPromptTemplate
from .utils import extract_text

summary_prompt = ChatPromptTemplate.from_messages([
    ("system",
     """You are the Summarizer Agent.
     Convert research notes into a structured and concise synthesis.
     Rules:
       - Preserve source citations.
       - Do not invent information.
       - Separate confirmed information from uncertainty.
       - Focus specifically on the user's question."""),
    ("human",
     """Question:
     {question}

     Research Notes:
     {research_notes}"""),
])


def summarizer_agent(state, llm):
    print("📄 Summarizer Agent working....")
    chain = summary_prompt | llm
    response = chain.invoke({
        "question": state["question"],
        "research_notes": state["research_notes"],
    })
    return {"summary": extract_text(response)}