# Helpers to extract text from PDF using pypdf
from pypdf import PdfReader
from typing import List

def extract_text_from_pdf_path(file_path: str) -> str:
    """
    Extract text from each page and return as single string.
    For scanned PDFs you'll need OCR (pytesseract) - not included here by default.
    """
    reader = PdfReader(file_path)
    pages = []
    for page in reader.pages:
        text = page.extract_text() or ""
        pages.append(text)
    return "\n\n".join(pages)

def chunk_text(full_text: str, chunk_size: int = 8000) -> List[str]:
    """
    Simple text chunker to avoid sending too long input to model.
    Returns list of chunks each <= chunk_size characters (roughly).
    """
    chunks = []
    start = 0
    n = len(full_text)
    while start < n:
        end = min(start + chunk_size, n)
        # try to cut at newline if possible
        if end < n:
            next_nl = full_text.rfind("\n", start, end)
            if next_nl > start:
                end = next_nl
        chunks.append(full_text[start:end].strip())
        start = end
    return [c for c in chunks if c]