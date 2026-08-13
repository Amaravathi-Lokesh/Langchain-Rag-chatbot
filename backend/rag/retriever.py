from rag.pinecone_store import PineconeStore


class Retriever:

    def __init__(
        self,
        index_name: str = "rag-chatbot"
    ):

        self.store = PineconeStore(
            index_name=index_name
        )

    def search(
        self,
        query: str,
        user_id: str,
        document_id: str,
        top_k: int = 5,
        score_threshold: float = 0.45
    ):

        query_vector = (
            self.store.embeddings.embed_query(
                query
            )
        )

        results = self.store.index.query(
            vector=query_vector,
            document_id=document_id,
            top_k=top_k,
            include_metadata=True,
            filter={
                "user_id": {
                    "$eq": user_id
                }
            }
        )

        filtered_matches = []

        for match in results["matches"]:

            score = match["score"]

            print(
                f"Score: {score}"
            )

            if score >= score_threshold:
                filtered_matches.append(
                    match
                )

        print(
            f"Retrieved "
            f"{len(filtered_matches)} "
            f"relevant chunks"
        )

        return {
            "matches": filtered_matches
        }