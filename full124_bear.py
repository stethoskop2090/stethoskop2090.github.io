#!/usr/bin/env python3
"""Full124: Berlin bear WITHOUT shield, within official limits (reply 28.12.2026).

Allowed here: small original bear silhouette in the website FOOTER only,
with a no-official-recognition caption.
Never: Landeswappen (bear on shield/crown), bear in seals/stamps/signs,
website headers, social-media frames/OG images, or on certificates.
Run AFTER full123_fix.py on the extracted site directory:
    python3 full124_bear.py [site_dir]
site_dir defaults to ./site if present, else the current directory.
Idempotent.
"""
import pathlib, re, sys

SVG = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 140" role="img" aria-label="Berliner Bär ohne Schild">
  <title>Berliner Bär ohne Schild – Zeichen der Verbundenheit mit Berlin</title>
  <!-- Original simple silhouette drawn for Stethoskop 2090; not the Landeswappen, no shield, no crown. -->
  <g fill="#111827">
    <circle cx="42" cy="24" r="11"/><circle cx="78" cy="24" r="11"/>
    <circle cx="42" cy="24" r="5" fill="#f8fafc"/><circle cx="78" cy="24" r="5" fill="#f8fafc"/>
    <ellipse cx="60" cy="42" rx="27" ry="25"/>
    <ellipse cx="60" cy="52" rx="13" ry="9" fill="#f8fafc"/>
    <ellipse cx="60" cy="48" rx="5" ry="3.5"/>
    <circle cx="50" cy="38" r="3" fill="#f8fafc"/><circle cx="70" cy="38" r="3" fill="#f8fafc"/>
    <path d="M38 62 Q60 52 82 62 L88 104 Q60 116 32 104 Z"/>
    <path d="M34 68 Q16 78 20 96 Q24 106 34 100 L42 82 Z"/>
    <path d="M86 68 Q104 78 100 96 Q96 106 86 100 L78 82 Z"/>
    <path d="M40 104 L38 128 Q38 134 46 134 L54 134 L54 108 Z"/>
    <path d="M80 104 L82 128 Q82 134 74 134 L66 134 L66 108 Z"/>
  </g>
</svg>
'''

CAPTIONS = {
    "de": "Berliner Bär ohne Schild – Zeichen der Verbundenheit mit Berlin, keine amtliche Anerkennung.",
    "ar": "دب برلين من غير درع – رمز ارتباط ببرلين، مش اعتماد رسمي.",
    "en": "Berlin bear without shield – a sign of connection with Berlin, not official recognition.",
}
EXCLUDE = ("bericht", "zertifikat", "certificate")  # keep certificates/print clean
BEAR_IMG = re.compile(r'<img[^>]+(?:bear|baer|bär|wappen)[^>]*>', re.I)
OG_BEAR = re.compile(r'<meta[^>]+property=["\']og:image["\'][^>]+(?:bear|baer|bär|wappen)[^>]*>', re.I)

def clean_prohibited(html: str) -> str:
    html = OG_BEAR.sub("", html)  # no bear in social frames / OG
    def strip_header(m):
        return BEAR_IMG.sub("", m.group(0))  # no bear in website header
    html = re.sub(r"<header\b.*?</header>", strip_header, html, flags=re.S | re.I)
    return html

def main() -> int:
    if len(sys.argv) > 1:
        root = pathlib.Path(sys.argv[1])
    elif pathlib.Path("site/index.html").exists():
        root = pathlib.Path("site")
    else:
        root = pathlib.Path(".")
    if not (root / "index.html").exists():
        print(f"ERROR: no index.html in {root.resolve()} – pass the extracted site dir")
        return 1
    assets = root / "assets"
    assets.mkdir(exist_ok=True)
    (assets / "berlin-baer.svg").write_text(SVG, encoding="utf-8")

    changed = skipped = 0
    for p in root.rglob("*.html"):
        rel = p.relative_to(root).as_posix()
        if any(x in rel.lower() for x in EXCLUDE):
            skipped += 1
            continue
        html = p.read_text(encoding="utf-8", errors="ignore")
        new = clean_prohibited(html)
        if "data-berlin-baer" not in new:
            lang = "ar" if rel.startswith("ar/") else "en" if rel.startswith("en/") else "de"
            block = (
                '<p data-berlin-baer style="display:flex;align-items:center;gap:10px;'
                'justify-content:center;margin:14px 0 4px;font-size:.82rem;line-height:1.5">'
                '<img src="/assets/berlin-baer.svg" alt="" width="30" height="35" loading="lazy">'
                f"<span>{CAPTIONS[lang]}</span></p>"
            )
            if "</footer>" in new:
                idx = new.rfind("</footer>")
                new = new[:idx] + block + new[idx:]
            elif "</body>" in new:
                new = new.replace("</body>", block + "</body>", 1)
        if new != html:
            p.write_text(new, encoding="utf-8")
            changed += 1
    print(f"Full124 bear: footer block applied, {changed} html files changed, {skipped} certificate/print files untouched")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
