import re


def split_conversation(documents):
    """
    Split a conversation document into meaningful
    User + Assistant topic-based chunks.
    """

    # Combine all pages into one text
    full_text = "\n".join(
        document.page_content for document in documents
    )

    # Find every "User:" section
    sections = re.split(r"\n(?=User:)", full_text)

    chunks = []

    for section in sections:
        section = section.strip()

        if not section:
            continue

        # We only want meaningful User + Assistant sections
        if section.startswith("User:"):
            chunks.append(section)

    return chunks