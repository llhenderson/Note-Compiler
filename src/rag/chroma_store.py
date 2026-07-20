import chromadb

from src.documents.models import DocumentChunk

class ChromaStore:

    def __init__(
        self,
        path: str = "data/chroma",
        collection_name: str = "courses",
    ):

        self.client = chromadb.PersistentClient(path)

        self.collection = self.client.get_or_create_collection(
            collection_name
        )

    def add_chunks(
        self,
        chunks: list[DocumentChunk],
        embeddings,
    ):

        self.collection.add(

            ids=[c.id for c in chunks],

            documents=[c.text for c in chunks],

            metadatas=[c.metadata for c in chunks],

            embeddings=embeddings,
        )

    def similarity_search(
        self,
        embedding,
        k=5,
    ):

        return self.collection.query(

            query_embeddings=[embedding],

            n_results=k,
        )