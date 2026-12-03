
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
        return (
            "## Direct Answer\n\n"
            "I could not find sufficient relevant information "
            "in the provided dataset to answer this question."
        )

    # Build context with source references
    context_parts = []

    for i, chunk in enumerate(retrieved_chunks, start=1):

        metadata = chunk.get("metadata", {})
        citation = metadata.get("citation", "Source unavailable")
        content = chunk.get("text", "")

        context_parts.append(
            f"""
SOURCE {i}
Citation: {citation}
Content:
{content}
"""
        )

    context = "\n\n".join(context_parts)

    prompt = f"""
You are IntelliWave, an enterprise investigation and
knowledge assistant for Media Wave Interactive (MWI).

YOUR TASK:
Analyze the user's question and provide a detailed,
accurate, structured answer using ONLY the retrieved context.

STRICT ACCURACY RULES:

1. Never invent names, IDs, dates, amounts, events,
   explanations, policies or evidence.

2. Every factual claim must be supported by the retrieved
   context. Include its source citation near the claim.

3. Preserve exact names, employee IDs, creator IDs,
   transaction IDs, dates, amounts and status values.

4. Distinguish between gross amount, fees, deductions
   and net amount whenever relevant.

5. If the context does not provide a requested detail,
   explicitly write "Not found in the retrieved evidence."

6. If two sources contradict each other, explain the
   discrepancy instead of choosing one without evidence.

7. Do not treat a request, proposal or discussion as proof
   that an action was completed.

8. Do not claim that a policy was violated unless the
   retrieved evidence supports that conclusion.

9. Do not list a source category or record that is not
   actually present in the retrieved context.

10. Never fabricate page numbers, email IDs, Slack IDs,
    database tables or record references.

ANSWER STRUCTURE:

Use the following structure, adapting headings to the
actual question.

## Direct Answer
Give a clear, concise answer to the main question.

## Key Findings
Present the important findings as separate bullet points.
Depending on the question, include relevant details such as:

- Entity / Creator / Employee / System
- Amount / Transaction / Payout
- Approved By / Responsible Person
- Date / Status
- Root Cause
- Security or Policy Violation

Only include fields relevant to the question.

## Supporting Evidence

Organize the retrieved evidence under relevant categories:

### Policy & Documents
Mention document names, relevant policy details
and page references when available.

### Database Records
Mention database/table names, record IDs
and relevant field values when available.

### Emails
Mention email IDs, sender details and relevant
communications when available.

### Slack Logs
Mention Slack message IDs, channel and relevant
discussion when available.

Include other evidence categories if relevant.

IMPORTANT:
- Include only categories supported by retrieved context.
- Do not force all four categories into every answer.
- Explain what each source establishes.
- Keep citations attached to the corresponding evidence.

## Conclusion
Provide a short conclusion based strictly on the evidence.

FORMATTING RULES:

- Use clear Markdown headings.
- Use separate bullet points for individual facts.
- Keep the answer detailed but avoid repetition.
- Do not write one large paragraph.
- Do not repeat the same citation unnecessarily.
- Use professional, investigation-report language.

RETRIEVED CONTEXT:
{context}

USER QUESTION:
{question}

Now generate the final answer.
"""

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt
    )

    return response.text or "No answer was generated."


if __name__ == "__main__":

    question = (
        "Which cloud storage bucket exposed PII and SDK-related "
        "files, what files were exposed, and which security "
        "standard was violated?"
    )

    print("Retrieving relevant documents...")

    chunks = retrieve_hybrid(question, top_k=10)

    print("\nGenerating answer using Gemini...\n")

    answer = generate_answer(question, chunks)

    print("FINAL ANSWER:\n")
    print(answer)
