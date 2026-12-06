# coding: utf-8
"""API path templates, matched segment by segment. Hand-written; not generated.

A template is a path as the API definition writes it (``/subaccounts/{subaccountId}/team-link``).
A path fits when it has as many ``/``-separated segments as the template and each segment fits
its template segment: literal text matches itself exactly, and each ``{name}`` matches one or more
characters (never a ``/``, since the path is split on it). A segment can mix both
(``{jobId}:cancel``). A ``{`` without a closing ``}`` in the same segment is literal text.
"""

from typing import List, Optional, Tuple

_Part = Optional[str]
"""Literal text, or None for a ``{name}``."""


def _parts(segment: str) -> Tuple[_Part, ...]:
    parts: List[_Part] = []
    literal = ""
    i = 0
    while i < len(segment):
        if segment[i] == "{":
            end = segment.find("}", i + 1)
            name = segment[i + 1:end] if end > 0 else ""
            if name and "{" not in name:
                if literal:
                    parts.append(literal)
                    literal = ""
                parts.append(None)
                i = end + 1
                continue
        literal += segment[i]
        i += 1
    if literal:
        parts.append(literal)
    return tuple(parts)


def _fits(parts: Tuple[_Part, ...], text: str) -> bool:
    # Backtracks over split points for each parameter in a segment (about n**k for k
    # parameters). Fine: templates come only from the spec, with one or two per segment.
    if not parts:
        return text == ""
    head, rest = parts[0], parts[1:]
    if head is not None:
        return text.startswith(head) and _fits(rest, text[len(head):])
    if not rest:
        return text != ""
    return any(_fits(rest, text[end:]) for end in range(1, len(text) + 1))


class PathTemplate:
    """One path template; :meth:`match` tells whether a path fits it."""

    __slots__ = ("template", "_segments")

    def __init__(self, template: str) -> None:
        self.template = template
        self._segments = [_parts(segment) for segment in template.split("/")]

    def match(self, path: str) -> bool:
        """Whether ``path`` (the path only: no query, no scheme or host) fits the template."""
        segments = path.split("/")
        return len(segments) == len(self._segments) and all(
            _fits(parts, segment) for parts, segment in zip(self._segments, segments))

    def __repr__(self) -> str:
        return "PathTemplate(%r)" % self.template

    def __eq__(self, other: object) -> bool:
        return isinstance(other, PathTemplate) and other.template == self.template

    def __hash__(self) -> int:
        return hash(self.template)
