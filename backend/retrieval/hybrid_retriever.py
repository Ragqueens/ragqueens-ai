
import re
import chromadb

from collections import Counter
from rank_bm25 import BM25Okapi
from sentence_transformers import SentenceTransformer


DB_PATH = "chroma_db"
COLLECTION_NAME = "mwi_documents"
MODEL_NAME = "all-MiniLM-L6-v2"

CANDIDATE_K = 100
RRF_CONSTANT = 60

_model = None
_bm25 = None
_corpus = None
_lookup = None


def tokenize(text):
    return re.findall(r"\b[\w-]+\b", text.lower())


def load_index(collection):
    global _model, _bm25, _corpus, _lookup

    if _bm25 is not None and _model is not None:
        return

    print("Loading embedding model...")
    _model = SentenceTransformer(MODEL_NAME)

    print("Loading Chroma documents...")
    _corpus = []

    total = collection.count()

    for offset in range(0, total, 5000):
        batch = collection.get(
            limit=5000,
            offset=offset,
            include=["documents", "metadatas"]
        )

        for i, document in enumerate(batch["documents"]):
            if document:
                _corpus.append({
                    "id": batch["ids"][i],
                    "text": document,
                    "metadata": batch["metadatas"][i] or {}
                })

    _lookup = {item["id"]: item for item in _corpus}

    print("Building BM25 index...")
    _bm25 = BM25Okapi([
        tokenize(item["text"]) for item in _corpus
    ])

    print("Index ready:", len(_corpus))


def expand_query(question):
    """
    Generic query expansion.
    Adds related terminology without assuming a specific answer.
    """
    q = question.lower()

    expansions = {
        "payout": "payment disbursement compensation transfer",
        "payment": "payout disbursement transaction",
        "creator": "partner influencer channel",
        "onboarding": "KYC verification registration activation",
        "security": "privacy exposure vulnerability access control",
        "data": "records database information dataset",
        "approved": "approval authorized authorized_by approver",
        "failed": "rejected unsuccessful pending error",
        "policy": "guideline standard compliance rule",
        "issue": "incident problem error failure",
        "account": "user employee profile identity",
        "cloud": "storage bucket SDK infrastructure",
    }

    extra = []

    for key, values in expansions.items():
        if key in q:
            extra.extend(values.split())

    return question + " " + " ".join(extra)


def retrieve_candidates(query, collection):
    candidates = {}

    # Semantic retrieval
    embedding = _model.encode(query).tolist()

    semantic = collection.query(
        query_embeddings=[embedding],
        n_results=min(CANDIDATE_K, collection.count())
    )

    semantic_ids = semantic["ids"][0]

    for rank, doc_id in enumerate(semantic_ids, 1):
        candidates.setdefault(doc_id, 0)
        candidates[doc_id] += 1 / (RRF_CONSTANT + rank)

    # BM25 retrieval
    scores = _bm25.get_scores(tokenize(query))

    indices = sorted(
        range(len(scores)),
        key=lambda i: scores[i],
        reverse=True
    )[:CANDIDATE_K]

    for rank, index in enumerate(indices, 1):
        doc_id = _corpus[index]["id"]
        candidates.setdefault(doc_id, 0)
        candidates[doc_id] += 1 / (RRF_CONSTANT + rank)

    return candidates


def rerank_score(question, document, rrf_score):
    """
    General relevance scoring using query-term coverage,
    phrase overlap and retrieval fusion score.
    """
    q_tokens = set(tokenize(question))
    d_tokens = set(tokenize(document))

    if not q_tokens:
        return rrf_score

    overlap = len(q_tokens & d_tokens) / len(q_tokens)

    # Reward meaningful multi-word phrase overlap.
    q_words = question.lower().split()
    phrases = [
        " ".join(q_words[i:i + 2])
        for i in range(len(q_words) - 1)
    ]

    phrase_score = sum(
        1 for phrase in phrases
        if phrase in document.lower()
    )

    return (
        rrf_score
        + overlap * 0.02
        + min(phrase_score, 5) * 0.003
    )


def retrieve_hybrid(question, top_k=10):

    client = chromadb.PersistentClient(path=DB_PATH)

    collection = client.get_collection(
        name=COLLECTION_NAME
    )

    load_index(collection)

    expanded = expand_query(question)

    # Retrieve using both original and expanded questions.
    original_results = retrieve_candidates(
        question, collection
    )

    expanded_results = retrieve_candidates(
        expanded, collection
    )

    combined = Counter(original_results)
    combined.update(expanded_results)

    ranked = []

    for doc_id, score in combined.items():
        item = _lookup.get(doc_id)

        if not item:
            continue

        final_score = rerank_score(
            question,
            item["text"],
            score
        )

        ranked.append((final_score, item))

    ranked.sort(
        key=lambda x: x[0],
        reverse=True
    )

    results = []
    seen = set()

    for score, item in ranked:
        citation = item["metadata"].get(
            "citation", ""
        )

        if citation and citation in seen:
            continue

        if citation:
            seen.add(citation)

        results.append({
            "text": item["text"],
            "metadata": item["metadata"],
            "rrf_score": score
        })

        if len(results) >= top_k:
            break

    return results


if __name__ == "__main__":

    questions = [
        "Which creator had a failed onboarding but still received a Q3 payout? What was the payout amount, and who approved it?",
        "Which cloud storage bucket exposed PII through an SDK, what files were inside, and which security standard was violated?",
    ]

    for question in questions:
        print("\n" + "=" * 80)
        print("QUESTION:", question)

        results = retrieve_hybrid(question, top_k=10)

        for i, item in enumerate(results, 1):
            print(f"\nRESULT {i}")
            print("SOURCE:", item["metadata"].get("citation"))
            print(item["text"][:1200])
