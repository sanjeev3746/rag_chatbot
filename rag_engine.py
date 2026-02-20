"""
RAG Engine - Core document processing and retrieval logic
Uses FAISS vector database + Groq API (Llama 3.1 8B)
"""

# ── Suppress noisy-but-harmless warnings BEFORE any library imports ──────────
import warnings
import logging
import os

# Silence pdfplumber / pdfminer "Could not get FontBBox" messages
logging.getLogger("pdfminer").setLevel(logging.ERROR)
logging.getLogger("pdfminer.pdfpage").setLevel(logging.ERROR)
logging.getLogger("pdfminer.pdfinterp").setLevel(logging.ERROR)
logging.getLogger("pdfminer.pdfdocument").setLevel(logging.ERROR)
logging.getLogger("pdfminer.pdfparser").setLevel(logging.ERROR)
logging.getLogger("pdfplumber").setLevel(logging.ERROR)

# Silence SentenceTransformers "UNEXPECTED key" and HF Hub notices
logging.getLogger("sentence_transformers").setLevel(logging.ERROR)
logging.getLogger("huggingface_hub").setLevel(logging.ERROR)
logging.getLogger("transformers").setLevel(logging.ERROR)

# Prevent tokenizer parallelism warnings
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")

# Broad Python warning filters
warnings.filterwarnings("ignore", message=".*FontBBox.*")
warnings.filterwarnings("ignore", message=".*UNEXPECTED.*")
warnings.filterwarnings("ignore", message=".*unauthenticated.*")
warnings.filterwarnings("ignore", category=UserWarning)
warnings.filterwarnings("ignore", category=FutureWarning)
warnings.filterwarnings("ignore", category=DeprecationWarning)
# ─────────────────────────────────────────────────────────────────────────────

import pickle
from pathlib import Path
from typing import List, Tuple, Optional

import numpy as np
import faiss
from sentence_transformers import SentenceTransformer
from groq import Groq
import pdfplumber
import docx


# ─── Configuration ───────────────────────────────────────────────────────────

EMBEDDING_MODEL = "all-MiniLM-L6-v2"
CHUNK_SIZE      = 800
CHUNK_OVERLAP   = 150
TOP_K           = 5
GROQ_MODEL      = "llama-3.1-8b-instant"


# ─── Text Extraction ─────────────────────────────────────────────────────────

def extract_text_from_pdf(path: str) -> str:
    text_parts = []
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            t = page.extract_text()
            if t:
                text_parts.append(t)
    return "\n\n".join(text_parts)


def extract_text_from_docx(path: str) -> str:
    doc = docx.Document(path)
    return "\n\n".join(p.text for p in doc.paragraphs if p.text.strip())


def extract_text_from_txt(path: str) -> str:
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        return f.read()


def extract_text(path: str) -> str:
    ext = Path(path).suffix.lower()
    if ext == ".pdf":
        return extract_text_from_pdf(path)
    elif ext in (".docx", ".doc"):
        return extract_text_from_docx(path)
    elif ext in (".txt", ".md"):
        return extract_text_from_txt(path)
    else:
        raise ValueError(f"Unsupported file type: {ext}")


# ─── Chunking ─────────────────────────────────────────────────────────────────

def chunk_text(text: str, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> List[str]:
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end]
        if end < len(text):
            last_period = max(chunk.rfind(". "), chunk.rfind("\n"))
            if last_period > chunk_size // 2:
                end = start + last_period + 1
                chunk = text[start:end]
        chunks.append(chunk.strip())
        start = end - overlap
    return [c for c in chunks if len(c) > 50]


# ─── FAISS Index ──────────────────────────────────────────────────────────────

