from pathlib import Path
import re

def read_text_sources(root):
    root = Path(root)
    records = []
    for path in sorted(root.rglob("*")):
        if path.is_file() and path.suffix.lower() in {".txt", ".md"}:
            text = path.read_text(encoding="utf-8", errors="ignore")
            records.extend(chunk_text(text, path.name))
    return records

def chunk_text(text, source_name, chunk_size=800, overlap=120):
    words = re.findall(r"\S+", text)
    records = []
    start = 0
    idx = 0
    while start < len(words):
        chunk = " ".join(words[start:start+chunk_size])
        records.append({
            "id": f"{source_name}-{idx}",
            "title": source_name,
            "source": source_name,
            "text": chunk,
            "snippet": chunk[:350] + ("..." if len(chunk) > 350 else "")
        })
        idx += 1
        start += max(1, chunk_size - overlap)
    return records
