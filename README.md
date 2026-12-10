# scyachtmanagement.com — source

Generator for the Spencer Christopher Yacht Management site. Built pages live on `main`.

- `python3 build.py preview` → `dist-preview/` (relative links, for local viewing)
- `python3 build.py prod` → `dist/` (clean URLs). Copy `dist/` over `main` (keep `README.md`, drop `_redirects`).
- Needs Python 3 with Pillow.
- `posts_a/b/c.py`: 25 journal articles. `posts_d.py` + `guides/`: ten owner guides, approved text, do not reword.

Owner rules: no prices anywhere; sister burgees stay; all crawlers allowed; one working session at a time, fetch before push.
