"""The reference samples in examples/reference: one program per API operation, named after its
operationId in snake case (CreateSubaccount is create_subaccount.py). The part between
``# region sample`` and ``# endregion sample`` is what docs.astrada.co's API reference shows as the
operation's "Python SDK" sample; api-spec reads it from the public tag.

Each file runs here against the SDK's own mock (astrada.testing.MockAstrada) and must make exactly
its own operation's call. The coverage tests keep one file per operation the client exposes:
every operation of the card, Banking and sandbox API definitions (the docs reference lists the
sandbox-only ones too), less those in ALLOWLIST, each with its reason.
"""

import ast
import contextlib
import io
import json
import re
import runpy
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Set

import pytest

import astrada
from astrada.client import Sandbox
from astrada.testing import MockAstrada

ROOT = Path(__file__).resolve().parent.parent
REFERENCE = ROOT / "examples" / "reference"
STANDIN = Path(__file__).resolve().parent / "standin"
FILES = sorted(REFERENCE.glob("*.py"))

# Operations in the definitions that the client does not expose, so they get no file:
# {"snake_case_operation_id": "why"}. Empty: the client exposes every operation.
ALLOWLIST: Dict[str, str] = {}

# Published sandbox test cards (docs.astrada.co); any other card number is refused. Add one here
# only from the published list.
TEST_CARDS = {"4242424242424242"}


# Where the UUID version and variant digits sit once the hyphens are removed.
VERSION_POS = 12
VARIANT_POS = 16

# A UUID in any letter case; is_sample_uuid lowercases what it reads.
UUID_PATTERN = re.compile(
    r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}", re.IGNORECASE
)


def is_sample_uuid(value: str) -> bool:
    """An obviously made-up id: apart from the version and variant digits, one or two
    repeated characters (11111111-1111-4111-8111-111111111111, 12121212-...), as in the
    TypeScript, Java and PHP samples."""
    hexdigits = value.lower().replace("-", "")
    rest = (
        hexdigits[:VERSION_POS]
        + hexdigits[VERSION_POS + 1:VARIANT_POS]
        + hexdigits[VARIANT_POS + 1:]
    )
    return hexdigits[VERSION_POS] == "4" and hexdigits[VARIANT_POS] == "8" and len(set(rest)) <= 2


@pytest.mark.parametrize("value, expected", [
    ("11111111-1111-4111-8111-111111111111", True),
    ("12121212-1212-4212-8212-121212121212", True),
    ("AAAAAAAA-AAAA-4AAA-8AAA-AAAAAAAAAAAA", True),
    ("3f2b8c1e-9d4a-4e7b-a5c6-0b1d2e3f4a5b", False),
    ("3F2B8C1E-9D4A-4E7B-A5C6-0B1D2E3F4A5B", False),
    ("11111111-1111-1111-8111-111111111111", False),
    ("12312312-3123-4123-8123-123123123123", False),
])
def test_is_sample_uuid(value: str, expected: bool) -> None:
    assert is_sample_uuid(value) is expected


def test_uuid_pattern_finds_uppercase_ids() -> None:
    assert UUID_PATTERN.findall("id = '3F2B8C1E-9D4A-4E7B-A5C6-0B1D2E3F4A5B'") == [
        "3F2B8C1E-9D4A-4E7B-A5C6-0B1D2E3F4A5B"]


def snake(name: str) -> str:
    return re.sub(r"(?<!^)(?=[A-Z])", "_", name).lower()


def operations() -> Dict[str, str]:
    """Every operation in the three definitions: snake case operationId -> the definition."""
    found: Dict[str, str] = {}
    for name in ("main", "banking", "sandbox"):
        document = json.loads((STANDIN / ("openapi-%s.json" % name)).read_text(encoding="utf-8"))
        for item in document["paths"].values():
            for op in item.values():
                if isinstance(op, dict) and "operationId" in op:
                    found[snake(op["operationId"])] = name
    return found


def exposed() -> Set[str]:
    """The operations a client method calls: the namespace methods of astrada/resources.py (the
    generated method each one calls, read the same way the namespace table is built) and the
    sandbox methods of astrada.client.Sandbox."""
    tree = ast.parse((ROOT / "astrada" / "resources.py").read_text(encoding="utf-8"))
    classes = {node.name: node for node in tree.body if isinstance(node, ast.ClassDef)}
    names: Set[str] = set()
    for node in tree.body:
        if isinstance(node, ast.AnnAssign) and getattr(node.target, "id", "") in ("NAMESPACES", "BANKING_NAMESPACES"):
            assert isinstance(node.value, ast.Dict)
            for value in node.value.values:
                assert isinstance(value, ast.Tuple) and isinstance(value.elts[0], ast.Name)
                for method in classes[value.elts[0].id].body:
                    if isinstance(method, ast.FunctionDef) and not method.name.startswith("_"):
                        names.update(
                            n.func.attr for n in ast.walk(method) if isinstance(n, ast.Call)
                            and isinstance(n.func, ast.Attribute) and isinstance(n.func.value, ast.Attribute)
                            and n.func.value.attr == "_api")
    sandbox = {name for name, value in operations().items() if value == "sandbox"}
    names.update(name for name in sandbox if callable(vars(Sandbox).get(name)))
    return names


