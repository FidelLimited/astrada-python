"""The README prose-paragraph rule, shared by the README test (test/test_doc_examples.py) and the
README template's check in this repository's own tests, so both read paragraphs the same way.

A prose paragraph (or list item) over MAX_WORDS gets structure: short paragraphs, a list or a
table. LONG_PARAGRAPHS names any that cannot, by their first 60 characters, with the reason.
"""

import re
from typing import Dict, List, Tuple

MAX_WORDS = 80

LONG_PARAGRAPHS: Dict[str, str] = {
    # Paragraphs over MAX_WORDS that cannot be split, each with the reason. None today.
}


def prose_paragraphs(text: str) -> List[Tuple[int, str]]:
    """(line, text) of each prose paragraph: blank-line separated, outside code blocks, tables,
    headings and HTML comments; each list item counts on its own."""
    found: List[Tuple[int, str]] = []
    current: List[str] = []
    start, fence = 0, False
    for number, line in enumerate(text.splitlines(), 1):
        stripped = line.strip()
        if stripped.startswith("```"):
            fence = not fence
        if fence or stripped.startswith("```") or not stripped or stripped[0] in "#|<{":
            if current:
                found.append((start, " ".join(current)))
            current = []
            continue
        if re.match(r"(- |\d+\. )", stripped) and current:
            found.append((start, " ".join(current)))
            current = []
        if not current:
            start = number
        current.append(stripped)
    if current:
        found.append((start, " ".join(current)))
    return found


def too_long(text: str) -> List[Tuple[int, int, str]]:
    """(line, words, start) of each prose paragraph over MAX_WORDS that LONG_PARAGRAPHS does not
    name."""
    return [(line, len(paragraph.split()), paragraph[:60])
            for line, paragraph in prose_paragraphs(text)
            if len(paragraph.split()) > MAX_WORDS and paragraph[:60] not in LONG_PARAGRAPHS]
