import os
from functools import lru_cache

from langchain_community.vectorstores import FAISS

from services.llm_config import get_embeddings
# from services.document_loader import load_your_documents

FAISS_INDEX_PATH = "faiss_index"

@lru_cache(maxsize=1)
def get_faiss_retriever():
    embeddings = get_embeddings()
    index_file = os.path.join(FAISS_INDEX_PATH, "index.faiss")
    metadata_file = os.path.join(FAISS_INDEX_PATH, "index.pkl")
    if os.path.exists(index_file) and os.path.exists(metadata_file):
        vectorstore = FAISS.load_local(FAISS_INDEX_PATH, embeddings, allow_dangerous_deserialization=True)
        print("FAISS database loaded successfully.")
    else:
        documents = load_your_documents()
        vectorstore = FAISS.from_documents(documents, embeddings)
        vectorstore.save_local(FAISS_INDEX_PATH)
        print("FAISS database created successfully.")
    retriever = vectorstore.as_retriever(search_kwargs={"k": 6})
    return vectorstore, retriever