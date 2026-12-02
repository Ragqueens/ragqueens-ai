
import chromadb
from sentence_transformers import SentenceTransformer
import hashlib


# ChromaDB settings
DB_PATH = "chroma_db"
COLLECTION_NAME = "mwi_documents"

# Embedding model
MODEL_NAME = "all-MiniLM-L6-v2"


def store_chunks(chunks):

    print("Loading embedding model...")

    model = SentenceTransformer(MODEL_NAME)

    # Create local ChromaDB database
    client = chromadb.PersistentClient(path=DB_PATH)

    # Create or open collection
    collection = client.get_or_create_collection(
        name=COLLECTION_NAME
    )

    batch_size = 100

    for start in range(0, len(chunks), batch_size):

        batch = chunks[start:start + batch_size]

        texts = [chunk["text"] for chunk in batch]

        metadatas = [
            chunk["metadata"] for chunk in batch
        ]

        # Convert text into numerical vectors
        embeddings = model.encode(texts).tolist()

                # Create unique and repeatable IDs
        ids = []

        for chunk in batch:

            unique_text = (
                str(chunk["metadata"].get("source", ""))
                + str(chunk["metadata"].get("citation", ""))
                + str(chunk["metadata"].get("chunk_index", 0))
                + chunk["text"]
            )

            chunk_id = hashlib.md5(
                unique_text.encode()
            ).hexdigest()

            ids.append(chunk_id)

        # Store everything in ChromaDB
        collection.upsert(
            ids=ids,
            documents=texts,
            embeddings=embeddings,
            metadatas=metadatas
        )

        print(
            "Stored chunks:",
            min(start + batch_size, len(chunks)),
            "/",
            len(chunks)
        )

    print("All chunks stored successfully!")

    return collection
