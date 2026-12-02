# fetch-cache-web

Save a web page locally and retrieve it later by name. HTML is converted to Markdown by default.

- Fetch a page from its web URL and give it a name to reuse later.
- Keep the original content and skip Markdown conversion with `--skip-markdownify`.
- Check saved entries with `show` or refresh a page with `--refetch`.

## Usage

Install [uv](https://docs.astral.sh/uv/getting-started/installation/). The script specifies its own dependencies and requires Python 3.12 or later.

```sh
uv run fetch_cache_web.py get https://example.com --name example
```

`get` prints the path to the saved file. Use the same name to get that path again. After 30 days, `get` fetches the URL again by default.

```sh
uv run fetch_cache_web.py get example
uv run fetch_cache_web.py show example
uv run fetch_cache_web.py show
```

Fetch again immediately or change when the cached page expires.

```sh
uv run fetch_cache_web.py get example --refetch
uv run fetch_cache_web.py get example --expiry-days 7
```

Save the original content in a separate cache.

```sh
uv run fetch_cache_web.py get https://example.com --name example --skip-markdownify --cache-dir .cache/raw
uv run fetch_cache_web.py show --cache-dir .cache/raw
```

Run `uv run fetch_cache_web.py get --help` or `uv run fetch_cache_web.py show --help` for more options.

## Agent skill

Copy the [fetch-cache-web folder](fetch-cache-web/) into your agent's skills directory.

[Project source on GitHub](https://github.com/sammdu/fetch-cache-web)
