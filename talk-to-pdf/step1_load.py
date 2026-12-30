"""STEP 1 - LOAD: PDF file -> text, one record per page.

Try it:  python step1_load.py
"""

from pathlib import Path

from pypdf import PdfReader

DATA_DIR = Path(__file__).parent / "data"


def load_pdf(path):
    """Return [{"text", "source", "page"}, ...] for every page that has text."""
    path = Path(path)
    pages = []
    for number, page in enumerate(PdfReader(path).pages, start=1):
        # PDFs are full of odd line breaks, so squash all whitespace to single spaces.
        text = " ".join((page.extract_text() or "").split())
        if text:
            pages.append({"text": text, "source": path.name, "page": number})
        else:
            print(f"  ! {path.name} page {number}: no text found (scanned image?), skipped")
    return pages


def load_folder(folder=DATA_DIR):
    pages = []
    for path in sorted(Path(folder).glob("*.pdf")):
        pages.extend(load_pdf(path))
    return pages


if __name__ == "__main__":
    for page in load_folder():
        print(f"\n--- {page['source']} | page {page['page']} | {len(page['text'])} characters")
        print(page["text"][:200] + "...")
