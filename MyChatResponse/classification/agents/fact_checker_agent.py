from langchain_core.prompts import ChatPromptTemplate
from .utils import create_evidence_block, extract_text

fact_check_prompt = ChatPromptTemplate.from_messages([
    ("system",
     """You are the Fact-Checker Agent.
     Compare the proposed summary against the supplied evidence.
     Identify:
       1. Supported claims
       2. Unsupported claims
       3. Overstated claims
       4. Contradictions
       5. Missing information
     Never introduce outside information.
     Use citations such as [S1], [S2]."""),
    ("human",
     """Question:
     {question}

     Evidence:
     {evidence}

     Proposed Summary:
     {summary}"""),
])


def fact_checker_agent(state, llm):
    print("🔍 Fact-Checker Agent working....")
    evidence = create_evidence_block(state["documents"])
    chain = fact_check_prompt | llm
    response = chain.invoke({
        "question": state["question"],
        "evidence": evidence,
        "summary": state["summary"],
    })
    return {"fact_check": extract_text(response)}