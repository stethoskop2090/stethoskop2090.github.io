import pathlib, re
import xml.etree.ElementTree as ET
from urllib.parse import unquote, urljoin, urlparse

root = pathlib.Path('_site')

p = root / 'sitemap.xml'
if p.exists():
    s = p.read_text(encoding='utf-8', errors='ignore')
    if 'xmlns:xhtml=' not in s:
        s = re.sub(r'<urlset(?=[\s>])', '<urlset xmlns:xhtml="http://www.w3.org/1999/xhtml"', s, count=1)
        p.write_text(s, encoding='utf-8')
    ET.parse(p)
    print('sitemap.xml: XML OK, xhtml-Namespace vorhanden')
else:
    print('sitemap.xml: FEHLT')

labels = 'Frage stellen|Kostenlose Beratung öffnen|افتح الاستشارة المجانية|اطرح سؤال|Open free advice|Ask a question'
pages = [
    ('beratung/index.html', '/beratung/#beratung-lite'),
    ('ar/beratung/index.html', '/ar/beratung/#beratung-lite'),
    ('en/beratung/index.html', '/en/beratung/#beratung-lite'),
]
for rel, url in pages:
    f = root / rel
    if not f.exists():
        print('Beratung fehlt:', rel)
        continue
    s = f.read_text(encoding='utf-8', errors='ignore')
    s2 = re.sub(r'href="[^"]*beratung/"(?=[^>]*>(?:(?!</a>).)*?(?:' + labels + '))', 'href="' + url + '"', s, flags=re.S)
    f.write_text(s2, encoding='utf-8')
    print('Beratung-Anker', rel, 'Treffer:', s2.count('href="' + url + '"'))

broken = {}
checked = 0
files = 0
for f in root.rglob('*.html'):
    files += 1
    s = f.read_text(encoding='utf-8', errors='ignore')
    page_url = '/' + f.relative_to(root).as_posix()
    for href in re.findall(r'(?:href|src)\s*=\s*["\']([^"\']+)["\']', s):
        if href.startswith(('#', 'mailto:', 'tel:', 'javascript:', 'data:')):
            continue
        u = urlparse(href)
        if u.netloc and u.netloc not in ('stethoskop2090.dynv6.net', 'stethoskop2090.github.io'):
            continue
        path = unquote(urlparse(urljoin(page_url, href)).path)
        if not path:
            continue
        checked += 1
        target = root / path.lstrip('/')
        ok = target.is_file() or (target / 'index.html').is_file() or pathlib.Path(str(target) + '.html').is_file()
        if not ok:
            broken.setdefault(path, []).append(f.relative_to(root).as_posix())
print(f'LINK AUDIT files={files} checked={checked} broken_targets={len(broken)}')
for path in sorted(broken):
    print('BROKEN', path, 'count', len(broken[path]), 'from', broken[path][0])
