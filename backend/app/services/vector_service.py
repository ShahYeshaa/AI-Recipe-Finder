from pinecone import Pinecone

from app.core.config import settings
from app.providers.embeddings.sentence_transformer_provider import (
    SentenceTransformerProvider
)


class VectorService:

    INDEX_NAME = "recipe-finder-index"

    def __init__(self):

        self.embedding_provider = (
            SentenceTransformerProvider()
        )

        self.pc = Pinecone(
            api_key=settings.PINECONE_API_KEY
        )

        self.index = self.pc.Index(
            self.INDEX_NAME
        )

    def search(
        self,
        query: str,
        top_k: int = 20
    ):

        embedding = (
            self.embedding_provider
            .embed(query)
        )

        results = self.index.query(
            vector=embedding,
            top_k=top_k,
            include_metadata=True
        )

        return results.matches