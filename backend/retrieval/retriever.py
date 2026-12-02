
import chromadb
from sentence_transformers import SentenceTransformer

# ChromaDB settings
DB_PATH = "chroma_db"
COLLECTION_NAME = "mwi_documents"

# Same embedding model used during ingestion
MODEL_NAME = "all-MiniLM-L6-v2"


def retrieve_chunks(question, top_k=5):

    print("Loading embedding model...")

    model = SentenceTransformer(MODEL_NAME)

    # Connect to ChromaDB
    client = chromadb.PersistentClient(path=DB_PATH)

    collection = client.get_collection(
        name=COLLECTION_NAME
    )

    # Convert user question into embedding
    query_embedding = model.encode(question).tolist()

    # Search for relevant chunks
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k
    )

    retrieved_chunks = []

    for i in range(len(results["documents"][0])):

        retrieved_chunks.append({
            "text": results["documents"][0][i],
            "metadata": results["metadatas"][0][i],
            "distance": results["distances"][0][i]
        })

    return retrieved_chunks


if __name__ == "__main__":

    question = "Why was the creator's Q3 payout delayed?"

    results = retrieve_chunks(question)

    print("\nRetrieved Results:\n")

    for i, result in enumerate(results, start=1):

        print(f"\nResult {i}")
        print("Text:", result["text"])
        print("Citation:", result["metadata"].get("citation"))
        print("Distance:", result["distance"])
