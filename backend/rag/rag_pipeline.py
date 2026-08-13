from rag.retriever import Retriever
from rag.llm import LLMService
from rag.document_resolver import DocumentResolver
from rag.document_selector import DocumentSelector

class RAGPipeline:

    def __init__(self):

        self.retriever = Retriever()
        self.llm = LLMService()
        self.document_resolver = DocumentResolver()
        self.document_selector = DocumentSelector()
        # Temporary in-memory conversation history
        self.history = []

    def build_context(self, results):

        contexts = []
        sources = []

        for match in results["matches"]:

            metadata = match.get(
                "metadata",
                {}
            )

            text = metadata.get(
                "text",
                ""
            )

            if not text:
                continue

            contexts.append(text)

            sources.append({
                "file": metadata.get(
                    "source",
                    "unknown"
                ),
                "page": metadata.get(
                    "page"
                ),
                "score": match.get(
                    "score"
                )
            })

        return (
            "\n\n---\n\n".join(contexts),
            sources
        )

    def rewrite_query(
    self,
    query: str,
    history: list
):
        if not history:
            return query

        history_text = "\n".join(
            f"{message['role']}: {message['content']}"
            for message in history[-10:]
        )

        prompt = f"""
    Rewrite the latest user question into a
    standalone search query using the conversation.

    Conversation:
    {history_text}

    Latest question:
    {query}

    Return ONLY the rewritten question.
    """

        return self.llm.generate(prompt).strip()

    def answer(
        self,
        query: str,
        user_id: str,
        document_id: str,
        history: list | None = None,
        top_k: int = 5
    ):
        documents = self.document_resolver.get_user_documents(user_id)

        selected_document = self.document_selector.select(
            query,
            documents
        )

        if not selected_document:

            return {
                "answer": (
                    "You don't have any uploaded documents yet."
                ),
                "sources": []
            }

        print(
            "Selected document:",
            selected_document["filename"]
        )
        history = history or []

        # Rewrite query using persistent history
        search_query = self.rewrite_query(
            query=query,
            history=history
        )

        print(
            f"Original query: {query}"
        )

        print(
            f"Search query: {search_query}"
        )

        # Retrieve
        results = self.retriever.search(
            query=search_query,
            user_id=user_id,
            document_id=document_id,
            top_k=top_k
        )

        # Build context
        context, sources = self.build_context(
            results
        )

        if not context:
            return {
                "answer": (
                    "I couldn't find relevant "
                    "information in the uploaded documents."
                ),
                "sources": []
            }

        # History only helps the LLM understand references
        history_text = "\n".join(
            f"{message['role']}: {message['content']}"
            for message in history[-10:]
        )

        prompt = f"""
    You are a helpful document-based AI assistant.

    Answer the user's latest question using the
    retrieved document context.

    Rules:
    1. Use the document context as the source of truth.
    2. Use conversation history only to understand
    references and intent.
    3. Do not invent information.
    4. If the answer is not present in the context,
    say that you could not find it in the documents.

    Conversation history:
    {history_text}

    Retrieved document context:
    {context}

    Latest user question:
    {query}

    Answer:
    """

        answer = self.llm.generate(prompt)

        return {
            "answer": answer,
            "sources": sources
        }