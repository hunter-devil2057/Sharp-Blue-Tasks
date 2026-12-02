import threading
from pathlib import Path
from django.conf import settings
from langchain_community.vectorstores import FAISS

from .load_json import load_json_data
from .document_ingestion import (
    json_to_documents, document_chunking, get_embeddings, faiss_vectorstore_creation
)

INDEX_DIR = Path(settings.BASE_DIR) / "faiss_index"
_retriever = None
_lock = threading.Lock()


def get_retriever(k=6, force_rebuild=False):
    global _retriever

    if _retriever is not None and not force_rebuild:
        return _retriever

    with _lock:
        # Check again: another thread may have finished while we waited
        if _retriever is not None and not force_rebuild:
            return _retriever

        embeddings = get_embeddings()

        if INDEX_DIR.exists() and not force_rebuild:
            print("Loading FAISS index from disk...")
            vectorstore = FAISS.load_local(
                str(INDEX_DIR), embeddings, allow_dangerous_deserialization=True
            )
            _retriever = vectorstore.as_retriever(search_kwargs={"k": k})
            return _retriever

        print("Building FAISS index (first run)...")
        documents = json_to_documents(load_json_data())
        chunks = document_chunking(documents)
        vectorstore, _retriever = faiss_vectorstore_creation(chunks, embeddings, k=k)
        vectorstore.save_local(str(INDEX_DIR))
        return _retriever