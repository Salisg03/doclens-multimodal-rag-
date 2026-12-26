from typing import List

import pymupdf as fitz  # PyMuPDF

from domain.schemas import DocumentChunk


class PDFIngestor:
    def __init__(self, chunk_size: int = 800, overlap: int = 150):
        if not 0 <= overlap < chunk_size:
            raise ValueError("Il faut 0 <= overlap < chunk_size")
        self.chunk_size = chunk_size
        self.overlap = overlap

    def extract_and_chunk(self, pdf_path: str) -> List[DocumentChunk]:
        chunks: List[DocumentChunk] = []
        with fitz.open(pdf_path) as doc:
            for page_num, page in enumerate(doc, start=1):
                text = " ".join(page.get_text().split())
                start = 0
                while start < len(text):
                    end = start + self.chunk_size
                    chunks.append(DocumentChunk(len(chunks), page_num, text[start:end]))
                    if end >= len(text):
                        break
                    start = end - self.overlap
        return chunks
