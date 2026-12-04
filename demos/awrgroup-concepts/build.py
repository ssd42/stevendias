#!/usr/bin/env python3
"""Build the uploadable AWR site from 04-hybrid.html.

Produces ../awrgroup-site-upload/ (and a .zip of it) containing only the assets
the page actually uses, with paths rewritten for a domain root.

    python3 build.py [--domain awrgroup.com]
"""
import io, re, os, shutil, sys, argparse

HERE = os.path.dirname(os.path.abspath(__file__))
SRC_HTML = os.path.join(HERE, '04-hybrid.html')
WEB = os.path.join(HERE, '../awrgroup-assets/web')
OUT = os.path.join(HERE, '../awrgroup-site-upload')

ap = argparse.ArgumentParser()
ap.add_argument('--domain', default='awrgroupinc.com')
ap.add_argument('--ga', default='', metavar='G-XXXXXXXXXX',
                help='GA4 Measurement ID. Injected only into the built copy, so the '
                     'working file in the repo never sends hits to the live property. '
                     'Omit for no analytics.')
ap.add_argument('--base', default='/custom/',
                help='URL prefix the files are served under. awrgroupinc.com keeps the\n'
                     'static site in public_html/custom/ and rewrites / to it, so the\n'
                     'page is served at / while living in /custom/ — asset URLs must be\n'
                     'absolute and carry that prefix. Use "/" for a plain docroot.')
args = ap.parse_args()
DOMAIN = args.domain.replace('https://', '').rstrip('/')
BASE = '/' + args.base.strip('/') + '/' if args.base.strip('/') else '/'

if os.path.isdir(OUT):
    shutil.rmtree(OUT)
os.makedirs(OUT)

s = io.open(SRC_HTML, encoding='utf-8').read()

# --- every asset referenced in markup or CSS ---
refs = set()
for m in re.finditer(r'(?:src|href)="(\.\./awrgroup-assets/[^"]+)"', s):
    refs.add(m.group(1))
for m in re.finditer(r'srcset="([^"]+)"', s):
    for c in m.group(1).split(','):
        u = c.strip().split()[0]
        if u.startswith('../awrgroup-assets'):
            refs.add(u)
for m in re.finditer(r'url\("?(\.\./awrgroup-assets/[^")]+)', s):
    refs.add(m.group(1))

missing = [r for r in refs if not os.path.exists(os.path.join(HERE, r))]
if missing:
    sys.exit('MISSING ASSETS:\n  ' + '\n  '.join(missing))

n = 0
for r in sorted(refs):
    dst = os.path.join(OUT, 'assets', r.replace('../awrgroup-assets/web/', ''))
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copy2(os.path.join(HERE, r), dst)
    n += 1

# --- galleries are assembled at runtime from data-g / data-n, so verify + copy whole ---
for g, declared in re.findall(r'data-g="([a-z0-9]+)" data-n="(\d+)"', s):
    src = os.path.join(WEB, 'projects/gallery', g)
    have = len([f for f in os.listdir(src) if f.endswith('.webp')])
    if have != int(declared):
        sys.exit('gallery "%s": markup says %s photos, %d on disk' % (g, declared, have))
    shutil.copytree(src, os.path.join(OUT, 'assets/projects/gallery', g), dirs_exist_ok=True)
    n += have

# --- social card is only referenced by absolute URL ---
shutil.copy2(os.path.join(WEB, 'og-card.jpg'), os.path.join(OUT, 'assets/og-card.jpg'))
n += 1

# --- rewrite for a domain root, make it indexable, point at the real domain ---
s = s.replace('../awrgroup-assets/web/', BASE + 'assets/')
s = re.sub(r'\n<!-- LAUNCH SWITCH:.*?-->\n<meta name="robots" content="noindex, nofollow">\n',
           '\n', s, flags=re.S)
s = s.replace('https://awrgroup.com/assets/', 'https://%s%sassets/' % (DOMAIN, BASE))
s = s.replace('https://awrgroup.com/', 'https://%s/' % DOMAIN)
assert 'noindex' not in s and '../awrgroup-assets' not in s

# --- GA4, injected at build time only ---
if args.ga:
    gid = args.ga.strip()
    if not re.fullmatch(r'G-[A-Z0-9]{6,}', gid):
        sys.exit('--ga expects a GA4 Measurement ID like G-XXXXXXXXXX, got: %r' % gid)
    tag = (
        '<script async src="https://www.googletagmanager.com/gtag/js?id=%s"></script>\n'
        '<script>\n'
        '  window.dataLayer = window.dataLayer || [];\n'
        '  function gtag(){dataLayer.push(arguments);}\n'
        '  gtag(\'js\', new Date());\n'
        '  gtag(\'config\', \'%s\');\n'
        '</script>\n'
    ) % (gid, gid)
    assert '</head>' in s
    s = s.replace('</head>', tag + '</head>', 1)
    print('  analytics: %s' % gid)
else:
    print('  analytics: none (pass --ga G-XXXXXXXXXX to add GA4)')

io.open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(s)

# robots.txt and sitemap.xml are only valid at a domain root. When we deploy
# into a subdirectory (awrgroupinc.com serves / from public_html/custom/) the
# root already has them -- served by Yoast from the WordPress install still
# sitting there -- so shipping our own would do nothing but risk a conflict.
names = ['.htaccess'] if BASE != '/' else ['.htaccess', 'robots.txt', 'sitemap.xml']
for name in names:
    tpl = os.path.join(HERE, 'deploy', name)
    if os.path.exists(tpl):
        out = io.open(tpl, encoding='utf-8').read().replace('awrgroup.com', DOMAIN)
        io.open(os.path.join(OUT, name), 'w', encoding='utf-8').write(out)

shutil.make_archive(OUT, 'zip', OUT)
size = sum(os.path.getsize(os.path.join(dp, f))
           for dp, _, fs in os.walk(OUT) for f in fs)
print('built %s' % OUT)
print('  %d asset files, %.1f MB' % (n, size / 1e6))
print('  domain: %s   base: %s' % (DOMAIN, BASE))
print('  zip: %s.zip' % OUT)
