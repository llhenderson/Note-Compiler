from __future__ import annotations

from typing import Optional

from src.documents.models import Document
from src.rag.chunker import Chunker
from src.rag.chroma_store import ChromaStore
from src.rag.embeddings import EmbeddingService
from src.rag.indexing_service import IndexingService
from src.rag.retriever import RetrievedChunk, Retriever


class KnowledgeBase:
    def __init__(
        self,
        chunker: Optional[Chunker] = None,
        embeddings: Optional[EmbeddingService] = None,
        store: Optional[ChromaStore] = None,
    ) -> None:
        self.chunker = chunker or Chunker()
        self.embeddings = embeddings or EmbeddingService()
        self.store = store or ChromaStore()
        self.indexer = IndexingService(self.chunker, self.embeddings, self.store)
        self.retriever = Retriever(self.embeddings, self.store)

    def index_document(self, document: Document) -> list[object]:
        return self.indexer.index(document)

    def search(self, question: str, k: int = 5) -> list[RetrievedChunk]:
        return self.retriever.retrieve(question, k=k)
