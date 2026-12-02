
import os

from dotenv import load_dotenv
from google import genai

from backend.retrieval.hybrid_retriever import retrieve_hybrid


# Load API key from root .env file
load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError("GEMINI_API_KEY not found in .env file")

client = genai.Client(api_key=API_KEY)

MODEL_NAME = "gemini-3.5-flash-lite"


def generate_answer(question, retrieved_chunks):

    if not retrieved_chunks:
        return "I could not find relevant information in the dataset."

    context = ""

    for i, chunk in enumerate(retrieved_chunks, start=1):

        citation = chunk["metadata"].get(
            "citation", "Source unavailable"
        )

        context += f"""
Document {i}
Citation: {citation}
Content:
{chunk["text"]}

"""

    prompt = f"""
You are an enterprise data assistant for Media Wave Interactive (MWI).

Answer the user's question using ONLY the provided context.

Rules:
1. Do not invent facts or figures.
2. If the context does not contain the answer, clearly say so.
3. Give a clear and direct answer.
4. Include relevant source citations in square brackets.
5. Preserve exact IDs, names, dates and monetary amounts.
6. If sources disagree, mention the discrepancy.

CONTEXT:
{context}

USER QUESTION:
{question}

Provide the answer with citations.
"""

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt
    )

    return response.text or "No answer was generated."


if __name__ == "__main__":

    question = "Which cloud storage bucket exposed PII and SDK-related files, what files were exposed, and which security standard was violated?"

    print("Retrieving relevant documents...")

    chunks = retrieve_hybrid(question, top_k=5)

    print("\nGenerating answer using Gemini...\n")

    answer = generate_answer(question, chunks)

    print("FINAL ANSWER:\n")
    print(answer)
