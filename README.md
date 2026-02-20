# 🧠 DocMind AI — RAG Chatbot

A **Retrieval-Augmented Generation (RAG)** chatbot for document Q&A using:
- **FAISS** vector database for fast similarity search
- **SentenceTransformers** (`all-MiniLM-L6-v2`) for embeddings
- **Groq API** with **Llama 3.1 8B Instant** for generation
- **Streamlit** for the animated UI

---

## 📁 File Structure

```
├── rag_engine.py      # Core RAG logic (indexing, retrieval, chat)
├── app.py             # Streamlit UI
├── requirements.txt   # Python dependencies
└── README.md
```

---

## 🚀 Quick Start

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Get a Groq API key
Sign up free at https://console.groq.com → create an API key.

### 3. Run the app
```bash
streamlit run app.py
```

### 4. Use the app
1. Paste your **Groq API key** in the sidebar
2. Upload **PDF / DOCX / TXT / MD** files
3. Click **⚡ Index Documents**
4. Ask questions in the chat!

---

## 🏗️ How It Works

```
User Query
    │
    ▼
SentenceTransformer Embedding (all-MiniLM-L6-v2)
    │
    ▼
FAISS IndexFlatIP (cosine similarity on normalized vectors)
    │
    ▼
Top-K Relevant Chunks Retrieved
    │
    ▼
Groq API → Llama 3.1 8B (context + conversation history)
    │
    ▼
Answer + Source Citations
```

**Key parameters** (edit in `rag_engine.py`):

| Parameter | Default | Description |
|---|---|---|
| `CHUNK_SIZE` | 800 | Characters per text chunk |
| `CHUNK_OVERLAP` | 150 | Overlap between chunks |
| `TOP_K` | 5 | Chunks retrieved per query |
| `GROQ_MODEL` | `llama-3.1-8b-instant` | Groq model used |

---

## 🧩 Using rag_engine.py Programmatically

```python
from rag_engine import RAGChatbot

bot = RAGChatbot(api_key="gsk_...")
ok, msg = bot.load_document("my_report.pdf")
print(msg)

answer, sources = bot.chat("What are the main findings?")
print(answer)

for s in sources:
    print(f"  [{s['score']:.2f}] {s['source']}: {s['chunk'][:100]}...")
```

---

## 📦 Supported File Types
- PDF (`.pdf`)
- Word Documents (`.docx`, `.doc`)
- Plain Text (`.txt`)
- Markdown (`.md`)
