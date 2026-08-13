import os
import uuid

from dotenv import load_dotenv
from pinecone import Pinecone
from langchain_huggingface import HuggingFaceEmbeddings


load_dotenv()


class PineconeStore:

    def __init__(self, index_name: str):

        api_key = os.getenv("pinecode")

        if not api_key:
            raise ValueError(
                "PINECONE_API_KEY is not configured"
            )

        self.pc = Pinecone(
            api_key=api_key
        )

        self.index = self.pc.Index(
            index_name
        )

        self.embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2"
        )

    def add_chunks(self, chunks):

        vectors = []

        for chunk in chunks:

            vector = self.embeddings.embed_query(
                chunk.text
            )

            vector_id = str(uuid.uuid4())

            metadata = {
                "text": chunk.text,
                **chunk.metadata,
            }

            # Remove None values because Pinecone
            # does not support null metadata values.
            metadata = {
                key: value
                for key, value in metadata.items()
                if value is not None
            }

            vectors.append(
                {
                    "id": vector_id,
                    "values": vector,
                    "metadata": metadata,
                }
            )

        self.index.upsert(
            vectors=vectors
        )

        print(
            f"Inserted {len(vectors)} vectors into Pinecone."
        )