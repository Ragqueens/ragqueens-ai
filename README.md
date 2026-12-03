# IntelliWave – AI-Powered Enterprise Knowledge Assistant

IntelliWave is an AI-powered Retrieval-Augmented Generation (RAG) system designed to help organizations retrieve accurate, context-aware answers from large collections of enterprise documents.

It combines **Hybrid Search (BM25 + Semantic Search)** with **Gemini-powered answer generation** to deliver relevant, evidence-backed responses with source citations.

## 🚀 Key Features

- **Hybrid Retrieval:** Combines keyword-based BM25 search with semantic vector search.
- **Semantic Search:** Uses Sentence Transformers (`all-MiniLM-L6-v2`) to understand query meaning.
- **Vector Database:** Uses ChromaDB for persistent document embeddings and retrieval.
- **AI Answer Generation:** Integrates Google Gemini API for context-aware responses.
- **Source Citations:** Provides supporting document references with generated answers.
- **Enterprise-focused:** Designed to retrieve information from structured and unstructured enterprise datasets.
- **Interactive Web Interface:** User-friendly frontend for asking questions and viewing AI-generated responses.

## 🛠️ Tech Stack

| Component | Technology |
|---|---|
| Backend | Python, FastAPI |
| Frontend | HTML, CSS, JavaScript |
| LLM | Google Gemini |
| Vector Database | ChromaDB |
| Embeddings | Sentence Transformers |
| Keyword Retrieval | BM25 |
| Retrieval Strategy | Hybrid Search / Reciprocal Rank Fusion |

## 🏗️ System Architecture

1. **Document Ingestion:** Enterprise documents are processed and converted into searchable chunks.
2. **Embedding Generation:** Sentence Transformers generate semantic embeddings.
3. **Indexing:** Document embeddings are stored in ChromaDB.
4. **Hybrid Retrieval:** BM25 and semantic retrieval identify relevant document chunks.
5. **Rank Fusion:** Reciprocal Rank Fusion combines retrieval results.
6. **Answer Generation:** Retrieved context is passed to Gemini to generate grounded answers.
7. **Response Delivery:** Answers and relevant source references are returned through the FastAPI backend to the frontend.

## 📂 Project Structure

```text
ragqueens-ai/
│
├── backend/
│   ├── retrieval/
│   │   └── hybrid_retriever.py
│   ├── generator.py
│   └── main.py
│
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── script.js
│
├── data/
│   └── mwi_dataset/
│
├── chroma_db/
│
├── .env
├── .gitignore
└── README.md
```

## ⚙️ Setup and Installation

### 1. Clone the Repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd ragqueens-ai
```

### 2. Create a Virtual Environment

```bash
py -3.11 -m venv venv311
```

Activate it on Windows PowerShell:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv311\Scripts\Activate.ps1
```

### 3. Install Dependencies

```bash
pip install fastapi uvicorn chromadb sentence-transformers rank-bm25 python-dotenv google-genai
```

### 4. Configure Environment Variables

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_gemini_api_key
```

Never commit your API key or `.env` file to GitHub.

### 5. Run the Backend

From the project root:

```bash
uvicorn backend.main:app --host 127.0.0.1 --port 8001
```

Backend API:

`http://127.0.0.1:8001`

API Documentation:

`http://127.0.0.1:8001/docs`

### 6. Run the Frontend

Open another terminal:

```bash
cd frontend
python -m http.server 5500
```

Open in your browser:

`http://localhost:5500`

## 🔍 Retrieval Pipeline

IntelliWave uses a hybrid retrieval approach:

- **BM25:** Finds relevant documents using keyword matching.
- **Semantic Search:** Retrieves documents based on contextual similarity.
- **Reciprocal Rank Fusion (RRF):** Combines rankings from both retrieval methods to improve relevance.

This approach helps retrieve information even when the user's wording differs from the original documents.

## 🎯 Use Cases

- Enterprise document intelligence
- Internal knowledge retrieval
- Financial and payout investigation
- Security and compliance analysis
- Evidence-based question answering
- Searching large organizational datasets

## 🔐 Security & Reliability

- Uses environment variables for API key configuration.
- Grounds generated responses in retrieved context.
- Avoids unsupported claims when evidence is unavailable.
- Includes source references to improve answer traceability.

## 👩‍💻 Team

**Team Ragqueens**

Developed for **RAG Quest – MNNIT Allahabad**.

---

*IntelliWave – Turning enterprise data into actionable intelligence.*
