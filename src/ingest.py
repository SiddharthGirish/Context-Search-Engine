import os
import uuid
import pdfplumber
import docx
import nltk
from nltk.tokenize import sent_tokenize
from typing import List, Dict
from pdf2image import convert_from_path
import pytesseract

try:
    nltk.data.find("tokenizers/punkt_tab")
except LookupError:
    nltk.download("punkt")
    nltk.download("punkt_tab")

CHUNK_SIZE = 400
CHUNK_OVERLAP = 50

def extract_text_from_pdf(path):
    """Safely extract text from a PDF using pdfplumber, with OCR fallback."""
    text = ""
    try:
        with pdfplumber.open(path) as pdf:
            for page in pdf.pages:
                text += page.extract_text() or ""
    except Exception as e:
        print(f"Skipping invalid or unreadable PDF: {path}\n   Error: {e}")

    # Fallback: OCR if no text found
    if not text.strip():
        print(f"No text found in {path}, using OCR fallback...")
        try:
            images = convert_from_path(path)
            for img in images:
                text += pytesseract.image_to_string(img)
        except Exception as e:
            print(f"OCR extraction failed for {path}: {e}")

    return text.strip()

def extract_text_from_docx(path):
    """Extract text from a DOCX file."""
    try:
        doc = docx.Document(path)
        return "\n".join(p.text for p in doc.paragraphs)
    except Exception as e:
        print(f"Failed to read DOCX: {path}\n   Error: {e}")
        return ""


def load_file(path):
    """Detect file type and load its text safely."""
    if not os.path.exists(path):
        print(f"File not found: {path}")
        return ""

    ext = os.path.splitext(path)[1].lower()

    if ext == ".pdf":
        return extract_text_from_pdf(path)
    elif ext in (".docx", ".doc"):
        return extract_text_from_docx(path)
    elif ext in (".txt", ".md"):
        try:
            with open(path, "r", encoding="utf-8") as f:
                return f.read()
        except Exception as e:
            print(f"Could not read text file: {path}\n   Error: {e}")
            return ""
    else:
        print(f"Unsupported file type: {path}")
        return ""


def chunk_text(text, chunk_size=CHUNK_SIZE, overlap=CHUNK_OVERLAP):
    """Split text into overlapping chunks for embeddings."""
    if not text.strip():
        return []

    sentences = sent_tokenize(text)
    chunks = []
    current = []
    char_count = 0

    for s in sentences:
        current.append(s)
        char_count += len(s)
        if char_count >= chunk_size:
            chunks.append(" ".join(current))
            current = current[-3:] if overlap > 0 else []
            char_count = sum(len(x) for x in current)

    if current:
        chunks.append(" ".join(current))

    return chunks


def ingest_file(file_path, metadata):
    """Convert a document into smaller, metadata-tagged chunks."""
    text = load_file(file_path)
    if not text.strip():
        print(f"No text extracted from {file_path}, skipping.")
        return []

    chunks = chunk_text(text)
    items = []
    for i, c in enumerate(chunks):
        items.append({
            "id": f"{metadata['id']}_chunk_{i}",
            "source_id": metadata['id'],
            "text": c,
            "title": metadata.get('title'),
            "source": metadata.get('source'),
            "difficulty": metadata.get('difficulty', None),
            "filename": os.path.basename(file_path)
        })
    return items