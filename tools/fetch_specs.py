"""
Download the Hostfully OpenAPI definitions from https://dev.hostfully.com.

Hostfully publishes its API reference on ReadMe. Every endpoint page has a
Markdown twin (``<page>.md``) that embeds the OpenAPI definition for that one
operation. This script reads each version's ``llms.txt`` index, downloads every
endpoint page, and merges the per-operation fragments into one OpenAPI file per
version under ``spec/``.

Integrity rules (the specs drive the generated code):

* Only HTTPS requests to dev.hostfully.com are made, redirects included, and
  each download is capped in size.
* Every page listed under the API reference must contain an OpenAPI definition,
  two pages may not define the same operation or schema differently, and every
  ``$ref`` must resolve.
* All requested versions are fetched and checked before any file is replaced.
* ``spec/hostfully-v<version>.sources.json`` records each page's URL and the
  SHA-256 of the definition taken from it, so changes can be traced.

Usage:
    python tools/fetch_specs.py                # all versions in VERSIONS
    python tools/fetch_specs.py 3.3            # a single version

The output is deterministic (sorted keys), so a re-run only produces a diff
when Hostfully changes its documentation.
"""
import hashlib
import json
import re
import sys
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any, Dict, List, Tuple

DOCS = "https://dev.hostfully.com"
ALLOWED_ORIGIN = ("https", "dev.hostfully.com")
VERSIONS = ["3.0", "3.1", "3.2", "3.3"]
SPEC_DIR = Path(__file__).resolve().parent.parent / "spec"
USER_AGENT = "hostfully-python-spec-fetcher"
MAX_PAGE_BYTES = 5_000_000
OPENAPI_BLOCK = re.compile(r"# OpenAPI definition\s*```json\n(.*?)\n```", re.S)
PAGE_LINK = re.compile(r"\((https://dev\.hostfully\.com/[^)]*reference/[^)]*\.md)\)")
API_SECTION = "## API Reference: Hostfully API"


class SpecFetchError(Exception):
    """The documentation could not be fetched or failed an integrity check."""


def _check_origin(url: str) -> None:
    parts = urllib.parse.urlsplit(url)
    if (parts.scheme, parts.hostname) != ALLOWED_ORIGIN:
        raise SpecFetchError(f"refusing to fetch {url}: only https://dev.hostfully.com is allowed")


class _SameOriginRedirects(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        _check_origin(newurl)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


_OPENER = urllib.request.build_opener(_SameOriginRedirects())


def _get(url: str) -> str:
    _check_origin(url)
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with _OPENER.open(request, timeout=60) as response:
        body = response.read(MAX_PAGE_BYTES + 1)
    if len(body) > MAX_PAGE_BYTES:
        raise SpecFetchError(f"{url} is larger than {MAX_PAGE_BYTES} bytes")
    return body.decode("utf-8")


def page_urls(version: str) -> Tuple[List[str], set]:
    """(all reference pages, the subset listed under the API reference) for a version."""
    index = _get(f"{DOCS}/v{version}/llms.txt")
    all_pages = sorted(set(PAGE_LINK.findall(index)))
    api_pages = set()
    if API_SECTION in index:
        section = index.split(API_SECTION, 1)[1].split("\n## ", 1)[0]
        api_pages = set(PAGE_LINK.findall(section))
    return all_pages, api_pages


def _check_refs(spec: Dict[str, Any], version: str) -> None:
    names = set(spec["components"]["schemas"])
    for ref in re.findall(r'"\$ref": "#/components/schemas/([^"]+)"', json.dumps(spec)):
        if ref not in names:
            raise SpecFetchError(f"v{version}: $ref to undefined schema {ref!r}")


def merge(version: str, pages: List[Tuple[str, str]], api_pages: set) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    """Merges per-page fragments into one spec; returns (spec, provenance manifest)."""
    spec: Dict[str, Any] = {
        "openapi": "3.0.1",
        "info": {"title": "Hostfully API", "version": f"v{version}"},
        "externalDocs": {"url": f"{DOCS}/v{version}/reference"},
        "servers": [],
        "paths": {},
        "components": {"schemas": {}, "securitySchemes": {}},
    }
    sources = []
    for url, page in pages:
        match = OPENAPI_BLOCK.search(page)
        if not match:
            if url in api_pages:
                raise SpecFetchError(f"v{version}: API reference page has no OpenAPI definition: {url}")
            continue  # a guide page, not an endpoint
        sources.append({"url": url, "sha256": hashlib.sha256(match.group(1).encode("utf-8")).hexdigest()})
        fragment = json.loads(match.group(1))
        spec["servers"] = fragment.get("servers", spec["servers"])
        if "license" in fragment.get("info", {}):
            spec["info"]["license"] = fragment["info"]["license"]
        for path, operations in fragment.get("paths", {}).items():
            existing_ops = spec["paths"].setdefault(path, {})
            for method, operation in operations.items():
                if method in existing_ops and existing_ops[method] != operation:
                    raise SpecFetchError(f"v{version}: conflicting definitions for {method.upper()} {path} ({url})")
                existing_ops[method] = operation
        components = fragment.get("components", {})
        for kind in ("schemas", "securitySchemes"):
            for name, schema in components.get(kind, {}).items():
                existing = spec["components"][kind].get(name)
                if existing is not None and existing != schema:
                    raise SpecFetchError(f"v{version}: conflicting definitions for {kind}/{name} ({url})")
                spec["components"][kind][name] = schema
    if not spec["paths"]:
        raise SpecFetchError(f"v{version}: no operations found")
    _check_refs(spec, version)
    manifest = {"version": f"v{version}", "index": f"{DOCS}/v{version}/llms.txt",
                "pages": sorted(sources, key=lambda s: s["url"])}
    return spec, manifest


def fetch_version(version: str) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    urls, api_pages = page_urls(version)
    with ThreadPoolExecutor(max_workers=6) as pool:
        pages = list(pool.map(_get, urls))
    return merge(version, list(zip(urls, pages)), api_pages)


def _dump(data: Dict[str, Any]) -> str:
    return json.dumps(data, indent=2, sort_keys=True, ensure_ascii=False) + "\n"


def main(argv: List[str]) -> None:
    versions = argv or VERSIONS
    # Fetch and check everything first; only then replace any file.
    results = {version: fetch_version(version) for version in versions}
    SPEC_DIR.mkdir(exist_ok=True)
    for version, (spec, manifest) in results.items():
        out = SPEC_DIR / f"hostfully-v{version}.json"
        out.write_text(_dump(spec), encoding="utf-8")
        (SPEC_DIR / f"hostfully-v{version}.sources.json").write_text(_dump(manifest), encoding="utf-8")
        operations = sum(
            1 for ops in spec["paths"].values() for m in ops if m in {"get", "post", "put", "patch", "delete"}
        )
        print(f"v{version}: {len(spec['paths'])} paths, {operations} operations, "
              f"{len(spec['components']['schemas'])} schemas, {len(manifest['pages'])} source pages "
              f"-> {out.relative_to(SPEC_DIR.parent)}")


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except SpecFetchError as e:
        sys.exit(f"error: {e}")
