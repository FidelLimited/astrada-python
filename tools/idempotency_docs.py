"""Writes what the docs say about the ``Idempotency-Key`` header from the operations that declare it
(astrada/_idempotent_routes.py, the table astrada/_idempotency.py sends keys by). Run by
scripts/generate.sh after scripts/idempotent_routes.py and scripts/namespace_table.py:

    python3 tools/idempotency_docs.py

While no operation declares the header, each spot below keeps its "No operation in this release's
API definition takes the ``Idempotency-Key`` header yet" text, byte for byte, and the README says
nothing about idempotency. Once some do, each spot says instead which methods take the header, how
the SDK sets the key and what a repeated request gets (``status_text``: the methods as a list, so
no paragraph grows with their number), the POST and PATCH row of the README's "Retries and
timeouts" table names them as the exception (``rewrite_rule``), and the README gains an
"Idempotency keys" section before "Operations that need banking:admin".

The spots are in hand-written astrada/_idempotency.py and in astrada/exceptions.py (generated from
openapi-generator/templates/exceptions.mustache, which keeps the not-yet text). Each spot is found
by the text before it and after it, so a rerun replaces either form; a spot that cannot be found
fails the build. test/test_doc_examples.py checks the result against the same table.

The method names come from test/standin/openapi-*.json, which scripts/generate.sh writes from the
same bundle just before it runs this script, so they match the generated astrada/api sources.
Problems raise IdempotencyDocsError; only the command line turns one into an exit.

Reads sources only (no import of the package), so it runs without the package's dependencies. It is
in tools/, not scripts/, because the exported tests load it and the public export has no scripts/.
"""

import ast
import json
import re
import sys
import textwrap
from pathlib import Path
from typing import Dict, List, NamedTuple, Pattern, Tuple

ROOT = Path(__file__).resolve().parent.parent

NOT_YET = "No operation in this release's API definition takes the ``Idempotency-Key`` header yet"
README_HEADING = "## Idempotency keys"
README_BEFORE = "## Operations that need banking:admin"
# The README's rule on POST and PATCH: the second cell of the "A `POST` or `PATCH`" row of the retry
# table in "Retries and timeouts", while none takes the header and once some do.
README_RULE_ROW = ("| A `POST` or `PATCH` that reached the API, whether it got an answer or timed out waiting"
                   " for one | ")
README_RULE_NONE = "no: it is never sent again"
README_RULE_DECLARED = (README_RULE_NONE + ", except the creates listed under"
                        " [Idempotency keys](#idempotency-keys), which are retried like a `GET`, under"
                        " the same key")


class IdempotencyDocsError(Exception):
    """The README or a docstring is not in a form this script can rewrite."""


class Spot(NamedTuple):
    """One docstring that states whether the header is taken. ``none`` is the exact text between
    ``lead`` and ``end`` while no operation declares the header."""

    name: str
    file: str
    lead: str
    none: str
    end: str
    indent: str


SPOTS = [
    Spot("astrada._idempotency", "astrada/_idempotency.py",
         "A create whose operation does not\ndeclare the header is never sent twice.",
         "\n\n" + NOT_YET + ", so no create\ngets a key or is retried, and ``idempotency_key=`` only"
         " adds the header.\n",
         '"""\n\nimport contextlib', ""),
    Spot("CapturedResponse.idempotent_replayed", "astrada/_idempotency.py",
         "key, not by this one.",
         " No operation in this release's API definition takes the\n        ``Idempotency-Key``"
         " header yet, so it is False in this release.",
         '"""\n        return (self.header(REPLAYED_HEADER)', "        "),
    Spot("capture_response", "astrada/_idempotency.py",
         "``response.idempotent_replayed`` is for idempotency keys.",
         " No operation in this release's API\n    definition takes the ``Idempotency-Key`` header"
         " yet.\n    ",
         '"""\n    captured = CapturedResponse()', "    "),
    Spot("IdempotencyKeyInFlightError", "astrada/exceptions.py",
         "is raised only when the retries run out.",
         " No operation in this release's API definition takes the\n    ``Idempotency-Key`` header"
         " yet, so it is not raised in this release.",
         '"""\n\n    CODE = "IDEMPOTENCY_KEY_IN_FLIGHT"', "    "),
    Spot("IdempotencyKeyReusedError", "astrada/exceptions.py",
         "Never retried: send the new body with a new key.",
         " No operation in this\n    release's API definition takes the ``Idempotency-Key`` header"
         " yet, so it is not raised in this\n    release.",
         '"""\n\n    CODE = "IDEMPOTENCY_KEY_REUSED"', "    "),
]


