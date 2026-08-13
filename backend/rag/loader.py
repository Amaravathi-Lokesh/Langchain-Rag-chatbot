from pathlib import Path

from langchain_community.document_loaders import (
    PyPDFLoader,
    TextLoader,
    Docx2txtLoader,
    UnstructuredMarkdownLoader,
    UnstructuredHTMLLoader,
)
from langchain_community.document_loaders import UnstructuredPowerPointLoader


def load_pdf(file_path: str):

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(
            f"File not found: {file_path}"
        )

    extension = path.suffix.lower()

    print(
        f"Loading {path.name} ({extension})"
    )

    # PDF
    if extension == ".pdf":

        loader = PyPDFLoader(
            str(path)
        )

    # Plain text
    elif extension == ".txt":

        loader = TextLoader(
            str(path),
            encoding="utf-8"
        )

    # Word document
    elif extension == ".docx":

        loader = Docx2txtLoader(
            str(path)
        )

    # Markdown
    elif extension == ".md":

        loader = UnstructuredMarkdownLoader(
            str(path)
        )

    # HTML
    elif extension in [".html", ".htm"]:

        loader = UnstructuredHTMLLoader(
            str(path)
        )
    elif extension == ".pptx":
        loader=UnstructuredPowerPointLoader(str(path))

    else:

        raise ValueError(
            f"Unsupported file type: {extension}"
        )

    documents = loader.load()

    print(
        f"Loaded {len(documents)} document objects"
    )

    return documents