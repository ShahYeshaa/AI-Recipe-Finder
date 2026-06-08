# from sentence_transformers import SentenceTransformer
# from typing import List
# from app.providers.embeddings.base_embedding_provider import BaseEmbeddingProvider

# class SentenceTransformerProvider(BaseEmbeddingProvider):

#     def __init__(self, model_name="all-MiniLM-L6-v2"):
#         self.model = SentenceTransformer(model_name)

#     def embed(self, text: str) -> List[float]:
#         return self.model.encode(text).tolist()

#     def embed_batch(self, texts: List[str]) -> List[List[float]]:
#         return self.model.encode(texts).tolist()

from sentence_transformers import SentenceTransformer
from typing import List

from app.providers.embeddings.base_embedding_provider import BaseEmbeddingProvider


class SentenceTransformerProvider(BaseEmbeddingProvider):

    def __init__(self, model_name="all-MiniLM-L6-v2"):
        self.model = SentenceTransformer(model_name)

    def embed(self, text: str) -> List[float]:
        return self.model.encode(
            text,
            normalize_embeddings=True
        ).tolist()

    def embed_batch(self, texts: List[str]) -> List[List[float]]:
        return self.model.encode(
            texts,
            normalize_embeddings=True
        ).tolist()