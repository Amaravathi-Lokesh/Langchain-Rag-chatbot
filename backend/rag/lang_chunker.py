from langchain_text_splitters import RecursiveCharacterTextSplitter


class LangChainChunker:

    def __init__(
        self,
        chunk_size=1000,
        chunk_overlap=150
    ):

        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            separators=[
                "\n\n",
                "\n",
                ". ",
                "? ",
                "! ",
                " ",
                "",
            ],
            length_function=len,
        )

    def chunk_documents(self, documents):

        chunks = self.splitter.split_documents(
            documents
        )

        return chunks