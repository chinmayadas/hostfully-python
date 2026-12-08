"""
Safety tests for tools/generate.py.

The spec comes from the web, so the generator must never let spec text escape
the string literal it belongs in, and must refuse names that are not plain
Python identifiers instead of emitting them.
"""
import ast
import importlib.util

import pytest

from . import spec_samples as ss

_spec = importlib.util.spec_from_file_location("generate", ss.ROOT / "tools" / "generate.py")
generate = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(generate)

HOSTILE = '""" + __import__("os").system("echo pwned") + """ \\ \' \r \x00 end"'


def spec(paths=None, schemas=None):
    return {
        "paths": paths or {},
        "components": {"schemas": schemas or {"Thing": {"properties": {"name": {"type": "string"}}}}},
    }


def op(tags=None, summary="s", description="d", parameters=None, ref="Thing"):
    return {"tags": tags or ["Things"], "summary": summary, "description": description,
            "operationId": "getThing", "parameters": parameters or [],
            "responses": {"200": {"content": {"*/*": {"schema": {"$ref": f"#/components/schemas/{ref}"}}}}}}


def only_expected_statements(code: str) -> None:
    """Generated modules contain imports, assignments, classes and the final rebuild loop; nothing else."""
    allowed = (ast.Import, ast.ImportFrom, ast.Assign, ast.ClassDef, ast.For, ast.Expr)
    tree = ast.parse(code)
    for node in tree.body:
        assert isinstance(node, allowed), ast.dump(node)[:200]
        if isinstance(node, ast.Expr):  # only the module docstring
            assert isinstance(node.value, ast.Constant) and isinstance(node.value.value, str)
    imported = {a.name for n in tree.body if isinstance(n, (ast.Import, ast.ImportFrom)) for a in n.names}
    assert "os" not in imported
    # Spec text may appear inside string literals, but never as code: no __import__ or .system(...) calls.
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            func = node.func
            assert not (isinstance(func, ast.Name) and func.id in {"__import__", "eval", "exec"})
            assert not (isinstance(func, ast.Attribute) and func.attr == "system")


@pytest.mark.parametrize("text", [
    'plain', 'with "quotes"', 'ends with a quote"', '"""', 'back\\slash', 'trailing backslash \\',
    'carriage\rreturn', 'nul\x00byte', 'tab\tok', 'unicode é ✓', 'multi\nline\n  indented', HOSTILE,
])
def test_docstrings_round_trip_exactly(text):
    source = generate.docstring(text, 8)
    value = ast.literal_eval(source.strip())
    lines = text.split("\n")
    expected = text if len(lines) == 1 else (
        "\n" + "\n".join(("        " + line) if line.strip() else "" for line in lines) + "\n        ")
    assert value == expected


def test_hostile_text_in_tags_descriptions_and_schema_names_stays_inside_literals():
    schemas = {"Thing": {"description": HOSTILE, "properties": {
        "name": {"type": "string", "description": HOSTILE, "enum": [HOSTILE]}}}}
    hostile_spec = spec(
        paths={"/api/v3.9/things/{thingUid}": {"get": op(tags=[HOSTILE], summary=HOSTILE, description=HOSTILE,
                                                        parameters=[{"in": "query", "name": "q",
                                                                     "description": HOSTILE,
                                                                     "schema": {"type": "string"}}])}},
        schemas=schemas)
    for code in (generate.render_models(hostile_spec, "3.9"), generate.render_resources(hostile_spec, "3.9")):
        compile(code, "<generated>", "exec")
        only_expected_statements(code)


def test_schema_name_without_description_is_safe_as_docstring():
    """The docstring falls back to the raw schema name; the class name is sanitized."""
    code = generate.render_models(spec(schemas={'Bad"""Name': {"properties": {}}}), "3.9")
    tree = ast.parse(code)
    only_expected_statements(code)
    cls = next(n for n in tree.body if isinstance(n, ast.ClassDef))
    assert cls.name == "Bad___Name"
    assert ast.get_docstring(cls) == 'Bad"""Name'


