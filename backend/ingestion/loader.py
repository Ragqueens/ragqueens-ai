import sqlite3
import os
import json
import csv
from pathlib import Path

from pypdf import PdfReader
from docx import Document


DATASET_PATH = Path("data/mwi_dataset")


def make_record(text, source, file_type, citation):
    text = str(text).strip()

    if not text:
        return None

    return {
        "text": text,
        "metadata": {
            "source": source,
            "type": file_type,
            "citation": citation
        }
    }


def load_pdf(file_path):
    records = []
    reader = PdfReader(str(file_path))

    for page_number, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""

        record = make_record(
            text,
            file_path.name,
            "document",
            f"[DOC: {file_path.name}#p{page_number}]"
        )

        if record:
            records.append(record)

    return records


def load_docx(file_path):

    doc = Document(str(file_path))

    content = []

    # Extract paragraphs
    for paragraph in doc.paragraphs:

        if paragraph.text.strip():
            content.append(paragraph.text.strip())

    # Extract tables
    for table in doc.tables:

        content.append("\n[TABLE]")

        for row in table.rows:

            row_data = [
                cell.text.strip().replace("\n", " ")
                for cell in row.cells
            ]

            content.append(" | ".join(row_data))

        content.append("[END TABLE]\n")

    text = "\n\n".join(content)

    record = make_record(
        text,
        file_path.name,
        "document",
        f"[DOC: {file_path.name}]"
    )

    return [record] if record else []



def load_text(file_path):
    records = []

    with open(file_path, "r", encoding="utf-8", errors="replace") as f:
        lines = f.readlines()

    if file_path.suffix.lower() == ".log":
        for line_number, line in enumerate(lines, start=1):
            record = make_record(
                line,
                file_path.name,
                "log",
                f"[LOG: {file_path.name}:{line_number}]"
            )

            if record:
                records.append(record)
    else:
        text = "".join(lines)

        record = make_record(
            text,
            file_path.name,
            "document",
            f"[DOC: {file_path.name}]"
        )

        if record:
            records.append(record)

    return records



def load_json(file_path):
    records = []

    folder = file_path.parent.name.lower()
    is_log = folder == "logs"

    with open(file_path, "r", encoding="utf-8") as f:
        content = f.read()

    try:
        data = json.loads(content)

        if isinstance(data, list):
            items = data
        else:
            items = [data]

    except json.JSONDecodeError:
        # Handle JSON Lines (JSONL) files
        items = []
        for line_no, line in enumerate(content.splitlines(), start=1):
            if not line.strip():
                continue
            try:
                items.append((json.loads(line), line_no))
            except json.JSONDecodeError:
                print(f"Skipping invalid JSON line {line_no}: {file_path.name}")

    for index, item in enumerate(items, start=1):
        line_no = None

        if isinstance(item, tuple):
            item, line_no = item

        if not isinstance(item, dict):
            text = json.dumps(item, ensure_ascii=False)
            item_id = str(index)
        else:
            text = json.dumps(item, ensure_ascii=False)
            item_id = (
                item.get("id")
                or item.get("email_id")
                or item.get("message_id")
                or item.get("event_id")
                or str(index)
            )

        if is_log:
            citation = f"[LOG: {file_path.name}:{line_no or index}]"
        elif folder == "emails":
            citation = f"[EMAIL: {item_id}]"
        elif folder == "slack":
            citation = f"[SLACK: {item_id}]"
        else:
            citation = f"[JSON: {file_path.name}#{item_id}]"

        records.append(
            make_record(text, file_path.name, "log" if is_log else "json", citation)
        )

    return records


def load_csv(file_path):
    records = []

    with open(
        file_path,
        "r",
        encoding="utf-8-sig",
        errors="replace",
        newline=""
    ) as f:
        reader = csv.DictReader(f)

        for row_number, row in enumerate(reader, start=1):
            text = "\n".join(
                f"{key}: {value}"
                for key, value in row.items()
                if value is not None
            )

            record = make_record(
                text,
                file_path.name,
                "csv",
                f"[CSV: {file_path.name}#row{row_number}]"
            )

            if record:
                records.append(record)

    return records


def load_sqlite(file_path):
    records = []

    conn = sqlite3.connect(str(file_path))
    conn.row_factory = sqlite3.Row

    cursor = conn.cursor()

    cursor.execute("""
        SELECT name FROM sqlite_master
        WHERE type='table'
    """)

    tables = cursor.fetchall()

    for table in tables:
        table_name = table["name"]

        cursor.execute(f'SELECT * FROM "{table_name}"')
        rows = cursor.fetchall()

        cursor.execute(f'PRAGMA table_info("{table_name}")')
        columns = cursor.fetchall()

        primary_keys = [
            col["name"] for col in columns if col["pk"]
        ]

        for row_number, row in enumerate(rows, start=1):
            data = dict(row)

            text = f"Table: {table_name}\n"
            text += "\n".join(
                f"{key}: {value}"
                for key, value in data.items()
                if value is not None
            )

            if primary_keys:
                record_id = "_".join(
                    str(data[key]) for key in primary_keys
                )
            else:
                record_id = str(row_number)

            record = make_record(
                text,
                file_path.name,
                "database",
                f"[DB: {file_path.name}#{table_name}#{record_id}]"
            )

            if record:
                records.append(record)

    conn.close()

    return records



def load_dataset(dataset_path=DATASET_PATH):
    all_records = []

    supported_extensions = {
        ".pdf", ".docx", ".txt", ".md",
        ".log", ".json", ".csv", ".db"
    }

    for file_path in Path(dataset_path).rglob("*"):
        if not file_path.is_file():
            continue

        extension = file_path.suffix.lower()

        if extension not in supported_extensions:
            continue

        print(f"Loading: {file_path.name}")

        try:
            if extension == ".pdf":
                records = load_pdf(file_path)
            elif extension == ".docx":
                records = load_docx(file_path)
            elif extension in {".txt", ".md", ".log"}:
                records = load_text(file_path)
            elif extension == ".json":
                records = load_json(file_path)
            elif extension == ".csv":
                records = load_csv(file_path)
            elif extension == ".db":
                records = load_sqlite(file_path)
            else:
                records = []

            all_records.extend(records)

        except Exception as error:
            print(f"Error loading {file_path.name}: {error}")

    print(f"\nTotal records loaded: {len(all_records)}")
    return all_records


if __name__ == "__main__":
    documents = load_dataset()

    if documents:
        print("\nSample record:")
        print(documents[0])
