import fitz  # PyMuPDF
import docx
import csv
import os

CHUNK_SIZE = 800  # adjustable


def chunk_text(text: str):
    chunks = []
    for i in range(0, len(text), CHUNK_SIZE):
        chunks.append(text[i:i + CHUNK_SIZE])
    return chunks


# ======================
# PDF Extraction (AMAN)
# ======================
def extract_pdf(path: str):
    doc = fitz.open(path)
    all_text = []

    for page in doc:  # proses per-halaman, TIDAK loading seluruh file
        text = page.get_text("text")
        if text:
            all_text.append(text)

    full_text = "\n".join(all_text)
    return chunk_text(full_text)


# ======================
# DOCX Extraction (AMAN)
# ======================
def extract_docx(path: str):
    doc = docx.Document(path)
    lines = []

    for para in doc.paragraphs:
        if para.text.strip():
            lines.append(para.text)

    full_text = "\n".join(lines)
    return chunk_text(full_text)


# ======================
# CSV Extraction (AMAN)
# ======================
def extract_csv(path: str):
    rows = []
    with open(path, newline='', encoding="utf-8") as f:
        reader = csv.reader(f)
        for row in reader:
            rows.append(" | ".join(row))

    full_text = "\n".join(rows)
    return chunk_text(full_text)


# ======================
# MAIN ROUTER
# ======================
def extract(path: str, filename: str):
    ext = os.path.splitext(filename)[1].lower()

    if ext == ".pdf":
        return extract_pdf(path)
    elif ext == ".docx":
        return extract_docx(path)
    elif ext == ".csv":
        return extract_csv(path)
    else:
        raise ValueError(f"Unsupported file type: {ext}")
