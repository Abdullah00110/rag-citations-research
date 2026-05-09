import fitz  # PyMuPDF
import json
from pathlib import Path
from typing import List, Dict
import re


def extract_text_from_pdf(pdf_path: str) -> List[Dict]:
    """Extract text from PDF, returning list of pages with text and metadata."""
    doc = fitz.open(pdf_path)
    pages = []
    
    title = doc.metadata.get("title") or Path(pdf_path).stem
    
    for page_num, page in enumerate(doc):
        text = page.get_text()
        if text.strip():
            pages.append({
                "paper_title": title,
                "filename": Path(pdf_path).name,
                "page_number": page_num + 1,
                "text": text
            })
    doc.close()
    return pages


def chunk_text(text: str, chunk_size: int = 600, overlap: int = 100) -> List[str]:
    """Split text into chunks by sentence boundaries, respecting approximate token size."""
    char_size = chunk_size * 4
    char_overlap = overlap * 4
    
    sentences = re.split(r'(?<=[.!?])\s+', text)
    
    chunks = []
    current_chunk = ""
    
    for sentence in sentences:
        if len(current_chunk) + len(sentence) < char_size:
            current_chunk += " " + sentence
        else:
            if current_chunk.strip():
                chunks.append(current_chunk.strip())
            if char_overlap > 0 and len(current_chunk) > char_overlap:
                current_chunk = current_chunk[-char_overlap:] + " " + sentence
            else:
                current_chunk = sentence
    
    if current_chunk.strip():
        chunks.append(current_chunk.strip())
    
    return chunks


def ingest_directory(pdf_dir: str = "data") -> List[Dict]:
    """Process all PDFs in directory, return list of chunks with metadata."""
    all_chunks = []
    chunk_id = 0
    
    pdf_files = list(Path(pdf_dir).glob("*.pdf"))
    print(f"Found {len(pdf_files)} PDFs in {pdf_dir}/")
    
    if len(pdf_files) == 0:
        print(f"⚠️  No PDFs found. Add some to the {pdf_dir}/ folder first.")
        return []
    
    for pdf_path in pdf_files:
        print(f"Processing: {pdf_path.name}")
        try:
            pages = extract_text_from_pdf(str(pdf_path))
            for page in pages:
                chunks = chunk_text(page["text"])
                for chunk_text_content in chunks:
                    all_chunks.append({
                        "chunk_id": f"chunk_{chunk_id}",
                        "text": chunk_text_content,
                        "paper_title": page["paper_title"],
                        "filename": page["filename"],
                        "page_number": page["page_number"]
                    })
                    chunk_id += 1
        except Exception as e:
            print(f"  ⚠️  Failed to process {pdf_path.name}: {e}")
    
    print(f"\n✅ Total chunks: {len(all_chunks)}")
    return all_chunks


if __name__ == "__main__":
    chunks = ingest_directory("data")
    if chunks:
        Path("eval").mkdir(exist_ok=True)
        with open("eval/chunks.json", "w", encoding="utf-8") as f:
            json.dump(chunks, f, indent=2, ensure_ascii=False)
        print(f"💾 Saved {len(chunks)} chunks to eval/chunks.json")
