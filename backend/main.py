from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from backend.retrieval.hybrid_retriever import retrieve_hybrid
from backend.generator import generate_answer


app = FastAPI(
    title="IntelliWave",
    description="AI-Powered Enterprise Document Intelligence",
    version="1.0"
)

# Frontend connection
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    question: str


@app.get("/")
def home():
    return {"message": "Ragqueens AI API is running!"}


@app.post("/chat")
def chat(request: ChatRequest):

    question = request.question.strip()

    if not question:
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty"
        )

    chunks = retrieve_hybrid(question, top_k=10)

    answer = generate_answer(question, chunks)

    sources = list(dict.fromkeys(
    chunk["metadata"].get("citation", "Source unavailable")
    for chunk in chunks
    if chunk["metadata"].get("citation")
))[:5]

    return {
        "question": question,
        "answer": answer,
        "sources": sources
    }