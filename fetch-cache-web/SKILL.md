---
name: fetch-cache-web
description: Fetch and cache reference pages with reusable names, expiry, a manifest, and optional HTML-to-Markdown conversion. Use for repeated documentation lookups or bundling reference retrieval into a skill.
---

# fetch-cache-web

Run `scripts/fetch_cache_web.py` from the skill directory or pass its full path to `uv run`. Use `get` for the initial fetch from the upstream HTTP(S) URL and for subsequent reads by cache name.

## Find and read a cached page

Check `show` when you need to see what is already cached. It prints JSON for a name or URL. `{}` means there is no entry. Omit the argument to list the manifest.

```sh
uv run scripts/fetch_cache_web.py show example
uv run scripts/fetch_cache_web.py get https://example.com --name example
uv run scripts/fetch_cache_web.py get example
```

Read the file at the path printed by `get`. A name reuses a fresh entry or fetches its stored URL after 30 days by default. Use `--refetch` to fetch again, `--expiry-days N` to change expiry, or `--skip-markdownify` to keep the fetched HTML.

The default cache is `.cache` beside the script. Pass the same `--cache-dir DIR` to commands that share a custom cache. Run writes to a shared cache sequentially so each run reads the latest manifest.

Use `uv run scripts/fetch_cache_web.py get --help` and `uv run scripts/fetch_cache_web.py show --help` for the option reference.

## Bundle into another skill

Copy `scripts/fetch_cache_web.py` into the target skill's `scripts/` directory. Document which URLs or cache names to use and when. Ignore `.cache/`. Keep any intentionally shared references in the skill's `references/` directory.

For updates, see the [fetch-cache-web source repository](https://github.com/sammdu/fetch-cache-web).
