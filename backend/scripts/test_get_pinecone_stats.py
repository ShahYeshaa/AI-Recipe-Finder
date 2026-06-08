from pinecone import Pinecone
from app.core.config import settings

pc = Pinecone(api_key=settings.PINECONE_API_KEY)

index = pc.Index("recipe-finder-index")

stats = index.describe_index_stats()

print(stats)