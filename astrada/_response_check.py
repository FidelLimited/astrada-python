# coding: utf-8
"""Names the field of a response that this SDK's models could not read. Hand-written; not generated.

The generated models read nested objects with their own ``from_dict``, so a pydantic error raised
deep in a response only names the field inside the innermost model (``href``, not
``_links.self.href``). When reading a response fails, :func:`locate` reads it again from the top,
one field at a time, to find the full path. It runs only after a failure, inside the same
``astrada._lenient`` context as the first read, so it fails the same way.
"""

import types
from typing import Any, Dict, List, Optional, Tuple, Union, get_args, get_origin

from pydantic import BaseModel, ValidationError

Path = List[Union[str, int]]


def render(path: Path) -> str:
    """``["_embedded", "cards", 0, "id"]`` as ``_embedded.cards[0].id``."""
    text = ""
    for part in path:
        if isinstance(part, int):
            text += "[%d]" % part
        else:
            text += ("." if text else "") + str(part)
    return text


def _shape(annotation: Any) -> Tuple[Optional[str], Optional[type]]:
    """("one", Model), ("list", Model) or ("dict", Model) for a field that holds models."""
    origin = get_origin(annotation)
    if origin is Union or origin is getattr(types, "UnionType", None):
        args = [a for a in get_args(annotation) if a is not type(None)]
        return _shape(args[0]) if len(args) == 1 else (None, None)
    if origin in (list, List):
        kind, model = _shape((get_args(annotation) or (None,))[0])
        return ("list", model) if kind == "one" else (None, None)
    if origin in (dict, Dict):
        key_value = get_args(annotation)
        kind, model = _shape(key_value[1] if len(key_value) == 2 else None)
        return ("dict", model) if kind == "one" else (None, None)
    if isinstance(annotation, type) and issubclass(annotation, BaseModel):
        return "one", annotation
    return None, None


def _read(model: type, data: Any) -> Optional[Exception]:
    try:
        model.from_dict(data)  # type: ignore[attr-defined]
    except Exception as e:  # noqa: BLE001 - any failure to read is what is being located
        return e
    return None


def _locate_model(model: type, data: Any, path: Path) -> Optional[Tuple[Path, str]]:
    error = _read(model, data)
    if error is None:
        return None
    if isinstance(data, dict):
        for name, field in getattr(model, "model_fields", {}).items():
            key = field.alias or name
            value = data.get(key)
            if value is None:
                continue
            kind, sub = _shape(field.annotation)
            found = None
            if kind == "one":
                found = _locate_model(sub, value, path + [key])  # type: ignore[arg-type]
            elif kind == "list" and isinstance(value, list):
                for index, item in enumerate(value):
                    found = _locate_model(sub, item, path + [key, index])  # type: ignore[arg-type]
                    if found:
                        break
            elif kind == "dict" and isinstance(value, dict):
                for item_key, item in value.items():
                    found = _locate_model(sub, item, path + [key, item_key])  # type: ignore[arg-type]
                    if found:
                        break
            if found:
                return found
    return _at(path, error)


_UNION_TAGS = {"float", "int", "str", "bool", "bytes", "list", "dict", "none", "decimal", "date",
               "datetime", "uuid", "time"}


def _is_union_tag(part: Any) -> bool:
    """pydantic names the member of a union that failed (``float``, ``function-after[...]``) in the
    location; it is not a field of the body."""
    return isinstance(part, str) and (part in _UNION_TAGS or "[" in part)


def _at(path: Path, error: Exception) -> Tuple[Path, str]:
    """The failure is at this level: its own location, if pydantic gave one, and its message."""
    if isinstance(error, ValidationError):
        problems = error.errors(include_url=False)
        if problems:
            first = problems[0]
            loc = [part for part in first.get("loc", ()) if not _is_union_tag(part)]
            return path + loc, str(first.get("msg", error))
    return path, str(error)


def locate(data: Any, response_type: str, models: Any, error: Exception) -> Tuple[str, str]:
    """``(field path, problem)`` for ``error``, raised reading ``data`` as ``response_type``.

    ``models`` is the package's models module. The path is empty when the failure is the whole
    body (not JSON, say) or the type is not one of the models.
    """
    try:
        found = _locate_type(data, response_type, models)
    except Exception:  # noqa: BLE001 - naming the field must never hide the error itself
        found = None
    if found is None:
        found = _at([], error)
    path, problem = found
    return render(path), problem


def _locate_type(data: Any, response_type: str, models: Any) -> Optional[Tuple[Path, str]]:
    if response_type.startswith("List[") and isinstance(data, list):
        inner = response_type[len("List["):-1]
        for index, item in enumerate(data):
            found = _locate_type(item, inner, models)
            if found:
                found[0].insert(0, index)
                return found
        return None
    if response_type.startswith("Dict[") and isinstance(data, dict):
        inner = response_type.split(", ", 1)[1][:-1]
        for key, item in data.items():
            found = _locate_type(item, inner, models)
            if found:
                found[0].insert(0, key)
                return found
        return None
    model = getattr(models, response_type, None)
    if isinstance(model, type) and hasattr(model, "from_dict"):
        return _locate_model(model, data, [])
    return None
