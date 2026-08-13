import uuid
from pathlib import Path
from datetime import datetime, timezone

from rag.loader import load_pdf
from rag.chunker import DocumentChunker
from rag.pinecone_store import PineconeStore


class DocumentService:

    def __init__(
        self,
        index_name: str = "rag-chatbot"
    ):
        self.chunker = DocumentChunker()

        self.store = PineconeStore(
            index_name=index_name
        )

    def ingest_document(
        self,
        file_path: str,
        user_id: str,
        original_filename: str | None = None
    ):

        # Create ONE ID for this uploaded document
        document_id = str(uuid.uuid4())

        uploaded_at = datetime.now(
            timezone.utc
        ).isoformat()

        print(
            f"Document ID: {document_id}"
        )

        print("Loading document...")

        documents = load_pdf(
            file_path
        )

        print(
            f"Documents loaded: {len(documents)}"
        )

        print("Creating chunks...")

        chunks = self.chunker.chunk_documents(
            documents
        )

        print(
            f"Chunks created: {len(chunks)}"
        )

        # Add metadata to every chunk
        for chunk in chunks:

            chunk.metadata["user_id"] = user_id

            chunk.metadata["document_id"] = (
                document_id
            )

            chunk.metadata["filename"] = (
                original_filename
                or Path(file_path).name
            )

            chunk.metadata["uploaded_at"] = (
                uploaded_at
            )

        print("Embedding + storing...")

        self.store.add_chunks(
            chunks
        )

        print(
            "Document indexed successfully."
        )

        return {
            "document_id": document_id,
            "file": (
                original_filename
                or Path(file_path).name
            ),
            "documents": len(documents),
            "chunks": len(chunks),
            "status": "indexed"
        }