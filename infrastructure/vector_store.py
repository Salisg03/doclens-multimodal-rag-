from typing import List

import faiss
from sentence_transformers import SentenceTransformer

from domain.schemas import DocumentChunk, RetrievalResult

MODEL_NAME = "intfloat/multilingual-e5-small"


class FAISSVectorStore:
    def __init__(self, model=None):
        self.model = model or SentenceTransformer(MODEL_NAME)
        self.index = None
        self.chunks: List[DocumentChunk] = []

    def _encode(self, texts: List[str]):
        vectors = self.model.encode(texts, normalize_embeddings=True)
        return vectors.astype("float32")

    def build_index(self, chunks: List[DocumentChunk]) -> None:
        if not chunks:
            raise ValueError("Aucun texte à indexer.")
        vectors = self._encode([f"passage: {c.text}" for c in chunks])
        self.index = faiss.IndexFlatIP(vectors.shape[1])
        self.index.add(vectors)
        self.chunks = list(chunks)

    def search(self, query: str, top_k: int = 3) -> List[RetrievalResult]:
        if self.index is None:
            return []
        k = min(top_k, len(self.chunks))
        scores, ids = self.index.search(self._encode([f"query: {query}"]), k)
        return [RetrievalResult(self.chunks[i], float(s))
                for s, i in zip(scores[0], ids[0]) if i >= 0]
