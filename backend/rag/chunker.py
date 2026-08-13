import re

from langchain_text_splitters import RecursiveCharacterTextSplitter

from rag.models import Chunk
from rag.structure import detect_sections


class DocumentChunker:

    def __init__(
        self,
        chunk_size: int = 1200,
        chunk_overlap: int = 200,
    ):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

        # Used only when an individual paragraph
        # is too large.
        self.sentence_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            separators=[
                ". ",
                "? ",
                "! ",
                "\n",
                " ",
                "",
            ],
        )

    def chunk_documents(self, documents):

        all_chunks = []

        for document in documents:

            text = document.page_content.strip()

            if not text:
                continue

            source = document.metadata.get(
                "source",
                "unknown"
            )

            page = document.metadata.get("page")

            sections = detect_sections(text)

            if sections:

                for section in sections:

                    title = section["title"]
                    content = section["content"]

                    if title:
                        section_text = (
                            f"{title}\n\n{content}"
                        )
                    else:
                        section_text = content

                    self._process_section(
                        section_text,
                        title,
                        source,
                        page,
                        all_chunks,
                    )

            else:

                self._process_paragraphs(
                    text,
                    source,
                    page,
                    all_chunks,
                )

        return all_chunks

    # -----------------------------------------
    # Structured section
    # -----------------------------------------

    def _process_section(
        self,
        section_text,
        title,
        source,
        page,
        chunks,
    ):

        paragraphs = self._extract_paragraphs(
            section_text
        )

        self._group_paragraphs(
            paragraphs,
            title,
            source,
            page,
            chunks,
        )

    # -----------------------------------------
    # Paragraph processing
    # -----------------------------------------

    def _process_paragraphs(
        self,
        text,
        source,
        page,
        chunks,
    ):

        paragraphs = self._extract_paragraphs(text)

        self._group_paragraphs(
            paragraphs,
            None,
            source,
            page,
            chunks,
        )

    # -----------------------------------------
    # Extract paragraphs
    # -----------------------------------------

    def _extract_paragraphs(self, text):

        paragraphs = re.split(
            r"\n\s*\n",
            text
        )

        return [
            paragraph.strip()
            for paragraph in paragraphs
            if paragraph.strip()
        ]

    # -----------------------------------------
    # Group paragraphs into chunks
    # -----------------------------------------

    def _group_paragraphs(
    self,
    paragraphs,
    section,
    source,
    page,
    chunks,
):

        current_paragraphs = []
        current_length = 0

        for paragraph in paragraphs:

            paragraph_length = len(paragraph)

            # -----------------------------------------
            # Large paragraph
            # -----------------------------------------

            if paragraph_length > self.chunk_size:

                # Save current chunk first
                if current_paragraphs:

                    self._create_chunk(
                        current_paragraphs,
                        section,
                        source,
                        page,
                        chunks,
                    )

                    current_paragraphs = []
                    current_length = 0

                # Split large paragraph by sentences
                sub_chunks = self._split_large_paragraph(
                    paragraph
                )

                for sub_chunk in sub_chunks:

                    chunks.append(
                        Chunk(
                            text=sub_chunk,
                            metadata={
                                "source": source,
                                "page": page,
                                "section": section,
                                "chunk_type": "large_paragraph",
                            },
                        )
                    )

                continue

            # -----------------------------------------
            # Would this paragraph exceed chunk size?
            # -----------------------------------------

            new_length = (
                current_length
                + paragraph_length
                + 2
            )

            if (
                current_paragraphs
                and new_length > self.chunk_size
            ):

                # Save current chunk
                self._create_chunk(
                    current_paragraphs,
                    section,
                    source,
                    page,
                    chunks,
                )

                # -------------------------------------
                # Semantic overlap
                # Keep the LAST COMPLETE paragraph
                # -------------------------------------

                overlap_paragraph = (
                    current_paragraphs[-1]
                )

                current_paragraphs = [
                    overlap_paragraph
                ]

                current_length = len(
                    overlap_paragraph
                ) + 2

            current_paragraphs.append(
                paragraph
            )

            current_length += (
                paragraph_length + 2
            )

        # -----------------------------------------
        # Final chunk
        # -----------------------------------------

        if current_paragraphs:

            self._create_chunk(
                current_paragraphs,
                section,
                source,
                page,
                chunks,
            )

    # -----------------------------------------
    # Create final chunk
    # -----------------------------------------

    def _create_chunk(
        self,
        paragraphs,
        section,
        source,
        page,
        chunks,
    ):

        text = "\n\n".join(paragraphs)

        chunks.append(
            Chunk(
                text=text,
                metadata={
                    "source": source,
                    "page": page,
                    "section": section,
                    "chunk_type": "paragraph",
                },
            )
        )
    def _split_large_paragraph(self, paragraph):

        return self.sentence_splitter.split_text(
            paragraph
        )