from __future__ import annotations
import fitz
import re

MAX_FILE_MB = 15
MAX_FILES = 20

def _clean_text(text: str) -> str:
    text = text.replace("\x00", " ")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()

def extract_text_from_bytes(name: str, content: bytes) -> str:
    suffix = name.lower().rsplit(".", 1)[-1] if "." in name else ""
    if suffix == "txt":
        for encoding in ("utf-8", "utf-8-sig", "latin-1"):
            try:
                return _clean_text(content.decode(encoding))
            except UnicodeDecodeError:
                continue
        return ""
    if suffix == "pdf":
        text_parts = []
        with fitz.open(stream=content, filetype="pdf") as pdf:
            for page in pdf:
                text_parts.append(page.get_text("text"))
        return _clean_text("\n\n".join(text_parts))
    raise ValueError(f"Unsupported file type: {suffix}")

def process_uploads(uploaded_files):
    documents, warnings = [], []
    if len(uploaded_files) > MAX_FILES:
        warnings.append(f"Only the first {MAX_FILES} files were processed.")
    for file in uploaded_files[:MAX_FILES]:
        name = file.name
        content = file.getvalue()
        if len(content) > MAX_FILE_MB * 1024 * 1024:
            warnings.append(f"{name}: skipped because it exceeds {MAX_FILE_MB} MB.")
            continue
        try:
            text = extract_text_from_bytes(name, content)
            if not text:
                warnings.append(f"{name}: no extractable text. Scanned PDFs may need OCR.")
                continue
            paragraphs = [p.strip() for p in re.split(r"\n\s*\n|(?<=[.!?])\s+(?=[A-Z])", text) if len(p.strip()) > 20]
            if not paragraphs:
                paragraphs = [text]
            documents.append({
                "name": name,
                "text": text,
                "paragraphs": paragraphs,
                "word_count": len(text.split()),
                "paragraph_count": len(paragraphs),
            })
        except Exception as exc:
            warnings.append(f"{name}: could not be processed ({exc}).")
    return documents, warnings