def _snake(name: str) -> str:
    return re.sub(r"(?<!^)(?=[A-Z])", "_", name).lower()


def _routes() -> Dict[str, List[Tuple[str, Pattern[str]]]]:
    namespace: Dict[str, object] = {}
    exec(compile((ROOT / "astrada" / "_idempotent_routes.py").read_text(encoding="utf-8"),
                 "_idempotent_routes.py", "exec"), namespace)
    return namespace["IDEMPOTENT_ROUTES"]  # type: ignore[return-value]


def _methods() -> List[Tuple[str, str, str, str]]:
    """Every namespace method of astrada/resources.py that calls an operation:
    (``client.<namespace>.<method>``, package, HTTP method, path)."""
    ops: Dict[str, Dict[str, Tuple[str, str]]] = {}
    for package, name in (("astrada", "openapi-main.json"), ("astrada.banking", "openapi-banking.json")):
        document = json.loads((ROOT / "test" / "standin" / name).read_text(encoding="utf-8"))
        ops[package] = {_snake(op["operationId"]): (method.upper(), path)
                        for path, item in document["paths"].items()
                        for method, op in item.items() if isinstance(op, dict) and "operationId" in op}
    tree = ast.parse((ROOT / "astrada" / "resources.py").read_text(encoding="utf-8"))
    classes = {node.name: node for node in tree.body if isinstance(node, ast.ClassDef)}
    out = []
    for node in tree.body:
        if not isinstance(node, ast.AnnAssign):
            continue
        package = {"NAMESPACES": "astrada", "BANKING_NAMESPACES": "astrada.banking"}.get(
            getattr(node.target, "id", ""))
        if package is None:
            continue
        for key, value in zip(node.value.keys, node.value.values):  # type: ignore[union-attr]
            for method in classes[value.elts[0].id].body:  # type: ignore[union-attr]
                if not isinstance(method, ast.FunctionDef) or method.name.startswith("_"):
                    continue
                called = [n.func.attr for n in ast.walk(method) if isinstance(n, ast.Call)
                          and isinstance(n.func, ast.Attribute)
                          and isinstance(n.func.value, ast.Attribute) and n.func.value.attr == "_api"]
                # Each layer method calls exactly one generated operation (retries call it again).
                if len(set(called)) > 1:
                    where = "%s.%s" % (value.elts[0].id, method.name)  # type: ignore[union-attr]
                    raise IdempotencyDocsError("idempotency_docs: %s calls more than one operation: %s"
                                               % (where, sorted(set(called))))
                if called and called[0] in ops[package]:
                    http, path = ops[package][called[0]]
                    out.append(("client.%s.%s" % (key.value, method.name), package, http, path))  # type: ignore[union-attr]
    return out


def declared_methods() -> List[str]:
    """The client methods whose operation declares the header, sorted. A declared route with no
    client method is named by its HTTP request (and test/test_doc_examples.py fails on it)."""
    methods = _methods()
    names = []
    for package, routes in _routes().items():
        for verb, regex in routes:
            found = [name for name, pkg, http, path in methods if pkg == package and http == verb
                     and regex.match(re.sub(r"\{[^/]+\}", "x", path).lower())]
            names.extend(found or ["%s %s" % (verb, regex.pattern)])
    return sorted(set(names))


def status_text(methods: List[str], code: str = "``") -> str:
    """What the docs say once some operation declares the header: a lead sentence, the methods as a
    list (one per line, so the text stays short however many there are) and a short paragraph,
    separated by blank lines and not wrapped."""
    def c(text: str) -> str:
        return code + text + code
    return "\n\n".join([
        "These operations take the %s header:" % c("Idempotency-Key"),
        "\n".join("- " + c(m) for m in methods),
        "The SDK sends a new random key on each call to one of them and the same key on every retry"
        " of that call; pass %s to send your own. For 24 hours, a request repeated with the same key"
        " gets the first request's status and body, with the %s header."
        % (c("idempotency_key="), c("Idempotent-Replayed: true"))])


