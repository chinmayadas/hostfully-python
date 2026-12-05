"""
Offline tests for tools/fetch_specs.py: the integrity checks that protect the
vendored specs (and therefore the generated code). No network access.
"""
import importlib.util
import json

import pytest

from . import spec_samples as ss

_spec = importlib.util.spec_from_file_location("fetch_specs", ss.ROOT / "tools" / "fetch_specs.py")
fetch = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(fetch)

API_PAGE = "https://dev.hostfully.com/reference/getthing.md"
GUIDE_PAGE = "https://dev.hostfully.com/reference/getting-started.md"


def page(paths=None, schemas=None) -> str:
    fragment = {"paths": paths or {"/api/v3.9/things": {"get": {"operationId": "getThings", "responses": {}}}},
                "components": {"schemas": schemas or {}}}
    return f"# Get things\n\n# OpenAPI definition\n\n```json\n{json.dumps(fragment)}\n```\n"


def test_merges_pages_and_records_provenance():
    spec, manifest = fetch.merge("3.9", [(API_PAGE, page()), (GUIDE_PAGE, "# Just a guide")], {API_PAGE})
    assert list(spec["paths"]) == ["/api/v3.9/things"]
    assert manifest["pages"] == [{"url": API_PAGE, "sha256": manifest["pages"][0]["sha256"]}]
    assert len(manifest["pages"][0]["sha256"]) == 64


def test_api_page_without_a_definition_is_an_error():
    with pytest.raises(fetch.SpecFetchError, match="has no OpenAPI definition"):
        fetch.merge("3.9", [(API_PAGE, "# Moved somewhere else")], {API_PAGE})


def test_conflicting_operation_definitions_are_an_error():
    other = page(paths={"/api/v3.9/things": {"get": {"operationId": "somethingElse", "responses": {}}}})
    second = "https://dev.hostfully.com/reference/getthing2.md"
    with pytest.raises(fetch.SpecFetchError, match="conflicting definitions for GET /api/v3.9/things"):
        fetch.merge("3.9", [(API_PAGE, page()), (second, other)], {API_PAGE, second})


def test_identical_duplicate_definitions_are_fine():
    second = "https://dev.hostfully.com/reference/getthing2.md"
    spec, _ = fetch.merge("3.9", [(API_PAGE, page()), (second, page())], {API_PAGE, second})
    assert len(spec["paths"]) == 1


def test_unresolved_schema_reference_is_an_error():
    paths = {"/api/v3.9/things": {"get": {"operationId": "getThings", "responses": {"200": {"content": {
        "*/*": {"schema": {"$ref": "#/components/schemas/Missing"}}}}}}}}
    with pytest.raises(fetch.SpecFetchError, match="undefined schema 'Missing'"):
        fetch.merge("3.9", [(API_PAGE, page(paths=paths))], {API_PAGE})


def test_no_operations_is_an_error():
    with pytest.raises(fetch.SpecFetchError, match="no operations"):
        fetch.merge("3.9", [(GUIDE_PAGE, "# Just a guide")], set())


@pytest.mark.parametrize("url", [
    "http://dev.hostfully.com/llms.txt",            # not https
    "https://evil.example/llms.txt",
    "https://dev.hostfully.com.evil.example/x.md",
    "https://user@evil.example/x.md",
])
def test_only_https_dev_hostfully_com_may_be_fetched(url):
    with pytest.raises(fetch.SpecFetchError, match="only https://dev.hostfully.com"):
        fetch._get(url)


def test_redirects_to_other_hosts_are_refused():
    handler = fetch._SameOriginRedirects()
    with pytest.raises(fetch.SpecFetchError):
        handler.redirect_request(None, None, 302, "Found", {}, "https://evil.example/page.md")


def test_oversized_pages_are_refused(monkeypatch):
    class Response:
        def __enter__(self):
            return self

        def __exit__(self, *exc):
            return False

        def read(self, n):
            return b"x" * n

    monkeypatch.setattr(fetch._OPENER, "open", lambda request, timeout: Response())
    with pytest.raises(fetch.SpecFetchError, match="larger than"):
        fetch._get("https://dev.hostfully.com/llms.txt")


def test_api_section_pages_are_identified(monkeypatch):
    index = (
        "## API Reference: Documentation\n- [Guide](https://dev.hostfully.com/reference/getting-started.md)\n"
        "## API Reference: Hostfully API\n- [Get](https://dev.hostfully.com/reference/getthing.md)\n"
        "## Something else\n- [Other](https://dev.hostfully.com/reference/other.md)\n"
    )
    monkeypatch.setattr(fetch, "_get", lambda url: index)
    all_pages, api_pages = fetch.page_urls("3.9")
    assert api_pages == {"https://dev.hostfully.com/reference/getthing.md"}
    assert len(all_pages) == 3


def test_vendored_specs_have_provenance_manifests():
    for version in ss.spec_versions():
        manifest = json.loads((ss.SPEC_DIR / f"hostfully-{version}.sources.json").read_text(encoding="utf-8"))
        assert manifest["version"] == version
        assert manifest["pages"] and all(len(p["sha256"]) == 64 for p in manifest["pages"])
