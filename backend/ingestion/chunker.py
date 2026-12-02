
def chunk_text(text, chunk_size=2000, overlap=200):
    chunks = []

    # Paragraphs ko preserve karte hue chunks banana
    paragraphs = text.split("\n\n")

    current_chunk = ""

    for paragraph in paragraphs:
        paragraph = paragraph.strip()

        if not paragraph:
            continue

        # Agar paragraph current chunk mein fit hota hai
        if len(current_chunk) + len(paragraph) <= chunk_size:
            current_chunk += "\n\n" + paragraph if current_chunk else paragraph

        else:
            if current_chunk:
                chunks.append(current_chunk)

            # Bada paragraph ho toh usko smaller parts mein split karo
            while len(paragraph) > chunk_size:
                chunks.append(paragraph[:chunk_size])
                paragraph = paragraph[chunk_size - overlap:]

            current_chunk = paragraph

    if current_chunk:
        chunks.append(current_chunk)

    return chunks



def chunk_records(records):
    chunked_records = []

    for record in records:
        text = record["text"]
        metadata = record["metadata"]

        # Database ki har row ko ek single chunk rakho
        if metadata.get("type") == "database":
            chunks = [text]

        else:
            chunks = chunk_text(text)

        for i, chunk in enumerate(chunks):
            chunked_records.append({
                "text": chunk,
                "metadata": {
                    **metadata,
                    "chunk_index": i
                }
            })

    print("Total chunks created:", len(chunked_records))
    return chunked_records
