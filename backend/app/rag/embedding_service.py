from app.providers.embeddings.sentence_transformer_provider import SentenceTransformerProvider


# class EmbeddingService:

#     def __init__(self):
#         self.provider = SentenceTransformerProvider()

#     def build_text(self, recipe_name, summary, ingredients):
#         return f"""
#         {recipe_name}.
#         {summary}.
#         Ingredients: {", ".join(ingredients[:15])}
#         """.strip()

#     def get_embedding(self, text):
#         return self.provider.embed(text)

#     def get_embeddings_batch(self, texts):
#         return self.provider.embed_batch(texts)

class EmbeddingService:

    def __init__(self):
        self.provider = SentenceTransformerProvider()

    def build_text(self, name, summary, ingredients):
        return f"{name}. {summary}. {', '.join(ingredients[:15])}"

    def get_embedding(self, text):
        return self.provider.embed(text)

    def get_batch_embeddings(self, texts):
        return self.provider.embed_batch(texts)