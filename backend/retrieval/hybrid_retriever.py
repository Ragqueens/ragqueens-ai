
import re
import chromadb

from rank_bm25 import BM25Okapi
from sentence_transformers import SentenceTransformer


DB_PATH = "chroma_db"
COLLECTION_NAME = "mwi_documents"
MODEL_NAME = "all-MiniLM-L6-v2"

# Cache BM25 index so it is not rebuilt for every question
_bm25_index = None
_corpus = None
_model = None


def tokenize(text):
    return re.findall(r"\b[\w-]+\b", text.lower())


def load_bm25_index(collection):
    global _bm25_index, _corpus

    if _bm25_index is not None:
        return

    print("Loading documents for BM25...")

    total = collection.count()
    _corpus = []

    batch_size = 5000

    for offset in range(0, total, batch_size):
        result = collection.get(
            limit=batch_size,
            offset=offset,
            include=["documents", "metadatas"]
        )

        for i, doc in enumerate(result["documents"]):
            if not doc:
                continue

            _corpus.append({
                "id": result["ids"][i],
                "text": doc,
                "metadata": result["metadatas"][i]
            })

    tokenized_documents = [
        tokenize(item["text"]) for item in _corpus
    ]

    _bm25_index = BM25Okapi(tokenized_documents)

    print("BM25 index ready:", len(_corpus), "documents")


def retrieve_hybrid(question, top_k=5):
    global _model

    client = chromadb.PersistentClient(path=DB_PATH)

    collection = client.get_collection(
        name=COLLECTION_NAME
    )

    load_bm25_index(collection)

    if _model is None:
        print("Loading embedding model...")
        _model = SentenceTransformer(MODEL_NAME)

    candidate_k = min(25, collection.count())

    # 1. Semantic Search
    query_embedding = _model.encode(question).tolist()

    semantic_results = collection.query(
        query_embeddings=[query_embedding],
        n_results=candidate_k
    )

    semantic_ids = semantic_results["ids"][0]
    semantic_distances = semantic_results["distances"][0]

    # 2. BM25 Keyword Search
    query_tokens = tokenize(question)
    bm25_scores = _bm25_index.get_scores(query_tokens)

    bm25_indices = sorted(
        range(len(bm25_scores)),
        key=lambda i: bm25_scores[i],
        reverse=True
    )[:candidate_k]

    bm25_ids = [
        _corpus[i]["id"] for i in bm25_indices
    ]

    # 3. Reciprocal Rank Fusion (RRF)
    rrf_scores = {}
    rank_constant = 60

    for rank, doc_id in enumerate(semantic_ids, start=1):
        rrf_scores[doc_id] = (
            rrf_scores.get(doc_id, 0)
            + 1 / (rank_constant + rank)
        )

    for rank, doc_id in enumerate(bm25_ids, start=1):
        rrf_scores[doc_id] = (
            rrf_scores.get(doc_id, 0)
            + 1 / (rank_constant + rank)
        )

    # 4. Sort combined results
    corpus_lookup = {
        item["id"]: item for item in _corpus
    }

    distance_lookup = dict(
        zip(semantic_ids, semantic_distances)
    )

    ranked_ids = sorted(
        rrf_scores,
        key=rrf_scores.get,
        reverse=True
    )[:top_k]

    retrieved_chunks = []

    for doc_id in ranked_ids:
        item = corpus_lookup[doc_id]

        retrieved_chunks.append({
            "text": item["text"],
            "metadata": item["metadata"],
            "distance": distance_lookup.get(doc_id),
            "rrf_score": rrf_scores[doc_id]
        })

    return retrieved_chunks


if __name__ == "__main__":

    question = "Who approved payout PAY-8801 and what was the net amount?"

    results = retrieve_hybrid(question, top_k=5)

    print("\nHybrid Retrieval Results:\n")

    for i, result in enumerate(results, start=1):
        print(f"\nResult {i}")
        print("Text:", result["text"])
        print("Citation:", result["metadata"].get("citation"))
        print("Distance:", result["distance"])
        print("RRF Score:", result["rrf_score"])
