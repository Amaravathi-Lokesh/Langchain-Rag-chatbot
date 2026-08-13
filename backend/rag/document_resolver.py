from rag.pinecone_store import PineconeStore


class DocumentResolver:

    def __init__(
        self,
        index_name: str = "rag-chatbot"
    ):

        self.store = PineconeStore(
            index_name=index_name
        )

    def get_user_documents(
        self,
        user_id: str
    ):

        # Query Pinecone for vectors belonging
        # to the authenticated user.
        results = self.store.index.query(
            vector=[0.0] * 384,
            top_k=10000,
            include_metadata=True,
            filter={
                "user_id": {
                    "$eq": user_id
                }
            }
        )

        documents = {}

        for match in results["matches"]:

            metadata = match.get(
                "metadata",
                {}
            )

            document_id = metadata.get(
                "document_id"
            )

            if not document_id:
                continue

            uploaded_at = metadata.get(
                "uploaded_at"
            )

            documents[document_id] = {
                "document_id": document_id,
                "filename": metadata.get(
                    "filename",
                    "unknown"
                ),
                "uploaded_at": uploaded_at,
            }

        return list(documents.values())