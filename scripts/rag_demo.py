import re
import sys
import uuid
from pathlib import Path

import fitz

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.documents.manager import DocumentManager
from src.documents.models import DocumentChunk
from src.rag.indexing_service import IndexingService
from src.rag.retriever import Retriever


class SimpleChunker:
    def __init__(self, chunk_size: int = 100) -> None:
        self.chunk_size = chunk_size

    def chunk_document(self, document) -> list[DocumentChunk]:
        chunks: list[DocumentChunk] = []
        for section in document.sections:
            words = section.content.split()
            for start in range(0, len(words), self.chunk_size):
                chunk_words = words[start : start + self.chunk_size]
                chunk_text = " ".join(chunk_words)
                chunks.append(
                    DocumentChunk(
                        id=str(uuid.uuid4()),
                        course=document.course,
                        source_file=document.source_file,
                        section=section.heading,
                        page=section.page,
                        text=chunk_text,
                        metadata={
                            "course": document.course,
                            "source": document.source_file,
                            "page": section.page,
                            "section": section.heading,
                        },
                    )
                )
        return chunks


class SimpleEmbeddingService:
    def __init__(self) -> None:
        self.vocabulary: list[str] = []

    def _tokenize(self, text: str) -> list[str]:
        return re.findall(r"\w+", text.lower())

    def _vectorize(self, text: str) -> list[float]:
        tokens = self._tokenize(text)
        counts: dict[str, float] = {}
        for token in tokens:
            counts[token] = counts.get(token, 0.0) + 1.0
        return [counts.get(token, 0.0) for token in self.vocabulary]

    def embed(self, text: str) -> list[float]:
        if not self.vocabulary:
            self.vocabulary = sorted(set(self._tokenize(text)))
        return self._vectorize(text)

    def embed_chunks(self, chunks: list[DocumentChunk]) -> list[list[float]]:
        texts = [chunk.text for chunk in chunks]
        all_tokens = sorted({token for text in texts for token in self._tokenize(text)})
        self.vocabulary = all_tokens
        return [self._vectorize(text) for text in texts]


class SimpleVectorStore:
    def __init__(self) -> None:
        self.chunks: list[tuple[DocumentChunk, list[float]]] = []

    def add_chunks(self, chunks: list[DocumentChunk], embeddings: list[list[float]]) -> None:
        self.chunks = list(zip(chunks, embeddings))

    def similarity_search(self, embedding: list[float], k: int = 5) -> dict:
        scored_items = []
        for chunk, stored_embedding in self.chunks:
            score = sum(a * b for a, b in zip(embedding, stored_embedding))
            scored_items.append((chunk, score))

        scored_items.sort(key=lambda item: item[1], reverse=True)
        top_items = scored_items[:k]
        return {
            "documents": [[item[0].text for item in top_items]],
            "metadatas": [[item[0].metadata for item in top_items]],
            "distances": [[max(0.0, 1.0 - item[1]) for item in top_items]],
        }


def create_sample_pdf(path: Path) -> None:
    doc = fitz.open()
    page = doc.new_page()
    page.insert_text(
        (72, 72),
        "Lecture 4: Recursion\n\nRecursion is when a function calls itself. "
        "A recursive function needs a base case to stop. In CS301, recursion is often taught with factorial and Fibonacci examples.",
    )
    doc.save(path)
    doc.close()


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    pdf_path = root / "lecture4.pdf"
    create_sample_pdf(pdf_path)

    manager = DocumentManager(output_dir=root / "data" / "outputs")
    document = manager.process_file(pdf_path, course="CS301")

    embeddings = SimpleEmbeddingService()
    store = SimpleVectorStore()
    indexer = IndexingService(SimpleChunker(), embeddings, store)
    indexer.index(document)

    retriever = Retriever(embeddings, store)
    results = retriever.retrieve("What is recursion?")

    for result in results:
        print(result.metadata)
        print(result.text[:250])
        print("-" * 40)


if __name__ == "__main__":
    main()
