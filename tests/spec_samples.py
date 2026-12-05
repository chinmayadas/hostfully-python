"""
Builds sample data from the vendored OpenAPI specs, for the compliance tests.

Everything here reads the spec directly, independently of the generated code,
so the tests check the SDK against the documentation rather than against itself.
"""
import datetime
import json
import re
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, Iterator, List, Optional, Tuple

ROOT = Path(__file__).resolve().parent.parent
SPEC_DIR = ROOT / "spec"
HTTP_METHODS = ("get", "post", "put", "patch", "delete")

# Mirrors tools/generate.py: the spec documents java.util.Locale fields as
# objects, but the API uses locale strings.
JAVA_LOCALE_PROPERTIES = {"language", "iso3Language", "displayLanguage", "unicodeLocaleKeys"}

SAMPLE_DATE = "2025-01-02"
SAMPLE_DATETIME = "2025-01-02T03:04:05Z"


@lru_cache(maxsize=None)
def load_spec(version: str) -> Dict[str, Any]:
    """version: 'v3.3' -> parsed spec/hostfully-v3.3.json."""
    return json.loads((SPEC_DIR / f"hostfully-{version}.json").read_text())


def spec_versions() -> List[str]:
    """Versions with a vendored spec (hostfully-v3.3.json, not the .sources.json manifests)."""
    return sorted(p.stem.replace("hostfully-", "") for p in SPEC_DIR.glob("hostfully-v*.json")
                  if re.fullmatch(r"hostfully-v\d+\.\d+\.json", p.name))


def operations(version: str) -> Iterator[Tuple[str, str, Dict[str, Any]]]:
    """Yields (HTTP method, path, operation) for every operation in a version's spec."""
    spec = load_spec(version)
    for path in sorted(spec["paths"]):
        for method in HTTP_METHODS:
            if method in spec["paths"][path]:
                yield method.upper(), path, spec["paths"][path][method]


def schema(version: str, ref_or_schema: Dict[str, Any]) -> Dict[str, Any]:
    if "$ref" in ref_or_schema:
        return load_spec(version)["components"]["schemas"][ref_or_schema["$ref"].rsplit("/", 1)[-1]]
    return ref_or_schema


def ref_name(node: Dict[str, Any]) -> Optional[str]:
    return node["$ref"].rsplit("/", 1)[-1] if "$ref" in node else None


def scalar_sample(node: Dict[str, Any]) -> Any:
    if "enum" in node:
        return node["enum"][0]
    t = node.get("type")
    if t == "string":
        return {"date": SAMPLE_DATE, "date-time": SAMPLE_DATETIME}.get(node.get("format"), "s")
    if t == "integer":
        return 7
    if t == "number":
        return 1.5
    if t == "boolean":
        return True
    return "s"


def sample(version: str, node: Dict[str, Any], *, required_only: bool = False, depth: int = 0) -> Any:
    """
    A JSON value matching `node`. With `required_only`, objects only get their
    required properties (a minimal valid request body); otherwise every property.
    """
    if "$ref" in node:
        return sample(version, schema(version, node), required_only=required_only, depth=depth)
    if JAVA_LOCALE_PROPERTIES <= set(node.get("properties") or {}):
        return "en_US"  # documented as a java.util.Locale object, sent by the API as a string
    t = node.get("type")
    if t == "array":
        return [sample(version, node.get("items", {}), required_only=required_only, depth=depth + 1)]
    if t == "object" or "properties" in node or "additionalProperties" in node:
        if depth > 3:
            return {}
        props = node.get("properties") or {}
        if not props:
            extra = node.get("additionalProperties")
            if isinstance(extra, dict) and extra:
                return {"key": sample(version, extra, required_only=required_only, depth=depth + 1)}
            return {}
        names = node.get("required", []) if required_only else list(props)
        return {name: sample(version, props[name], required_only=required_only, depth=depth + 1)
                for name in names if name in props}
    return scalar_sample(node)


def query_sample(node: Dict[str, Any]) -> Tuple[Any, List[str]]:
    """Returns (Python value to pass, the query string values the API must receive)."""
    if node.get("type") == "array":
        item = node.get("items", {})
        values = [scalar_sample(item)] if "enum" in item or item.get("type", "string") != "string" else ["a", "b"]
        return [_python_scalar(item, v) for v in values], [_wire(item, v) for v in values]
    value = scalar_sample(node)
    return _python_scalar(node, value), [_wire(node, value)]


def _python_scalar(node: Dict[str, Any], value: Any) -> Any:
    fmt = node.get("format")
    if fmt == "date":
        return datetime.date(2025, 1, 2)
    if fmt == "date-time":
        return datetime.datetime(2025, 1, 2, 3, 4, 5, tzinfo=datetime.timezone.utc)
    return value


def _wire(node: Dict[str, Any], value: Any) -> str:
    if isinstance(value, bool):
        return "true" if value else "false"
    if node.get("format") == "date-time":
        return "2025-01-02T03:04:05+00:00"
    return str(value)


def success_response(op: Dict[str, Any]) -> Tuple[int, Optional[Dict[str, Any]]]:
    """(status code, response schema or None) of an operation's documented success response."""
    responses = op.get("responses", {})
    for code in ("200", "201", "202", "204"):
        if code in responses:
            content = responses[code].get("content")
            if not content:
                return int(code), None
            return int(code), next(iter(content.values())).get("schema", {})
    return 200, None


def path_param_names(path: str) -> List[str]:
    return re.findall(r"\{([^}]+)\}", path)
