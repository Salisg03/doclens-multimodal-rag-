from dataclasses import dataclass, field
from typing import Dict, List


@dataclass(frozen=True)
class DocumentChunk:
    chunk_id: int
    page_num: int
    text: str


@dataclass(frozen=True)
class RetrievalResult:
    chunk: DocumentChunk
    score: float


@dataclass
class RAGResponse:
    answer: str
    sources: List[RetrievalResult] = field(default_factory=list)
    timings_ms: Dict[str, float] = field(default_factory=dict)
    status: str = "ok"
