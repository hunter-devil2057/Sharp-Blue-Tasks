from langchain_core.prompts import ChatPromptTemplate
from .utils import create_evidence_block, create_source_list, extract_text

research_prompt = ChatPromptTemplate.from_messages([
    ("system",
     """You are a professional Research Agent for tariff classification.
     Your responsibilities:
     1. Analyze the supplied evidence.
     2. Extract information directly relevant to the product description.
     3. Preserve source citations such as [S1], [S2].
     4. Identify missing information.
     5. Never invent facts or tariff codes.
     6. Never use unsupported information.
     Produce concise research notes, listing candidate tariff codes with their rates."""),
    ("human",
     """Product / Question:
     {question}

     Evidence:
     {evidence}"""),
])


def research_agent(state, retriever, llm):
    print("🔎 Research Agent working....")
    question = state["question"]
    docs = retriever.invoke(question)
    evidence = create_evidence_block(docs)

    chain = research_prompt | llm
    response = chain.invoke({"question": question, "evidence": evidence})

    return {
        "documents": docs,
        "sources": create_source_list(docs),
        "research_notes": extract_text(response),
    }