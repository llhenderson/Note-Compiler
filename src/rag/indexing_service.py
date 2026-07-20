from src.documents.models import Document


class IndexingService:

    def __init__(
        self,
        chunker,
        embeddings,
        store,
    ):

        self.chunker = chunker

        self.embeddings = embeddings

        self.store = store

    def index(
        self,
        document: Document,
    ):

        chunks = self.chunker.chunk_document(
            document
        )

        vectors = self.embeddings.embed_chunks(
            chunks
        )

        self.store.add_chunks(
            chunks,
            vectors,
        )

        return chunks