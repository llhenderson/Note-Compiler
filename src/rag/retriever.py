from dataclasses import dataclass


@dataclass
class RetrievedChunk:

    text: str

    metadata: dict

    score: float

class Retriever:

    def __init__(
        self,
        embeddings,
        vector_store,
    ):

        self.embeddings = embeddings

        self.vector_store = vector_store

    def retrieve(
        self,
        question: str,
        k=5,
    ):

        embedding = self.embeddings.embed(
            question
        )

        results = self.vector_store.similarity_search(
            embedding,
            k,
        )

        retrieved = []

        for doc, meta, dist in zip(

            results["documents"][0],

            results["metadatas"][0],

            results["distances"][0],
        ):

            retrieved.append(

                RetrievedChunk(

                    text=doc,

                    metadata=meta,

                    score=dist,
                )
            )

        return retrieved