import chromadb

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