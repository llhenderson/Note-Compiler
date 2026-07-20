from src.documents.models import Document, DocumentSection
from src.rag.knowledge_base import KnowledgeBase


class DummyChunker:
    def chunk_document(self, document: Document):
        return [
            type(
                "Chunk",
                (),
                {
                    "text": "Recursion is when a function calls itself.",
                    "metadata": {"source": document.source_file},
                },
            )()
        ]


class DummyEmbeddings:
    def embed_chunks(self, chunks):
        return [[1.0] for _ in chunks]

    def embed(self, text: str):
        return [1.0]


class DummyStore:
    def __init__(self) -> None:
        self.added = []

    def add_chunks(self, chunks, embeddings):
        self.added = list(zip(chunks, embeddings))

    def similarity_search(self, embedding, k=5):
        return {
            "documents": [[self.added[0][0].text]],
            "metadatas": [[self.added[0][0].metadata]],
            "distances": [[0.1]],
        }


def test_knowledge_base_indexes_and_searches() -> None:
    knowledge_base = KnowledgeBase(
        chunker=DummyChunker(),
        embeddings=DummyEmbeddings(),
        store=DummyStore(),
    )

    document = Document(
        course="CS301",
        source_file="lecture4.pdf",
        sections=[DocumentSection(heading="Intro", content="Recursion is when a function calls itself.", page=1)],
    )

    knowledge_base.index_document(document)
    results = knowledge_base.search("What is recursion?")

    assert len(results) == 1
    assert results[0].metadata["source"] == "lecture4.pdf"
