#!/usr/bin/env -S uv run -s
# /// script
# requires-python = ">=3.12"
# dependencies = ["markdownify>=1.2.3", "curl_cffi>=0.16"]
# ///
"""Fetch and cache web content for reuse by URL or name."""
import argparse
import hashlib
import json
import time
from pathlib import Path
from urllib.parse import urlsplit

from curl_cffi import requests
from markdownify import markdownify

DEFAULT_CACHE_DIR = Path(__file__).resolve().parent / ".cache"
DEFAULT_EXPIRY_DAYS = 30
DEFAULT_IMPERSONATE = "chrome"


class WebCache:
    def __init__(self, cache_dir):
        self.directory = cache_dir
        self.manifest_file = cache_dir / "manifest.json"
        self.manifest = json.loads(self.manifest_file.read_text(encoding="utf-8")) if self.manifest_file.exists() else {}

    def resolve_target(self, target, name):
        if name:
            return name, target
        if target in self.manifest:
            return target, self.manifest[target]["url"]
        return None, target

    def get(self, args):
        resolved_name, url = self.resolve_target(args.target, args.name)
        source = urlsplit(url)
        if source.scheme not in {"http", "https"} or not source.hostname:
            raise ValueError(f"Use an HTTP(S) URL or a name already in the cache: {url!r}")
        name = resolved_name or hashlib.sha256(url.encode()).hexdigest()[:16]
        invalid_chars = '/\\:<>|?*"'
        if name in {".", ".."} or any(char in invalid_chars or ord(char) < 32 for char in name):
            raise ValueError(f"Invalid cache name {name!r}. Use a single filename.")
        cache_path = self.directory / f"{name}.md"
        entry = self.manifest.get(name, {})
        fresh = (
            entry.get("url") == url
            and cache_path.is_file()
            and time.time() - entry["fetched_at"] < args.expiry_days * 86400
        )
        if not args.refetch and fresh:
            print(cache_path)
            return

        try:
            response = requests.get(url, impersonate=args.impersonate, timeout=30, allow_redirects=True)
            response.raise_for_status()
        except requests.RequestsError as error:
            raise SystemExit(f"Fetch failed for {url}: {error}") from error

        content_type = response.headers.get("Content-Type", "").partition(";")[0].strip().lower()
        is_html = content_type in {"text/html", "application/xhtml+xml"}
        content = response.content
        if is_html and not args.skip_markdownify and not source.path.lower().endswith(".md"):
            content = markdownify(response.text, heading_style="ATX").encode("utf-8")
        self.directory.mkdir(parents=True, exist_ok=True)
        cache_path.write_bytes(content)
        self.manifest[name] = {"url": url, "file": cache_path.name, "fetched_at": time.time()}
        self.manifest_file.write_text(json.dumps(self.manifest, indent=2, sort_keys=True), encoding="utf-8")
        print(cache_path)

    def show(self, args):
        if not args.target and not args.name:
            entry = self.manifest
        else:
            name, url = self.resolve_target(args.target, args.name)
            entry = (
                self.manifest.get(name, {})
                if name
                else next((item for item in self.manifest.values() if item.get("url") == url), {})
            )
        print(json.dumps(entry, indent=2, sort_keys=True))


def build_parser():
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(required=True)
    cache_options = argparse.ArgumentParser(add_help=False)
    cache_options.add_argument("--name", help="Name in the cache")
    cache_options.add_argument(
        "--cache-dir",
        type=Path,
        default=DEFAULT_CACHE_DIR,
        help="Cache directory (default: .cache next to this script)",
    )
    get_parser = subparsers.add_parser("get", parents=[cache_options], help="Fetch a URL and print the cached path")
    get_parser.set_defaults(run=WebCache.get)
    get_parser.add_argument("target", help="Web URL or cache name")
    get_parser.add_argument("--refetch", action="store_true", help="Fetch again even if the cache entry is fresh")
    get_parser.add_argument(
        "--expiry-days",
        type=float,
        default=DEFAULT_EXPIRY_DAYS,
        help=f"Cache freshness window in days (default {DEFAULT_EXPIRY_DAYS})",
    )
    get_parser.add_argument(
        "--impersonate",
        default=DEFAULT_IMPERSONATE,
        help=f"Browser profile, such as firefox or safari (default: {DEFAULT_IMPERSONATE})",
    )
    get_parser.add_argument(
        "--skip-markdownify",
        action="store_true",
        help="Save fetched HTML without converting it to Markdown",
    )

    show_parser = subparsers.add_parser("show", parents=[cache_options], help="Print cache entries as JSON")
    show_parser.set_defaults(run=WebCache.show)
    show_parser.add_argument("target", nargs="?", help="Cache name or URL to look up")
    return parser


def main():
    args = build_parser().parse_args()
    try:
        args.run(WebCache(args.cache_dir), args)
    except (OSError, ValueError) as error:
        raise SystemExit(str(error)) from error


if __name__ == "__main__":
    main()
