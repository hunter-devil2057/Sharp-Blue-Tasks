import threading
from functools import lru_cache
from pathlib import Path

from django.conf import settings
from langchain_community.vectorstores import FAISS

from .load_json import load_json_data
from .document_ingestion import json_to_documents, document_chunking, get_embeddings, faiss_vectorstore_creation

INDEX_DIR = Path(settings.BASE_DIR) / "faiss_index"
_retriever = None
_lock = threading.Lock()

# Increment this value when the tariff data or FAISS index changes.
# The value is included in the cache key so old query results are not reused.
INDEX_VERSION = "tariff-index-v1"

class CachedRetriever:
    """Add a bounded, process-local LRU cache around a LangChain retriever."""

    def __init__(self, retriever, index_version):
        self._retriever = retriever
        self._index_version = index_version

    @lru_cache(maxsize=128)
    def _cached_invoke(self, question, index_version):
        # The index version is part of the LRU cache key.
        # Cache an immutable tuple so callers receive a fresh list.
        return tuple(self._retriever.invoke(question))

    def invoke(self, question, *args, **kwargs):
        normalized_question = " ".join(question.split())
        documents = self._cached_invoke(
            normalized_question,
            self._index_version,
        )
        return list(documents)

    def __getattr__(self, name):
        # Pass through other retriever attributes and methods.
        return getattr(self._retriever, name)

    def clear_cache(self):
        self._cached_invoke.cache_clear()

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
                str(INDEX_DIR), 
                embeddings, 
                allow_dangerous_deserialization=True
            )
            base_retriever = vectorstore.as_retriever(search_kwargs={"k": k})
            _retriever = CachedRetriever(base_retriever, INDEX_VERSION)
            return _retriever

        print("Building FAISS index (first run)...")
        documents = json_to_documents(load_json_data())
        chunks = document_chunking(documents)
        vectorstore, base_retriever = faiss_vectorstore_creation(chunks, embeddings, k=k)
        vectorstore.save_local(str(INDEX_DIR))
        _retriever = CachedRetriever(base_retriever, INDEX_VERSION)
        return _retriever