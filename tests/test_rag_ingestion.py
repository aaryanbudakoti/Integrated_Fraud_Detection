from src.rag.ingestion import chunk_text

def test_chunk():
    rows=chunk_text("one two three four five", "demo.txt", chunk_size=3, overlap=1)
    assert rows
    assert rows[0]["title"]=="demo.txt"