def region(text: str) -> str:
    start = text.index("# region sample\n") + len("# region sample\n")
    return text[start:text.index("# endregion sample")]


# ---------------------------------------------------------------------------------------------
# Coverage


def test_every_exposed_operation_has_exactly_one_file() -> None:
    stems = [path.stem for path in FILES]
    assert len(stems) == len(set(stems))
    assert set(stems) == exposed() - set(ALLOWLIST), "an exposed operation without a file, or the reverse"


def test_every_file_names_a_real_operation() -> None:
    unknown = sorted(path.name for path in FILES if path.stem not in operations())
    assert unknown == [], "files named after no operation in the definitions"


def test_the_allowlist_holds_only_unexposed_operations_with_reasons() -> None:
    known, reachable = operations(), exposed()
    for name, reason in ALLOWLIST.items():
        assert name in known, name + " is not an operation"
        assert name not in reachable, name + " is exposed, so it needs a file instead"
        assert reason.strip(), name + " needs a reason"
    # Every operation is either exposed or listed with a reason.
    assert set(known) == reachable | set(ALLOWLIST)


def test_every_operation_of_the_mock_is_covered() -> None:
    # MockAstrada answers every operation by the same names, so a new one shows up here too.
    mocked = {route.operation for route in MockAstrada().routes}
    assert mocked == set(operations())


# ---------------------------------------------------------------------------------------------
# Each file runs against the mock


@pytest.mark.parametrize("path", FILES, ids=[path.stem for path in FILES])
def test_sample_makes_its_own_call_against_the_mock(path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    for name in ("ASTRADA_ACCOUNT_ID", "ASTRADA_CLIENT_ID", "ASTRADA_CLIENT_SECRET"):
        monkeypatch.setenv(name, "reference-" + name.lower())
    real = astrada.Astrada
    mocks: List[MockAstrada] = []

    def client(*args: Any, **kwargs: Any) -> astrada.Astrada:
        assert kwargs.get("environment") == "sandbox"
        mock = MockAstrada(real(*args, retries=0, **kwargs))
        mocks.append(mock)
        return mock.client

    monkeypatch.setattr(astrada, "Astrada", client)
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        runpy.run_path(str(path), run_name="__main__")
    assert len(mocks) == 1, "one client"
    assert [call.operation for call in mocks[0].calls] == [path.stem]
    assert out.getvalue().strip(), "prints a field of the answer"
    mocks[0].client.close()


# ---------------------------------------------------------------------------------------------
# The shape and the content rules


@pytest.mark.parametrize("path", FILES, ids=[path.stem for path in FILES])
def test_sample_shape(path: Path) -> None:
    text = path.read_text(encoding="utf-8")
    assert text.count("# region sample\n") == 1 and text.count("# endregion sample") == 1
    assert text.index("# region sample") < text.index("# endregion sample")
    assert text.rstrip().endswith("# endregion sample"), "nothing after the region"
    shown = region(text)
    assert shown.startswith("import astrada\n\nclient = astrada.Astrada(environment=\"sandbox\")")
    tree = ast.parse(text)
    assert not [n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.ClassDef, ast.Lambda))]
    # Everything outside the region is the docstring.
    assert ast.get_docstring(tree) and isinstance(tree.body[0], ast.Expr)
    assert text.index('"""', 3) < text.index("# region sample")
    assert shown.count("print(") == 1, "one print"
    assert "Request: " in text.split("# region sample")[0]


@pytest.mark.parametrize("path", FILES, ids=[path.stem for path in FILES])
def test_sample_content_rules(path: Path) -> None:
    text = path.read_text(encoding="utf-8")
    assert "—" not in text and "–" not in text, "no em or en dashes"
    imports = [alias.name for n in ast.walk(ast.parse(text)) if isinstance(n, (ast.Import, ast.ImportFrom))
               for alias in getattr(n, "names", [])]
    modules = [n.module for n in ast.walk(ast.parse(text)) if isinstance(n, ast.ImportFrom)]
    assert "re" not in imports and "re" not in modules and "regex" not in imports, "no regular expressions"
    for uuid in UUID_PATTERN.findall(text):
        assert is_sample_uuid(uuid), "not an obviously sample id: " + uuid
    for number in re.findall(r"(?<![0-9])[0-9][0-9 ]{11,22}[0-9](?![0-9])", text):
        digits = number.replace(" ", "")
        if 13 <= len(digits) <= 19:
            assert digits in TEST_CARDS, "a card number that is not a published test card"
    lowered = text.lower()
    for secret_like in ("whsec_", "client_secret=", "access_token=", "bearer "):
        assert secret_like not in lowered, "no secrets: " + secret_like


def test_reference_samples_pass_mypy_strict() -> None:
    with tempfile.TemporaryDirectory() as work:
        config = Path(work) / "mypy.ini"
        config.write_text("[mypy]\nstrict = True\nplugins = pydantic.mypy\n"
                          "[mypy-astrada.*]\nfollow_imports = silent\n")
        result = subprocess.run(
            [sys.executable, "-m", "mypy", "--config-file", str(config), "--no-incremental",
             "--cache-dir", str(Path(work) / "cache"), *[str(p) for p in FILES]],
            cwd=ROOT, text=True, capture_output=True)
    assert result.returncode == 0, result.stdout + result.stderr
