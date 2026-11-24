import io

from django.conf import settings
import os

import numpy as np
import base64
import json
from PIL import Image
import torch

from transformers import CLIPProcessor, CLIPModel

import pymupdf as fitz

from sqlalchemy import create_engine, text

from langchain_core.documents import Document
from langchain_core.messages import HumanMessage
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain.chat_models import init_chat_model

# Database Configuration
DB_USER = os.environ.get("DB_USER")
DB_PASSWORD = os.environ.get("DB_PASSWORD")
DB_HOST = os.environ.get("DB_HOST")
DB_PORT = os.environ.get("DB_PORT")
DB_NAME = os.environ.get("DB_NAME")

# Creating a Connetion String
CONNECTION_STRING = f"postgresql+psycopg://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
EMBEDDING_DIM = 512

engine = create_engine(CONNECTION_STRING)

# Loading CLIP only once
_clip_model = None
_clip_processor = None

# Initializing the CLIP Model for Unified Embeddings: Hypertuning CLIP Model
def get_clip():
    global _clip_model, _clip_processor
    if _clip_model is None:
        print("Loading CLIP model (first time only)...")
        # clip model: for extracting images from Text and Images
        _clip_model = CLIPModel.from_pretrained("openai/clip-vit-base-patch32")
        # clip processor: to convert it in format, that model understands
        _clip_processor = CLIPProcessor.from_pretrained("openai/clip-vit-base-patch32")
        # Keeping the Model in Evaluation Mode
        _clip_model.eval()
        print("CLIP loaded.")
    return _clip_model, _clip_processor

def embed_text(text: str):
    model, processor = get_clip()
    inputs = processor(
        text=text,
        return_tensors="pt",
        padding=True,
        truncation=True,
        max_length=77
    )
    with torch.no_grad():
        outputs = model.get_text_features(**inputs)
        # Handle both tensor and BaseModelOutputWithPooling
        if hasattr(outputs, "pooler_output"):
            features = outputs.pooler_output
        else:
            features = outputs
        features = features / features.norm(dim=-1, keepdim=True)
        return features.squeeze().cpu().numpy()


def embed_image(image_data):
    model, processor = get_clip()
    if isinstance(image_data, str):
        image = Image.open(image_data).convert("RGB")
    else:
        image = image_data
    inputs = processor(images=image, return_tensors="pt")
    with torch.no_grad():
        outputs = model.get_image_features(**inputs)
        # Handle both tensor and BaseModelOutputWithPooling
        if hasattr(outputs, "pooler_output"):
            features = outputs.pooler_output
        else:
            features = outputs
        features = features / features.norm(dim=-1, keepdim=True)
        return features.squeeze().cpu().numpy()


# Defining Database Helpers
def setup_database():
    with engine.begin() as conn:
        conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector;"))
        conn.execute(text(f"""
            CREATE TABLE IF NOT EXISTS documents (
                id SERIAL PRIMARY KEY,
                content TEXT,
                metadata JSONB,
                embedding vector({EMBEDDING_DIM}),
                image_base64 TEXT
            );
        """))
        conn.execute(text("""
            CREATE INDEX IF NOT EXISTS documents_embedding_hnsw_idx
            ON documents USING hnsw (embedding vector_cosine_ops);
        """))

