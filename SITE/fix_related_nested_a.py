#!/usr/bin/env python3
"""
The whole .related-card is now wrapped in <a>; nested <a class="related-read">
causes browsers to split into duplicate cards. Convert inner <a> -> <span>.
Idempotent.
"""
import re, pathlib

ROOT = pathlib.Path(__file__).resolve().parent

# <a href="..." class="related-read">TEXT</a>
PATTERN = re.compile(
    r'<a href="[^"]+" class="related-read">([^<]+)</a>',
    re.MULTILINE
)

def transform(html: str) -> tuple[str, int]:
    count = 0
    def repl(m):
        nonlocal count
        count += 1
        text = m.group(1)
        return f'<span class="related-read">{text}</span>'
    return PATTERN.sub(repl, html), count

def main():
    total = 0
    for f in sorted(ROOT.glob("blog-*.html")):
        before = f.read_text(encoding='utf-8')
        after, n = transform(before)
        if n and after != before:
            f.write_text(after, encoding='utf-8')
            total += n
            print(f"  {f.name}: converted {n} inner <a>")
        else:
            print(f"  {f.name}: 0")
    print(f"DONE. Total: {total}")

if __name__ == "__main__":
    main()
