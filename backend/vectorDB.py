import os

from dotenv import load_dotenv
from pinecone import Pinecone, ServerlessSpec


load_dotenv()


API_KEY = os.getenv("pinecode")

if not API_KEY:
    raise ValueError(
        "PINECONE_API_KEY is not configured"
    )


INDEX_NAME = "rag-chatbot"

DIMENSION = 384

METRIC = "cosine"


pc = Pinecone(
    api_key=API_KEY
)


if pc.has_index(INDEX_NAME):

    print(
        f"Index '{INDEX_NAME}' already exists."
    )

else:

    print(
        f"Creating index '{INDEX_NAME}'..."
    )

    pc.create_index(
        name=INDEX_NAME,
        dimension=DIMENSION,
        metric=METRIC,
        spec=ServerlessSpec(
            cloud="aws",
            region="us-east-1"
        ),
        deletion_protection="disabled",
    )

    print("Index creation requested.")


print("\nAvailable indexes:")

for index in pc.list_indexes():
    print(index)