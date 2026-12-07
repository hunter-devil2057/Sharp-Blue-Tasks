from functools import lru_cache

from classification.services.rag_pipeline import get_retriever

# Change this when you rebuild the tariff index.
# This makes old query results use a different cache key.
INDEX_VERSION = "tariff-index-v1"

@lru_cache(maxsize=128)
def _cached_query(question, index_version):
    # index_version is intentionally part of the cache key.
    # It changes when the underlying tariff index changes.
    retriever = get_retriever()
    docs = retriever.invoke(question)

    # Store immutable tuples in the cache. Return fresh dictionaries to callers.
    return tuple(
        (
            doc.metadata.get("heading_code"),
            doc.metadata.get("heading_description"),
            doc.page_content,
        )
        for doc in docs
    )

def user_query(retriever, question):
    """Retrieve matching chunks, reusing recent results for identical queries."""
    normalized_question = " ".join(question.split())

    rows = _cached_query(normalized_question, INDEX_VERSION)

    return [
        {
            "heading_code": heading_code,
            "heading_description": heading_description,
            "content": content,
        }
        for heading_code, heading_description, content in rows
    ]