"""STEP 2 - CHUNK: long page text -> small overlapping pieces.

Try it:  python step2_chunk.py
"""

from step1_load import load_folder

CHUNK_SIZE = 400  # maximum characters per chunk
OVERLAP = 80  # characters repeated from the previous chunk


def split_text(text, size=CHUNK_SIZE, overlap=OVERLAP):
    """Slide a window over the text, cutting at spaces so words stay whole."""
    if not 0 <= overlap < size:
        raise ValueError("overlap must be 0 or more, and smaller than size")

    chunks = []
    start = 0
    while start < len(text):
        end = min(start + size, len(text))
        if end < len(text):
            # Searching only past the overlap guarantees the window always moves forward.
            space = text.rfind(" ", start + overlap + 1, end + 1)
            if space != -1:
                end = space
        chunks.append(text[start:end].strip())
        if end == len(text):
            break

        start = end - overlap
        if text[start - 1] != " ":
            next_space = text.find(" ", start, end)
            if next_space != -1:
                start = next_space + 1
    return chunks


def chunk_pages(pages, size=CHUNK_SIZE, overlap=OVERLAP):
    """Chunk each page separately, so every chunk knows its exact page number."""
    return [
        {"text": text, "source": page["source"], "page": page["page"]}
        for page in pages
        for text in split_text(page["text"], size, overlap)
    ]


if __name__ == "__main__":
    pages = load_folder()
    chunks = chunk_pages(pages)
    print(f"{len(pages)} pages -> {len(chunks)} chunks")
    for i, chunk in enumerate(chunks[:3]):
        print(f"\n--- chunk {i} | page {chunk['page']} | {len(chunk['text'])} characters")
        print(chunk["text"])
