import re


class DocumentSelector:

    def extract_filename(
        self,
        query: str,
        documents: list
    ):

        query_lower = query.lower()

        # Exact filename match first
        for document in documents:

            filename = document["filename"]

            if filename.lower() in query_lower:
                return document

        # Match filename without extension
        for document in documents:

            filename = document["filename"]

            name_without_extension = (
                filename.rsplit(".", 1)[0]
            )

            if (
                name_without_extension.lower()
                in query_lower
            ):
                return document

        return None

    def latest_document(
        self,
        documents: list
    ):

        if not documents:
            return None

        documents_with_time = [
            document
            for document in documents
            if document.get("uploaded_at")
        ]

        if not documents_with_time:
            return documents[0]

        return max(
            documents_with_time,
            key=lambda x: x["uploaded_at"]
        )

    def select(
        self,
        query: str,
        documents: list
    ):

        explicit = self.extract_filename(
            query,
            documents
        )

        if explicit:
            return explicit

        return self.latest_document(
            documents
        )