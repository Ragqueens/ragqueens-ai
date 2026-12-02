

def clean_text(text):

    if not text:
        return ""

    paragraphs = []

    for paragraph in text.split("\n\n"):

        lines = []

        for line in paragraph.splitlines():

            line = " ".join(line.split())

            if line:
                lines.append(line)

        if lines:
            paragraphs.append("\n".join(lines))

    return "\n\n".join(paragraphs)


def clean_records(records):

    cleaned_records = []

    for record in records:

        text = clean_text(record["text"])

        if text == "":
            continue

        cleaned_records.append({
            "text": text,
            "metadata": record["metadata"].copy()
        })

    print("Records before cleaning:", len(records))
    print("Records after cleaning:", len(cleaned_records))

    return cleaned_records