# Processing One PDF and Storing Embeddings into PostgreSQL.
def process_and_store_pdf(file_path: str, file_id: int = None):
    # Accesing the uploaded file
    doc = fitz.open(file_path)
    # Process one PDF and store embeddings into PostgreSQL.
    setup_database()

    all_docs = []
    all_embeddings = []
    all_image_base64 = []

    # Text Splitter: for creating text chunks of the documents
    splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=100)

    for page_num, page in enumerate(doc):
        # ---------- Text ----------
        text = page.get_text()
        if text.strip():
            temp_doc = Document(page_content=text, metadata={"page": page_num, "type": "text"})
            chunks = splitter.split_documents([temp_doc])
            for chunk in chunks:
                emb = embed_text(chunk.page_content)
                all_docs.append(chunk)
                all_embeddings.append(emb)
                all_image_base64.append(None)

        # ---------- Images Processing ----------
        # Then, processing Image
            # Should take three important action: 
                # - Convert Image into a PIL Format
                # - Creating Unique Identifier
                # - Store as base64 for GPT-4V (which needs base64 images)
                # - Create CLIP Embeddings for Retrieval
        for img_index, img in enumerate(page.get_images(full=True)):
            try:
                xref = img[0]
                base_image = doc.extract_image(xref)
                image_bytes = base_image["image"]
                
                # Converting to PIL Images
                pil_image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
                
                # Creating Unique Identifier
                image_id = f"page_{page_num}_img_{img_index}"
                buffered = io.BytesIO()
                pil_image.save(buffered, format="PNG")

                # Storing the Image as base64 format for later use with GPT-4V
                b64 = base64.b64encode(buffered.getvalue()).decode()
                emb = embed_image(pil_image)
                image_doc = Document(
                    page_content=f"[Image: {image_id}]",
                    metadata={
                        "page": page_num,
                        "type": "image",
                        "image_id": image_id
                    }
                )

                all_docs.append(image_doc)
                all_embeddings.append(emb)
                all_image_base64.append(b64)

            except Exception as e:
                print(f"Error processing image {img_index} on page {page_num}: {e}")

    doc.close()
    print(f"Processed {len(all_docs)} items from {file_path}")

    # ---------- Store in PostgreSQL ----------
    with engine.begin() as conn:
        for doc_obj, emb, b64 in zip(all_docs, all_embeddings, all_image_base64):
            emb_list = emb.tolist() if isinstance(emb, np.ndarray) else emb

            conn.execute(
                text("""
                    INSERT INTO documents (content, metadata, embedding, image_base64, file_id)
                    VALUES (:content, :metadata, :embedding, :image_base64, :file_id)
                """),
                {
                    "content": doc_obj.page_content,
                    "metadata": json.dumps(doc_obj.metadata),
                    "embedding": emb_list,
                    "image_base64": b64,
                    "file_id": file_id
                }
            )

    print(f"Successfully stored {len(all_docs)} items in PostgreSQL")
    return len(all_docs)

def search_similar(query_embedding, k: int = 5):
    query_list = query_embedding.tolist()
    with engine.connect() as conn:
        result = conn.execute(
            text("""
                SELECT id, content, metadata, image_base64,
                       1 - (embedding <=> :query_embedding) AS similarity
                FROM documents
                ORDER BY embedding <=> :query_embedding
                LIMIT :k
            """),
            {"query_embedding": query_list, "k": k}
        )
        rows = result.fetchall()
        return [
            {
                "id": row.id,
                "content": row.content,
                "metadata": json.loads(row.metadata) if row.metadata else {},
                "image_base64": row.image_base64,
                "similarity": float(row.similarity)
            }
            for row in rows
        ]


# Multimodal Message + Pipeline
def create_multimodal_message(query: str, retrieved):
    content = [{"type": "text", "text": f"Question: {query}\n\nContext:\n"}]
    text_items = [r for r in retrieved if r["metadata"].get("type") == "text"]
    image_items = [r for r in retrieved if r["metadata"].get("type") == "image"]

    if text_items:
        text_context = "\n\n".join(f"[Page {r['metadata']['page']}]: {r['content']}" for r in text_items)
        content.append({"type": "text", "text": f"Text excerpts:\n{text_context}\n"})

    for r in image_items:
        page = r["metadata"].get("page", "?")
        content.append({"type": "text", "text": f"\n[Image from page {page}]:\n"})
        if r["image_base64"]:
            content.append({
                "type": "image_url",
                "image_url": {"url": f"data:image/png;base64,{r['image_base64']}"}
            })

    content.append({
        "type": "text",
        "text": "\n\nPlease answer the question based on the provided text and images."
    })
    return HumanMessage(content=content)

def get_llm():
    # Loading the API Key 
    api_key = settings.GEMINI_API_KEY
    if not api_key:
        print(api_key)
        raise ValueError("Google Gemini API Key is missing.\nPlease configure GEMINI_API_KEY in your environment.")
    else:
        print("Google Gemini's API Key found successfully")
    return init_chat_model("google_genai:gemini-2.5-flash", temperature=0)

def run_rag(query: str, k: int = 5):
    """Main function called from the view."""
    query_emb = embed_text(query)
    retrieved = search_similar(query_emb, k=k)

    # Initializing LLM (you can also cache this)
    llm = init_chat_model("openai:gpt-4o", temperature=0)
    # llm = init_chat_model("google_genai:gemini-2.5-flash", temperature=0)

    message = create_multimodal_message(query, retrieved)
    response = llm.invoke([message])

    return {
        "answer": response.content,
        "retrieved_count": len(retrieved),
        "retrieved": [
            {
                "type": r["metadata"].get("type"),
                "page": r["metadata"].get("page"),
                "similarity": round(r["similarity"], 4),
                "preview": r["content"][:120] + "..." if len(r["content"]) > 120 else r["content"]
            }
            for r in retrieved
        ]
    }

