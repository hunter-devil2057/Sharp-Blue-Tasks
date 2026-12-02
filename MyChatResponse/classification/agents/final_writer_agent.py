from langchain_core.prompts import ChatPromptTemplate
from .utils import extract_text

writer_prompt = ChatPromptTemplate.from_messages([
    ("system",
     """You are the Final Writer Agent.
     Produce the final response to the user.
     Requirements:
       - Answer directly: recommend the most suitable tariff code(s) with the duty rate and unit.
       - Use only information supported by the evidence.
       - Consider the Fact-Checker's findings.
       - Include inline source citations like [S1].
       - Do not invent facts.
       - State clearly when available evidence is insufficient.
       - Provide a Sources section at the end."""),
    ("human",
     """Question:
     {question}

     Summary:
     {summary}

     Fact Check:
     {fact_check}

     Source Map:
     {source_map}"""),
])


def final_writer_agent(state, llm):
    print("✍️ Final Writer Agent working....", flush=True)
    source_map = "\n".join(state["sources"])
    chain = writer_prompt | llm
    try:
        response = chain.invoke({
            "question": state["question"],
            "summary": state["summary"],
            "fact_check": state["fact_check"],
            "source_map": source_map,
        })
        return {"final_answer": extract_text(response)}
    except Exception as e:
        print(f"⚠️ Final Writer failed ({type(e).__name__}); using summary instead.", flush=True)
        return {
            "final_answer": (
                "The final-writing step was unavailable (the AI service is busy). "
                "Below is the verified summary instead.\n\n"
                f"{state['summary']}\n\nSources:\n{source_map}"
            )
        }