"""
Download the Hostfully OpenAPI definitions from https://dev.hostfully.com.

Hostfully publishes its API reference on ReadMe. Every endpoint page has a
Markdown twin (``<page>.md``) that embeds the OpenAPI definition for that one
operation. This script reads each version's ``llms.txt`` index, downloads every
endpoint page, and merges the per-operation fragments into one OpenAPI file per
version under ``spec/``.

Usage:
    python tools/fetch_specs.py                # all versions in VERSIONS
    python tools/fetch_specs.py 3.3            # a single version

The output is deterministic (sorted keys), so a re-run only produces a diff
when Hostfully changes its documentation.
"""
import json
import re
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

DOCS = "https://dev.hostfully.com"
VERSIONS = ["3.0", "3.1", "3.2", "3.3"]
SPEC_DIR = Path(__file__).resolve().parent.parent / "spec"
USER_AGENT = "hostfully-python-spec-fetcher"
OPENAPI_BLOCK = re.compile(r"# OpenAPI definition\s*```json\n(.*?)\n```", re.S)
PAGE_LINK = re.compile(r"\((https://dev\.hostfully\.com/[^)]*reference/[^)]*\.md)\)")


def _get(url: str) -> str:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=60) as response:
        return response.read().decode("utf-8")


def page_urls(version: str) -> list:
    index = _get(f"{DOCS}/v{version}/llms.txt")
    return sorted(set(PAGE_LINK.findall(index)))


def fetch_version(version: str) -> dict:
    urls = page_urls(version)
    with ThreadPoolExecutor(max_workers=6) as pool:
        pages = list(pool.map(_get, urls))

    spec = {
        "openapi": "3.0.1",
        "info": {"title": "Hostfully API", "version": f"v{version}"},
        "externalDocs": {"url": f"{DOCS}/v{version}/reference"},
        "servers": [],
        "paths": {},
        "components": {"schemas": {}, "securitySchemes": {}},
    }
    for url, page in zip(urls, pages):
        match = OPENAPI_BLOCK.search(page)
        if not match:
            continue  # a guide page, not an endpoint
        fragment = json.loads(match.group(1))
        spec["servers"] = fragment.get("servers", spec["servers"])
        if "license" in fragment.get("info", {}):
            spec["info"]["license"] = fragment["info"]["license"]
        for path, operations in fragment.get("paths", {}).items():
            spec["paths"].setdefault(path, {}).update(operations)
        components = fragment.get("components", {})
        for kind in ("schemas", "securitySchemes"):
            for name, schema in components.get(kind, {}).items():
                existing = spec["components"][kind].get(name)
                if existing is not None and existing != schema:
                    raise RuntimeError(f"v{version}: conflicting definitions for {kind}/{name} ({url})")
                spec["components"][kind][name] = schema
    return spec


def main(argv: list) -> None:
    versions = argv or VERSIONS
    SPEC_DIR.mkdir(exist_ok=True)
    for version in versions:
        spec = fetch_version(version)
        out = SPEC_DIR / f"hostfully-v{version}.json"
        out.write_text(json.dumps(spec, indent=2, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8")
        operations = sum(
            1 for ops in spec["paths"].values() for m in ops if m in {"get", "post", "put", "patch", "delete"}
        )
        print(f"v{version}: {len(spec['paths'])} paths, {operations} operations, "
              f"{len(spec['components']['schemas'])} schemas -> {out.relative_to(SPEC_DIR.parent)}")


if __name__ == "__main__":
    main(sys.argv[1:])