class FAISSIndex:
    def __init__(self):
        self.encoder = SentenceTransformer(EMBEDDING_MODEL)
        self.index: faiss.Index = None
        self.chunks: List[str] = []
        self.metadata: List[dict] = []

    def _embed(self, texts: List[str]) -> np.ndarray:
        embeddings = self.encoder.encode(texts, show_progress_bar=False, normalize_embeddings=True)
        return embeddings.astype(np.float32)

    def build(self, chunks: List[str], source_name: str = "document"):
        self.chunks = chunks
        self.metadata = [{"source": source_name, "chunk_id": i} for i in range(len(chunks))]
        embeddings = self._embed(chunks)
        dim = embeddings.shape[1]
        self.index = faiss.IndexFlatIP(dim)
        self.index.add(embeddings)

    def add(self, chunks: List[str], source_name: str):
        if not chunks:
            return
        new_embeddings = self._embed(chunks)
        if self.index is None:
            dim = new_embeddings.shape[1]
            self.index = faiss.IndexFlatIP(dim)
        start_id = len(self.chunks)
        self.chunks.extend(chunks)
        self.metadata.extend([{"source": source_name, "chunk_id": i + start_id} for i in range(len(chunks))])
        self.index.add(new_embeddings)

    def search(self, query: str, top_k: int = TOP_K) -> List[Tuple[str, float, dict]]:
        if self.index is None or len(self.chunks) == 0:
            return []
        q_embed = self._embed([query])
        scores, indices = self.index.search(q_embed, min(top_k, len(self.chunks)))
        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx >= 0:
                results.append((self.chunks[idx], float(score), self.metadata[idx]))
        return results

    def save(self, path: str):
        faiss.write_index(self.index, path + ".faiss")
        with open(path + ".meta", "wb") as f:
            pickle.dump({"chunks": self.chunks, "metadata": self.metadata}, f)

    def load(self, path: str):
        self.index = faiss.read_index(path + ".faiss")
        with open(path + ".meta", "rb") as f:
            data = pickle.load(f)
        self.chunks = data["chunks"]
        self.metadata = data["metadata"]

    def clear(self):
        self.index = None
        self.chunks = []
        self.metadata = []

    @property
    def num_chunks(self):
        return len(self.chunks)


# ─── RAG Chatbot ──────────────────────────────────────────────────────────────

class RAGChatbot:
    def __init__(self, api_key: str):
        self.groq_client = Groq(api_key=api_key)
        self.faiss_index = FAISSIndex()
        self.conversation_history: List[dict] = []
        self.loaded_docs: List[str] = []
        self.system_prompt = """You are a precise and helpful document assistant.
Answer questions strictly based on the provided context from the uploaded documents.
If the answer is not in the context, say so clearly.
Be concise, accurate, and cite relevant information from the context.
Format your answers clearly using markdown when appropriate."""

    def load_document(self, file_path: str) -> Tuple[bool, str]:
        try:
            source_name = Path(file_path).name
            text = extract_text(file_path)
            if not text.strip():
                return False, "Document appears to be empty or unreadable."
            chunks = chunk_text(text)
            self.faiss_index.add(chunks, source_name=source_name)
            self.loaded_docs.append(source_name)
            return True, f"✓ Loaded '{source_name}' — {len(chunks)} chunks indexed."
        except Exception as e:
            return False, f"Error loading document: {str(e)}"

    def chat(self, user_query: str) -> Tuple[str, List[dict]]:
        results = self.faiss_index.search(user_query, top_k=TOP_K)

        if not results:
            context = "No documents have been loaded yet."
            retrieved_chunks = []
        else:
            context_parts = []
            retrieved_chunks = []
            for chunk, score, meta in results:
                context_parts.append(f"[Source: {meta['source']} | Relevance: {score:.2f}]\n{chunk}")
                retrieved_chunks.append({"chunk": chunk, "score": score, "source": meta["source"]})
            context = "\n\n---\n\n".join(context_parts)

        messages = [
            {"role": "system", "content": self.system_prompt},
            {"role": "system", "content": f"CONTEXT FROM DOCUMENTS:\n\n{context}"},
        ]
        messages.extend(self.conversation_history[-6:])
        messages.append({"role": "user", "content": user_query})

        response = self.groq_client.chat.completions.create(
            model=GROQ_MODEL,
            messages=messages,
            temperature=0.3,
            max_tokens=1024,
        )

        answer = response.choices[0].message.content
        self.conversation_history.append({"role": "user", "content": user_query})
        self.conversation_history.append({"role": "assistant", "content": answer})

        return answer, retrieved_chunks

    def clear_history(self):
        self.conversation_history = []

    def clear_all(self):
        self.faiss_index.clear()
        self.conversation_history = []
        self.loaded_docs = []

    @property
    def is_ready(self):
        return self.faiss_index.num_chunks > 0