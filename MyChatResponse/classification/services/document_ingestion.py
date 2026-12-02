from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS


# ---------------------------------------------------------------- JSON -> Documents
def json_to_documents(json_data):
    """Convert the nested tariff JSON into one Document per heading."""
    documents = []

    for section in json_data:
        section_label = f"Section {section.get('section_number')}: {section.get('section_name')}"

        for chapter in section.get("chapters", []):
            chapter_label = f"Chapter {chapter.get('chapter_number')}: {chapter.get('chapter_name')}"

            for heading in chapter.get("headings", []):
                heading_code = heading.get("reference_number")
                heading_desc = heading.get("description")

                header = (
                    f"{section_label}\n{chapter_label}\n"
                    f"Heading {heading_code}: {heading_desc}\n"
                )

                lines = []
                for row in heading.get("data", []):
                    code = row.get("reference_number") or "-"
                    goods = row.get("goods") or ""
                    unit = row.get("unit")
                    rate = row.get("rate")
                    stat = row.get("statistical_code")

                    line = f"{code} | {goods}"
                    if stat:
                        line += f" | Stat code: {stat}"
                    if unit:
                        line += f" | Unit: {unit}"
                    if rate:
                        line += f" | Duty rate: {rate}"
                    lines.append(line)

                documents.append(
                    Document(
                        page_content=header + "\n".join(lines),
                        metadata={
                            "source": "Tariff JSON",
                            "section": section_label,
                            "chapter": chapter_label,
                            "heading_code": heading_code,
                            "heading_description": heading_desc,
                            "header": header,
                        },
                    )
                )

    print(f"Documents created: {len(documents)}")
    return documents


# ---------------------------------------------------------------- Chunking
def document_chunking(documents, chunk_size=1500, chunk_overlap=200):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size, chunk_overlap=chunk_overlap
    )
    chunks = splitter.split_documents(documents)

    # Re-attach the hierarchy header to chunks that lost it after splitting
    for chunk in chunks:
        header = chunk.metadata.get("header", "")
        if header and not chunk.page_content.startswith(header):
            chunk.page_content = header + chunk.page_content

    print(f"Total chunks: {len(chunks)}")
    return chunks


# ---------------------------------------------------------------- Embeddings
def get_embeddings():
    return HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )


def chunk_embeddings_creation(chunks):
    """Returns (embeddings_model, vectors). FAISS needs only the model."""
    embeddings = get_embeddings()
    vectors = embeddings.embed_documents([c.page_content for c in chunks])
    return embeddings, vectors


# ---------------------------------------------------------------- FAISS
def faiss_vectorstore_creation(chunks, embeddings, k=6):
    vectorstore = FAISS.from_documents(chunks, embeddings)
    retriever = vectorstore.as_retriever(search_kwargs={"k": k})
    return vectorstore, retriever