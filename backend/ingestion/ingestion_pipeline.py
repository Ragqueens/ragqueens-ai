
from backend.ingestion.loader import load_dataset
from backend.ingestion.cleaner import clean_records
from backend.ingestion.chunker import chunk_records
from backend.ingestion.vector_store import store_chunks


def run_pipeline():

    print("Step 1: Loading documents...")
    records = load_dataset()

    print("\nStep 2: Cleaning documents...")
    cleaned_records = clean_records(records)

    print("\nStep 3: Creating chunks...")
    chunked_records = chunk_records(cleaned_records)

    print("\nStep 4: Storing chunks in ChromaDB...")
    collection = store_chunks(chunked_records)

    print("\nIngestion Pipeline Completed!")

    print("Total loaded records:", len(records))
    print("Total cleaned records:", len(cleaned_records))
    print("Total chunks:", len(chunked_records))

    return chunked_records



if __name__ == "__main__":

    final_chunks = run_pipeline()

    if final_chunks:
        print("\nSample Chunk:")
        print(final_chunks[0])