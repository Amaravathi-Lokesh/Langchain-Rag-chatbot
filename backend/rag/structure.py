import re


def detect_sections(text: str):
    """
    Detect heading-like sections in plain text.

    Returns a list of dictionaries containing
    section title and section content.
    """

    lines = text.splitlines()

    sections = []

    current_title = None
    current_content = []

    for line in lines:
        line = line.strip()

        if not line:
            continue

        # Detect Markdown-style headings
        is_heading = bool(re.match(r"^#{1,6}\s+", line))

        if is_heading:

            if current_content:
                sections.append(
                    {
                        "title": current_title,
                        "content": "\n".join(current_content).strip(),
                    }
                )

            current_title = re.sub(r"^#{1,6}\s+", "", line).strip()
            current_content = []

        else:
            current_content.append(line)

    # Add final section
    if current_content:
        sections.append(
            {
                "title": current_title,
                "content": "\n".join(current_content).strip(),
            }
        )

    return sections