def _fill(text: str, indent: str = "") -> str:
    """Each blank-line separated block of ``text`` wrapped at 100 columns with ``indent``; a list
    block keeps one item per line."""
    blocks = []
    for block in text.split("\n\n"):
        if block.startswith("- "):
            blocks.append("\n".join(indent + line for line in block.split("\n")))
        else:
            blocks.append(textwrap.fill(block, 100, initial_indent=indent, subsequent_indent=indent,
                                        break_on_hyphens=False, break_long_words=False))
    return "\n\n".join(blocks)


def readme_section(methods: List[str]) -> str:
    return "\n".join([
        README_HEADING, "",
        _fill(status_text(methods, "`") + "\n\nA `409` with code `IDEMPOTENCY_KEY_IN_FLIGHT` (the"
              " first request with that key is still running) is retried too, under the same key."
              " The same key with a different body raises `IdempotencyKeyReusedError` (a `422` with"
              " code `IDEMPOTENCY_KEY_REUSED`), which is never retried."
              " `response.idempotent_replayed` inside `astrada.capture_response()` tells a replay"
              " apart."),
        "", ""])


def rewrite_rule(text: str, methods: List[str]) -> str:
    """The README with the POST and PATCH row of the retry table in "Retries and timeouts" written
    for these methods. The row is one table line, so it is not wrapped; every other line is kept."""
    lines = text.split("\n")
    rows = [i for i, line in enumerate(lines) if line.startswith(README_RULE_ROW)]
    if len(rows) != 1:
        raise IdempotencyDocsError("idempotency_docs: README.md has %d retry table rows starting %r,"
                                   " expected 1" % (len(rows), README_RULE_ROW))
    cell = lines[rows[0]][len(README_RULE_ROW):]
    cell = cell[:-2] if cell.endswith(" |") else cell
    if cell not in (README_RULE_NONE, README_RULE_DECLARED):
        raise IdempotencyDocsError("idempotency_docs: README.md \"Retries and timeouts\" no longer has"
                                   " the POST and PATCH rule of tools/idempotency_docs.py; update both"
                                   " together")
    lines[rows[0]] = README_RULE_ROW + (README_RULE_DECLARED if methods else README_RULE_NONE) + " |"
    return "\n".join(lines)


def rewrite_readme(text: str, methods: List[str]) -> str:
    """The README with the POST and PATCH rule and the "Idempotency keys" section written for these
    methods: the section is removed wherever it is (also as the last section) and, if any method
    takes the header, put back before "Operations that need banking:admin"."""
    text = rewrite_rule(text, methods)
    text = re.sub(re.escape(README_HEADING) + r"\n.*?(?=^## |\Z)", "", text, flags=re.S | re.M)
    if methods:
        if text.count(README_BEFORE + "\n") != 1:
            raise IdempotencyDocsError("idempotency_docs: README.md has no %r section" % README_BEFORE)
        text = text.replace(README_BEFORE + "\n", readme_section(methods) + README_BEFORE + "\n")
    return text


def spot_text(spot: Spot, methods: List[str]) -> str:
    """The text between ``spot.lead`` and ``spot.end`` for these methods."""
    if not methods:
        return spot.none
    return "\n\n" + _fill(status_text(methods), spot.indent) + "\n" + spot.indent


def write() -> List[str]:
    methods = declared_methods()
    texts: Dict[str, str] = {}
    for spot in SPOTS:
        text = texts.get(spot.file) or (ROOT / spot.file).read_text(encoding="utf-8")
        pattern = re.compile(re.escape(spot.lead) + "(.*?)" + re.escape(spot.end), re.S)
        if len(pattern.findall(text)) != 1:
            raise IdempotencyDocsError("idempotency_docs: %s: cannot find the %s docstring"
                                       % (spot.file, spot.name))
        texts[spot.file] = pattern.sub(lambda _: spot.lead + spot_text(spot, methods) + spot.end, text)
    for name, text in texts.items():
        (ROOT / name).write_text(text, encoding="utf-8")
    readme = ROOT / "README.md"
    text = rewrite_readme(readme.read_text(encoding="utf-8"), methods)
    readme.write_text(text, encoding="utf-8")
    return methods


def main() -> None:
    """The command line: write, and turn an IdempotencyDocsError into an exit with its message."""
    try:
        found = write()
    except IdempotencyDocsError as error:
        sys.exit(str(error))
    print("idempotency-docs: %d methods take Idempotency-Key" % len(found))


if __name__ == "__main__":
    main()
