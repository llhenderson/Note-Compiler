from openai import OpenAI

class EmbeddingService:
    def __init__(
        self,
        model: str = "text-embedding-3-small",
    ):
        self.client = OpenAI()
        self.model = model

    def embed(self, text: str) -> list[float]:
        response = self.client.embeddings.create(
            model=self.model,
            input=text
        )

        return response.data[0].embedding
    
    def embed_chunks(self, chunks):
        response = self.client.embeddings.create(
            model=self.model,
            input=[chunk.text for chunk in chunks]
        )

        return [e.embedding for e in response.data]


