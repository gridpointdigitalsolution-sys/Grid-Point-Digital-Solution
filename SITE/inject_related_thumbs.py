#!/usr/bin/env python3
"""
Inject background-image URLs into <div class="related-thumb">EMOJI</div> blocks
across all blog-*.html files. Maps each related card href -> unsplash image
already used on insights.html for that article. Idempotent.
"""
import re
import pathlib
import sys

# href slug -> unsplash photo id (matches insights.html article-thumb urls)
IMG = {
    "blog-meta-ads-playbook.html":      "photo-1460925895917-afdab827c52f",
    "blog-geo-ai-search.html":          "photo-1677442135703-1787eea5ce01",
    "blog-7-second-audit.html":         "photo-1522202176988-66273c2fd55f",
    "blog-ai-tools-2026.html":          "photo-1485827404703-89b55fcc595e",
    "blog-branding-roi.html":           "photo-1561070791-2526d30994b5",
    "blog-linkedin-b2b.html":           "photo-1432888498266-38ffec3eaf0a",
    "blog-technical-seo-audit.html":    "photo-1518770660439-4636190af475",
    "blog-hospitality-digital.html":    "photo-1551882547-ff40c63fe5fa",
    "blog-google-ads-pmax.html":        "photo-1599658880436-c61792e70672",
    "blog-ai-reporting-zapier.html":    "photo-1551288049-bebda4e38f71",
    "blog-email-nurture-framework.html":"photo-1596526131083-e8c633c948d2",
    "blog-seo-aeo-outdated.html":       "photo-1504639725590-34d0984388bd",
}
DEFAULT = "photo-1460925895917-afdab827c52f"

URL_FMT = ("https://images.unsplash.com/{pid}"
           "?auto=format&fit=crop&w=800&q=80")

# Variant A: <div class="related-card"> ... </div>
PATTERN_DIV = re.compile(
    r'<div class="related-card">\s*'
    r'<div class="related-thumb">([^<]*)</div>\s*'
    r'(<div class="related-body">[\s\S]*?'
    r'href="([^"]+)"[\s\S]*?</div>)\s*'
    r'</div>',
    re.MULTILINE
)

# Variant B: <a class="related-card" href="X"> with <div class="related-thumb">EMOJI<div ...overlay/></div>
PATTERN_A = re.compile(
    r'<a href="([^"]+)" class="related-card">\s*'
    r'<div class="related-thumb">([^<]+?)<div class="related-thumb-overlay"></div></div>',
    re.MULTILINE
)

# Variant C: same but already wrapped <a class="related-card" href="X"> (in case order differs)
PATTERN_A2 = re.compile(
    r'<a class="related-card" href="([^"]+)">\s*'
    r'<div class="related-thumb">([^<]+?)<div class="related-thumb-overlay"></div></div>',
    re.MULTILINE
)

# Variant D: <a class="related-card" href="X"> with badge + icon + h3 + arrow (no thumb)
# We prepend a thumb div with image. Match the opening <a> + badge so we insert thumb after <a>.
PATTERN_D = re.compile(
    r'(<a class="related-card" href="([^"]+)">)\s*'
    r'(<div class="related-card-badge[^"]*">[^<]+</div>\s*'
    r'<div class="related-card-icon">([^<]+)</div>)',
    re.MULTILINE
)

ROOT = pathlib.Path(__file__).resolve().parent

def url_for(href: str) -> str:
    slug = href.split('/')[-1].split('?')[0]
    pid  = IMG.get(slug, DEFAULT)
    return URL_FMT.format(pid=pid)

def transform(html: str) -> tuple[str, int]:
    count = 0

    def repl_div(m):
        nonlocal count
        count += 1
        emoji = m.group(1).strip()
        body  = m.group(2)
        href  = m.group(3).strip()
        url   = url_for(href)
        return (
            f'<a class="related-card" href="{href}">\n'
            f'  <div class="related-thumb" '
            f'style="background-image:url(\'{url}\');background-size:cover;'
            f'background-position:center;">'
            f'<div class="related-thumb-overlay"></div>'
            f'<span class="related-thumb-icon" aria-hidden="true">{emoji}</span>'
            f'</div>\n'
            f'  {body}\n'
            f'</a>'
        )

    def repl_a(m):
        nonlocal count
        href  = m.group(1).strip()
        emoji = m.group(2).strip()
        url   = url_for(href)
        if 'background-image' in emoji:  # safety
            return m.group(0)
        count += 1
        return (
            f'<a href="{href}" class="related-card">\n'
            f'      <div class="related-thumb" '
            f'style="background-image:url(\'{url}\');background-size:cover;'
            f'background-position:center;">'
            f'<div class="related-thumb-overlay"></div>'
            f'<span class="related-thumb-icon" aria-hidden="true">{emoji}</span>'
            f'</div>'
        )

    def repl_a2(m):
        nonlocal count
        href  = m.group(1).strip()
        emoji = m.group(2).strip()
        url   = url_for(href)
        if 'background-image' in emoji:
            return m.group(0)
        count += 1
        return (
            f'<a class="related-card" href="{href}">\n'
            f'      <div class="related-thumb" '
            f'style="background-image:url(\'{url}\');background-size:cover;'
            f'background-position:center;">'
            f'<div class="related-thumb-overlay"></div>'
            f'<span class="related-thumb-icon" aria-hidden="true">{emoji}</span>'
            f'</div>'
        )

    def repl_d(m):
        nonlocal count
        opening = m.group(1)
        href    = m.group(2).strip()
        rest    = m.group(3)
        emoji   = m.group(4).strip()
        url     = url_for(href)
        count += 1
        return (
            f'{opening}\n'
            f'      <div class="related-thumb" '
            f'style="background-image:url(\'{url}\');background-size:cover;'
            f'background-position:center;">'
            f'<div class="related-thumb-overlay"></div>'
            f'<span class="related-thumb-icon" aria-hidden="true">{emoji}</span>'
            f'</div>\n'
            f'      {rest}'
        )

    new_html = PATTERN_DIV.sub(repl_div, html)
    new_html = PATTERN_A.sub(repl_a, new_html)
    new_html = PATTERN_A2.sub(repl_a2, new_html)
    new_html = PATTERN_D.sub(repl_d, new_html)
    return new_html, count

def main():
    files = sorted(ROOT.glob("blog-*.html"))
    if not files:
        print("no blog-*.html files found", file=sys.stderr)
        sys.exit(1)
    total = 0
    for f in files:
        before = f.read_text(encoding='utf-8')
        after, n = transform(before)
        if n and after != before:
            f.write_text(after, encoding='utf-8')
            total += n
            print(f"  {f.name}: patched {n} related cards")
        else:
            print(f"  {f.name}: 0 patches (already done or pattern miss)")
    print(f"DONE. Total cards patched: {total}")

if __name__ == "__main__":
    main()
