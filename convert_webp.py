"""Convert all .jpg, .jpeg, .png, .jpg.png in SITE/ASSETS to .webp.
Skips SVGs. Skips already-converted. Prints rename map."""
import os
from PIL import Image

ROOT = os.path.join(os.path.dirname(__file__), 'SITE', 'ASSETS')
EXTS = ('.jpg', '.jpeg', '.png')
mapping = {}

for dirpath, _, files in os.walk(ROOT):
    for f in files:
        low = f.lower()
        if low.endswith('.svg'):
            continue
        if not any(low.endswith(e) for e in EXTS):
            continue
        src = os.path.join(dirpath, f)
        base = f
        if low.endswith('.jpg.png'):
            base = f[:-8]
        elif low.endswith('.jpeg.png'):
            base = f[:-9]
        else:
            base = os.path.splitext(f)[0]
        out_name = base + '.webp'
        dst = os.path.join(dirpath, out_name)
        if os.path.exists(dst):
            continue
        try:
            with Image.open(src) as im:
                if im.mode in ('RGBA','LA') or (im.mode == 'P' and 'transparency' in im.info):
                    im = im.convert('RGBA')
                else:
                    im = im.convert('RGB')
                im.save(dst, 'WEBP', quality=82, method=6)
            rel_old = os.path.relpath(src, os.path.dirname(__file__)).replace('\\','/')
            rel_new = os.path.relpath(dst, os.path.dirname(__file__)).replace('\\','/')
            mapping[f] = out_name
            print(f"OK  {rel_old}  ->  {rel_new}")
        except Exception as e:
            print(f"SKIP {src}: {e}")

print(f"\nConverted {len(mapping)} files")