@pytest.mark.parametrize("path", [
    "https://evil.example/api/v3.9/things",   # absolute URL
    "//evil.example/api/v3.9/things",         # scheme-relative URL
    "/api/v3.9/../../steal",                  # dot segments
    "/api/v3.9/./things",
    "/api/v3.9//things",                      # empty segment
    "/api/v3.9/things?x=1",                   # query
    "/api/v3.9/things#frag",                  # fragment
    "/api/v3.9/x(y)/{id}",                    # unsafe characters
    "/api/v3.9/things/{not valid}",           # bad parameter name
    "/other/v3.9/things",                     # outside /api/
])
def test_operation_paths_must_be_relative_api_paths(path):
    with pytest.raises(generate.GenerationError, match="not a relative /api/"):
        generate.render_resources(spec(paths={path: {"get": op()}}), "3.9")


@pytest.mark.parametrize("path", ["/api/v3.9/class/{id}", "/api/v3.9/settings/{id}", "/api/v3.9/import/{id}"])
def test_resource_names_that_are_keywords_or_client_attributes_are_rejected(path):
    with pytest.raises(generate.GenerationError):
        generate.render_resources(spec(paths={path: {"get": op()}}), "3.9")


@pytest.mark.parametrize("schema_name", ["class", "None", "Field", "Optional"])
def test_reserved_or_keyword_class_names_are_rejected(schema_name):
    with pytest.raises(generate.GenerationError):
        generate.render_models(spec(schemas={schema_name: {"properties": {}}}), "3.9")


def test_colliding_class_names_are_rejected():
    schemas = {"Thing-One": {"properties": {}}, "Thing_One": {"properties": {}}}
    with pytest.raises(generate.GenerationError, match="both map to class"):
        generate.render_models(spec(schemas=schemas), "3.9")


def test_parameters_mapping_to_the_same_python_name_are_rejected():
    params = [{"in": "query", "name": "updatedSince", "schema": {"type": "string"}},
              {"in": "query", "name": "updated_since", "schema": {"type": "string"}}]
    with pytest.raises(generate.GenerationError, match="same name"):
        generate.render_resources(spec(paths={"/api/v3.9/things": {"get": op(parameters=params)}}), "3.9")


def test_paginated_variant_names_cannot_collide():
    cursor = [{"in": "query", "name": "_cursor", "schema": {"type": "string"}}]
    list_schema = {"Things": {"properties": {"things": {"type": "array", "items": {"$ref": "#/components/schemas/Thing"}}}},
                   "Thing": {"properties": {}}}
    paths = {
        "/api/v3.9/things": {"get": op(parameters=cursor, ref="Things")},   # list + list_all
        "/api/v3.9/things/list-all": {"get": op()},                       # would also be list_all
    }
    with pytest.raises(generate.GenerationError, match="method name clash"):
        generate.render_resources(spec(paths=paths, schemas=list_schema), "3.9")


def test_real_specs_generate_without_errors():
    for version in ss.spec_versions():
        loaded = ss.load_spec(version)
        number = version.lstrip("v")
        for code in (generate.render_models(loaded, number), generate.render_resources(loaded, number)):
            compile(code, version, "exec")
            only_expected_statements(code)


def _pricing_rules_spec(sort_schema):
    params = [{"in": "query", "name": "sort", "required": True, "schema": sort_schema}]
    return spec(paths={"/api/v3.9/property-pricing-rules/{propertyUid}": {"get": op(parameters=params)}})


def test_confirmed_parameter_values_become_a_literal_and_are_documented():
    code = generate.render_resources(_pricing_rules_spec({"type": "string"}), "3.9")
    assert "sort: Union[Literal['NAME', 'TYPE'], str]" in code
    assert "One of NAME, TYPE. Confirmed by Hostfully support" in code


def test_parameter_value_overrides_must_still_be_needed():
    with pytest.raises(generate.GenerationError, match="now lists values"):
        generate.check_param_value_overrides([_pricing_rules_spec({"type": "string", "enum": ["NAME"]})])
    with pytest.raises(generate.GenerationError, match="match no operation"):
        generate.check_param_value_overrides([spec()])
    generate.check_param_value_overrides([_pricing_rules_spec({"type": "string"})])
