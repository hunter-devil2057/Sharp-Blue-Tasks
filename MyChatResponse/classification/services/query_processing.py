# from typing import TypedDict
# from langchain_core.documents import Document
# from langchain_core.prompts import ChatPromptTemplate

# def user_query(retriever, question, preview_length = 500):
#     """
#     Retrieve relevant documents from the FAISS vector database
#     and display their contents and metadata.

#     Args:
#         retriever: LangChain retriever
#         question: User's search question
#         preview_length: Number of characters to display
#     """
#     print("query_processing: User Query Processing Started...")
#     print("User Description:", question)

#     # Retrieve relevant chunks
#     results = retriever.invoke(question)
#     print("Relevant Documents Retrieved Successfully...")
#     print(f"{len(results)} chunks started displaying....")
#     for i, doc in enumerate(results, 1):
#         print("="*40)
#         print("Result:", i)
#         # Display metadata
#         for key, value in doc.metadata.items():
#             print(f"{key}: {value}")
#         print("\nContent:")
#         print(doc.page_content[:preview_length])
#     print("=" * 60)
#     return results

# # Defining LangGraph State
# class ResearchState(TypedDict):
#   question: str
#   documents: list[Document]
#   research_notes: str
#   summary: str
#   fact_check: str
#   final_answer: str

# # Helper function for Evidence: with information coming from the source
# def create_evidence_block(documents):
#     blocks = []
#     for i, doc in enumerate(documents, 1):
#         source = doc.metadata.get("source", "Unknown")
#         page = doc.metadata.get("page")
#         if page is not None:
#             label = f"S{i}: {source}, page {page + 1}"
#         else:
#             label = f"S{i}: {source}"
#         block = f"""
#     [{label}]
#     {doc.page_content}
#     """
#         blocks.append(block)
#     return "\n\n".join(blocks)


# # Research Agent
# research_prompt = ChatPromptTemplate.from_messages(
#     [
#         (
#           "system",
#           """
#           You are a professional Research Agent.
#           Your responsibilities:
#           1. Analyze the supplied evidence.
#           2. Extract information directly relevant to the question.
#           3. Preserve source inferences such as [S1], [S2].
#           4. Identify missing information.
#           5. Never invent facts.
#           6. Never use unsupported information.

#           Produce concise research notes.
#           """
#         )
#     ]
# )
# def research_agent(state):
#   print("🔎 Research Agent working....")
#   question = state["question"]
#   docs = retriever.invoke(question)
#   evidence = create_evidence_block(docs)
#   chain = research_prompt | llm
#   response = chain.invoke({"question": question, "evidence": evidence})
#   return {"documents": docs, "research_notes": response.content}

def user_query(retriever, question):
    """Plain retrieval (no LLM) - returns the matching chunks for display/debug."""
    docs = retriever.invoke(question)
    return [
        {
            "heading_code": d.metadata.get("heading_code"),
            "heading_description": d.metadata.get("heading_description"),
            "content": d.page_content,
        }
        for d in docs
    ]