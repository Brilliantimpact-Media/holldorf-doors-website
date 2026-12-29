#!/usr/bin/env python3
"""Build the Holldorf Garage Doors pages from shared pieces.

    python3 tools/build.py

Sources (edit these, then rebuild):
  data/work.json          photos, captions, tags, and the SEO copy for each work page
  partials/estimate.html  the estimate form + Door Planner (homepage and /free-estimate/)
  tools/hero_drawing.py   the hero's shop-drawing SVG
  header / footer / gallery markup below

Writes:
  work/index.html                 all work
  work/<slug>/index.html          Homes, Modern, Shops & Commercial landing pages
  free-estimate/index.html        standalone estimate page
  privacy-policy/, terms/         legal pages (text in LEGAL below)
  sitemap.xml, robots.txt
and refreshes the blocks in index.html between <!-- BUILD:name --> markers.

SITE / BASE_PATH are the public address. Change both when the site moves to its own domain
(and the <base href> in 404.html).
"""
import html, json, re, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
from hero_drawing import build as hero_svg  # noqa: E402
from logo import lockup, plate  # noqa: E402

SITE = 'https://holldorfdoors.com/'
VERSION = time.strftime('%Y%m%d%H%M')
PHONE, TEL = '715-928-3002', '+17159283002'
EMAIL = 'holldorfgaragedoors@gmail.com'
FACEBOOK = 'https://www.facebook.com/p/Holldorf-Garage-Doors-LLC-61573275539430/'

data = json.loads((ROOT / 'data/work.json').read_text())
PHOTOS, CATS, ALL = data['photos'], data['categories'], data['all']
esc = lambda t: html.escape(t, quote=True)
amp = lambda t: t.replace('&', '&amp;')
OG_TAGS = '''<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Holldorf Garage Doors: garage doors, done right. Sales, installation, repairs and openers. Baldwin, WI. 715-928-3002">
<meta name="twitter:image" content="'''+SITE+'''assets/img/share-card-2.jpg">'''
ON, ON_PAGE = ' class="is-on"', ' class="is-on" aria-current="page"'

BUSINESS = {
    '@type': 'HomeAndConstructionBusiness', 'name': 'Holldorf Garage Doors LLC', 'telephone': '+1-' + PHONE,
    'email': EMAIL, 'url': SITE, 'logo': SITE + 'assets/img/logo-800.webp',
    'address': {'@type': 'PostalAddress', 'addressLocality': 'Baldwin', 'addressRegion': 'WI', 'postalCode': '54002', 'addressCountry': 'US'},
}


# ---------------------------------------------------------------- shared pieces
SPRITE = '''<svg width="0" height="0" style="position:absolute" aria-hidden="true">
  <symbol id="i-phone" viewBox="0 0 24 24"><path fill="currentColor" d="M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2c.3-.3.7-.4 1-.2 1.1.4 2.3.6 3.6.6.6 0 1 .4 1 1V20c0 .6-.4 1-1 1A17 17 0 0 1 3 4c0-.6.4-1 1-1h3.5c.6 0 1 .4 1 1 0 1.3.2 2.5.6 3.6.1.3 0 .7-.2 1z"/></symbol>
  <symbol id="i-arrow" viewBox="0 0 24 24"><path fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="square" d="M4 12h15m-6-6 6 6-6 6"/></symbol>
  <symbol id="i-check" viewBox="0 0 24 24"><path fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="square" d="m4 12.5 5 5L20 6.5"/></symbol>
</svg>'''


def kicker(text):
    return ('<p class="kicker"><span class="kick"><svg class="kick__roof" viewBox="0 0 100 20" preserveAspectRatio="none" aria-hidden="true">'
            '<path d="M1 19 50 1.5 99 19"/></svg><span class="kick__bay"><span class="kick__text">' + text +
            '</span><span class="kick__door" aria-hidden="true"></span></span></span></p>')


def header(root, home, current=''):
    """home = '' on the homepage (in-page #links), otherwise a relative path to it."""
    cur = lambda k: ' aria-current="page" class="is-active"' if current == k else ''
    work = '#work' if home == '' else f'{root}work/'
    est = '#estimate' if home == '' else f'{root}free-estimate/'
    return f'''<div class="topbar">
  <div class="wrap topbar__in">
    <span>Residential &amp; commercial &middot; Baldwin, WI</span>
    <a href="tel:{TEL}"><b>Free estimates</b><svg><use href="#i-phone"/></svg> {PHONE}</a>
  </div>
</div>

<header class="site-header" id="top">
  <div class="wrap site-header__in">
    <a class="brand" href="{home or '#top'}" aria-label="Holldorf Garage Doors, home"><img class="brand__badge" src="{root}assets/img/logo-nav-240.webp" srcset="{root}assets/img/logo-nav-240.webp 1x, {root}assets/img/logo-nav-480.webp 2x" alt="Holldorf Garage Doors" width="387" height="240"></a>
    <nav class="nav" id="nav" aria-label="Main">
      <a href="{home}#services">Services</a>
      <a href="{home}#builder">Door Builder</a>
      <a href="{work}"{cur('work')}>Our Work</a>
      <a href="{home}#trouble">Repairs</a>
      <a href="{est}"{cur('estimate')}>Free Estimate</a>
    </nav>
    <a class="btn btn--red btn--sm header-cta" href="tel:{TEL}"><svg><use href="#i-phone"/></svg><span>Call now</span></a>
    <button class="nav-toggle" type="button" aria-controls="nav" aria-expanded="false" aria-label="Menu"><span></span><span></span><span></span></button>
  </div>
</header>'''


def footer(root, home):
    cats = ''.join(f'<li><a href="{root}work/{c["slug"]}/">{amp(c["name"])}</a></li>' for c in CATS)
    return f'''<footer class="site-footer">
  <div class="wrap footer__grid">
    <div class="footer__brand">
      <a class="footer__logo" href="{home or '#top'}" aria-label="Holldorf Garage Doors, home"><img src="{root}assets/img/logo-400.webp" alt="Holldorf Garage Doors logo" width="400" height="328" loading="lazy"></a>
      <p class="footer__blurb">Garage door sales, installation and repairs. Baldwin, WI.</p>
    </div>
    <ul class="footer__list">
      <li><a href="tel:{TEL}">{PHONE}</a></li>
      <li><a href="mailto:{EMAIL}">{EMAIL}</a></li>
      <li><a href="{FACEBOOK}">Facebook</a></li>
    </ul>
    <ul class="footer__list footer__list--2">
      <li><a href="{root}work/">Our work</a></li>{cats}
      <li><a href="{home}#trouble">Repairs</a></li>
      <li><a href="{root}free-estimate/">Free estimate</a></li>
    </ul>
  </div>
  <div class="wrap footer__base">
    <span>&copy; <span id="yr">2026</span> Holldorf Garage Doors LLC</span>
    <span class="footer__legal"><a href="{root}privacy-policy/">Privacy policy</a><a href="{root}terms/">Terms</a></span>
    <a href="{home or './'}?intro" class="replay">Open the door again &uarr;</a>
  </div>
</footer>

<a class="call-bar" href="tel:{TEL}"><svg><use href="#i-phone"/></svg> Call for a free estimate</a>

<div class="lightbox" id="lightbox" hidden>
  <button class="lb-close" type="button" aria-label="Close">&times;</button>
  <button class="lb-nav lb-prev" type="button" aria-label="Previous photo">&lsaquo;</button>
  <figure><img alt=""></figure>
  <button class="lb-nav lb-next" type="button" aria-label="Next photo">&rsaquo;</button>
</div>'''


def figures(root, photos):
    out = []
    for p in photos:
        size = ' g--wide' if p.get('wide') else ' g--tall' if p.get('tall') else ''
        src = f'{root}assets/img/photos/{p["file"]}'
        out.append(f'        <figure class="g{size}" data-tags="{" ".join(p["tags"])}"><button type="button" aria-label="Open photo: {esc(p["caption"])}">'
                   f'<img loading="lazy" decoding="async" src="{src}-800.webp" data-full="{src}-1600.webp" alt="{esc(p["alt"])}" width="{p["w"]}" height="{p["h"]}">'
                   f'</button></figure>')
    return '\n'.join(out)


def home_work():
    """Homepage: one photo tile per category, each linking to its landing page (like StoneBrook)."""
    tiles = []
    for i, c in enumerate(CATS):
        n = sum(1 for p in PHOTOS if c['tag'] in p['tags'])
        cover = next(p for p in PHOTOS if p['file'] == c['cover'])
        tiles.append(f'''        <a class="mtile mtile--{i + 1}" href="work/{c["slug"]}/">
          <img src="assets/img/photos/{c["cover"]}-1600.webp" alt="{esc(cover["alt"])}" loading="lazy" width="1600" height="{cover["h"] * 2}">
          <span class="mtile__text"><strong>{amp(c["name"])}</strong><span class="mtile__link">View projects <svg><use href="#i-arrow"/></svg></span></span>
        </a>''')
    return f'''  <!-- ============ Work ============ -->
  <section class="section work" id="work">
    <div class="wrap">
      <header class="section-head section-head--center section-head--tight" data-reveal>
        {kicker('Our work')}
        <h2>Doors we've installed.</h2>
        <p>Real doors on homes, shops and pole buildings around Baldwin. Pick a type to see the full set.</p>
      </header>
      <div class="mosaic" data-reveal>
{chr(10).join(tiles)}
      </div>
      <p class="work-ctas" data-reveal><a class="btn btn--dark" href="work/">View all projects <svg><use href="#i-arrow"/></svg></a><a class="btn btn--red" href="#estimate">Get a free estimate</a></p>
    </div>
  </section>
'''


def head(root, title, desc, path, ld=(), noindex=False):
    url = SITE + path
    robots = '\n<meta name="robots" content="noindex, follow">' if noindex else f'\n<link rel="canonical" href="{url}">'
    lds = ''.join('\n<script type="application/ld+json">\n' + json.dumps(x, indent=1) + '\n</script>' for x in ld)
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">{robots}
<meta name="theme-color" content="#d7191f">
<!-- Form service address (Formspree, Web3Forms, etc.). Leave empty and the form opens an email instead. -->
<meta name="hd-form-endpoint" content="">
<link rel="icon" href="{root}favicon.svg" type="image/svg+xml">
<link rel="icon" href="{root}favicon-48.png" type="image/png" sizes="48x48">
<link rel="apple-touch-icon" href="{root}apple-touch-icon.png">
<meta property="og:type" content="website">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}assets/img/share-card-2.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Holldorf Garage Doors: garage doors, done right. Sales, installation, repairs and openers. Baldwin, WI. 715-928-3002">
<meta name="twitter:image" content="{SITE}assets/img/share-card-2.jpg">
<meta name="twitter:card" content="summary_large_image">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@500;600;700;800&family=Barlow:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{root}assets/css/site.css?v={VERSION}">
<script>document.documentElement.classList.add('js');</script>{lds}
</head>'''


def page(root, home, *, title, desc, path, body, current='', js=('main',), ld=(), noindex=False):
    scripts = ''.join(f'\n<script src="{root}assets/js/{n}.js?v={VERSION}" defer></script>' for n in js)
    return f'''{head(root, title, desc, path, ld, noindex)}
<body class="inner">
{SPRITE}

<a class="skip-link" href="#main">Skip to content</a>

{header(root, home, current)}

<main id="main">
{body}
</main>

{footer(root, home)}
{scripts}
</body>
</html>
'''


def write(rel, text):
    p = ROOT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text)
    print('wrote', rel)


def crumbs_ld(items):
    return {'@context': 'https://schema.org', '@type': 'BreadcrumbList',
            'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': SITE + u} for i, (n, u) in enumerate(items)]}


def crumbs_nav(items):
    parts = []
    for i, (name, href) in enumerate(items):
        last = i == len(items) - 1
        parts.append(f'<span aria-current="page">{amp(name)}</span>' if last else f'<a href="{href}">{amp(name)}</a>')
    return '<nav class="crumbs" aria-label="Breadcrumb">' + '<span aria-hidden="true">/</span>'.join(parts) + '</nav>'


def pg_hero(crumbs, kick, h1, intro, root):
    return f'''  <section class="pg-hero">
    <div class="wrap pg-hero__in">
      {crumbs}
      {kicker(kick)}
      <h1>{h1}</h1>
      <p>{intro}</p>
      <div class="hero__ctas">
        <a class="btn btn--red" href="tel:{TEL}"><svg><use href="#i-phone"/></svg> {PHONE}</a>
        <a class="btn btn--ghost" href="{root}free-estimate/">Free estimate <svg><use href="#i-arrow"/></svg></a>
      </div>
    </div>
  </section>
  <div class="tape" aria-hidden="true"></div>'''


def tabs(root, current):
    items = [('all', 'All', f'{root}work/')] + [(c['slug'], amp(c['name']), f'{root}work/{c["slug"]}/') for c in CATS]
    a = ''.join(f'<a href="{u}"{ON_PAGE if k == current else ""}>{n}</a>' for k, n, u in items)
    return f'''  <nav class="work-tabs" aria-label="Project types">
    <div class="wrap"><div class="filters">{a}</div></div>
  </nav>'''


def cta(root, heading):
    return f'''  <section class="cta-band">
    <div class="wrap cta-band__in">
      <h2>{heading}</h2>
      <p>Free estimates around Baldwin, western Wisconsin and Minnesota. Call, or tell us about the door online.</p>
      <div class="hero__ctas">
        <a class="btn btn--red" href="tel:{TEL}"><svg><use href="#i-phone"/></svg> {PHONE}</a>
        <a class="btn btn--ghost" href="{root}free-estimate/">Get a free estimate <svg><use href="#i-arrow"/></svg></a>
      </div>
    </div>
  </section>'''


# ---------------------------------------------------------------- pages
def build_work():
    root = home = '../'
    sections = []
    for c in CATS:
        photos = [p for p in PHOTOS if c['tag'] in p['tags']]
        sections.append(f'''  <section class="section work-cat" id="{c["slug"]}">
    <div class="wrap">
      <header class="work-cat__head" data-reveal>
        <h2><a href="{c["slug"]}/">{amp(c["name"])}</a></h2>
        <p>{esc(c["intro"])}</p>
        <a class="work-bar__more" href="{c["slug"]}/">See {c["label"]} doors <svg><use href="#i-arrow"/></svg></a>
      </header>
      <div class="gallery gallery--sm">
{figures(root, photos)}
      </div>
    </div>
  </section>''')
    body = '\n\n'.join([
        pg_hero(crumbs_nav([('Home', home), ('Our Work', '')]), 'Our work', ALL['h1'], esc(ALL['intro']), root),
        tabs(root, 'all'), '<div id="gallery">', *sections, '</div>', cta(root, 'Like what you see?')])
    write('work/index.html', page(root, home, title=ALL['title'], desc=ALL['meta'], path='work/', body=body, current='work',
                                  ld=[crumbs_ld([('Home', ''), ('Our Work', 'work/')])]))

    for c in CATS:
        root = home = '../../'
        photos = [p for p in PHOTOS if c['tag'] in p['tags']]
        points = ''.join(f'<li><svg><use href="#i-check"/></svg>{esc(t)}</li>' for t in c['points'])
        paras = ''.join(f'<p>{esc(t)}</p>' for t in c['body'])
        faqs = ''.join(f'<details><summary>{esc(f["q"])}</summary><p>{esc(f["a"])}</p></details>' for f in c['faqs'])
        others = ''.join(f'<a href="../{o["slug"]}/">{amp(o["name"])} <svg><use href="#i-arrow"/></svg></a>' for o in CATS if o is not c)
        body = '\n\n'.join([
            pg_hero(crumbs_nav([('Home', home), ('Our Work', '../'), (c['name'], '')]), 'Our work', c['h1'], esc(c['intro']), root),
            tabs(root, c['slug']),
            f'''  <section class="section work-page">
    <div class="wrap">
      <div class="gallery" id="gallery">
{figures(root, photos)}
      </div>
    </div>
  </section>''',
            f'''  <section class="section work-copy">
    <div class="wrap work-copy__grid">
      <div data-reveal>
        {kicker('How we do it')}
        <h2>{amp(c["label"][0].upper() + c["label"][1:])} doors, done right the first time.</h2>
        {paras}
      </div>
      <aside class="work-copy__side" data-reveal>
        <h3>What we install</h3>
        <ul class="checks checks--sm">{points}</ul>
        <p class="work-copy__more">More of our work</p>
        <div class="work-copy__links">{others}</div>
      </aside>
    </div>
  </section>''',
            f'''  <section class="section faq">
    <div class="wrap faq__in" data-reveal>
      {kicker('Questions')}
      <h2>Common questions</h2>
      <div class="faq__list">{faqs}</div>
    </div>
  </section>''',
            cta(root, esc(c['cta']))])
        ld = [
            crumbs_ld([('Home', ''), ('Our Work', 'work/'), (c['name'], f'work/{c["slug"]}/')]),
            {'@context': 'https://schema.org', '@type': 'Service', 'name': c['h1'].replace('&amp;', '&'),
             'serviceType': 'Garage door installation', 'description': c['meta'], 'url': SITE + f'work/{c["slug"]}/',
             'areaServed': 'Baldwin, WI, western Wisconsin and Minnesota', 'provider': BUSINESS,
             'image': [SITE + f'assets/img/photos/{p["file"]}-1600.webp' for p in photos]},
            {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
                {'@type': 'Question', 'name': f['q'], 'acceptedAnswer': {'@type': 'Answer', 'text': f['a']}} for f in c['faqs']]},
        ]
        write(f'work/{c["slug"]}/index.html', page(root, home, title=c['title'], desc=c['meta'], path=f'work/{c["slug"]}/',
                                                    body=body, current='work', ld=ld))


def estimate_block(root, h):
    return (ROOT / 'partials/estimate.html').read_text().replace('{{root}}', root).replace('{{h}}', h)


def build_estimate():
    root = home = '../'
    body = estimate_block(root, 'h1').replace('class="section estimate"', 'class="section estimate estimate--page"', 1)
    write('free-estimate/index.html', page(
        root, home, title='Free Garage Door Estimate | Holldorf Garage Doors, Baldwin WI',
        desc='Get a free garage door estimate in Baldwin, WI. Answer a few quick questions about your new door, repair or opener and we’ll call you back.',
        path='free-estimate/', body=body, current='estimate', js=('main', 'estimate'),
        ld=[crumbs_ld([('Home', ''), ('Free Estimate', 'free-estimate/')])]))


def before_after():
    """Homepage before/after: drag the line to compare. Jobs come from data['before_after'];
    add a pair there and rebuild. Arrows appear once there are two or more jobs.
    Looks best when the before and after are shot from the same spot."""
    pairs = data.get('before_after', [])

    def img(p, k):
        n = p[k]
        return (f'<img class="bat__img bat__img--{k}" loading="lazy" draggable="false" src="assets/img/photos/{n}-1152.webp" '
                f'srcset="assets/img/photos/{n}-700.webp 700w, assets/img/photos/{n}-1152.webp 1152w" '
                f'sizes="(max-width: 1020px) 100vw, 600px" alt="{esc(p["alt_" + k])}" width="{p["w"]}" height="{p["h"]}">')
    slides = ''.join(
        f'\n          <div class="bat__slide" data-cap="{esc(p["caption"])}"{"" if i == 0 else " hidden"}>'
        f'{img(p, "after")}<div class="bat__before">{img(p, "before")}</div></div>' for i, p in enumerate(pairs))
    many = len(pairs) > 1
    nav = ''
    if many:
        nav = ('\n          <div class="bat__nav">'
               '\n            <button type="button" class="bat__arrow" data-step="-1" aria-label="Previous job"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15 5 8 12l7 7"/></svg></button>'
               f'\n            <span class="bat__count" aria-live="polite">1 / {len(pairs)}</span>'
               '\n            <button type="button" class="bat__arrow" data-step="1" aria-label="Next job"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="m9 5 7 7-7 7"/></svg></button>'
               '\n          </div>')
    cap = esc(pairs[0]['caption']) if pairs else ''
    return (f'      <figure class="bat" data-reveal>\n'
            f'        <div class="bat__frame" style="--x:50%">{slides}\n'
            '          <span class="bat__tag bat__tag--before" aria-hidden="true">Before</span>\n'
            '          <span class="bat__tag bat__tag--after" aria-hidden="true">After</span>\n'
            '          <div class="bat__line" aria-hidden="true"><span class="bat__knob"><svg viewBox="0 0 24 24"><path d="M9 6 3 12l6 6M15 6l6 6-6 6"/></svg></span></div>\n'
            '          <input class="bat__range" type="range" min="0" max="100" step="0.5" value="50" aria-label="Drag to compare before and after">\n'
            '        </div>\n'
            f'        <div class="bat__bar">{nav}\n'
            f'          <figcaption class="bat__cap">{cap}</figcaption>\n'
            '          <span class="bat__hint" aria-hidden="true">Drag to compare</span>\n'
            '        </div>\n'
            '      </figure>')

def build_index():
    p = ROOT / 'index.html'
    s = p.read_text()
    blocks = {
        'sprite': SPRITE, 'header': header('', ''), 'work': home_work(), 'estimate': estimate_block('', 'h2'),
        'footer': footer('', '') + f'\n\n<script src="assets/js/builder.js?v={VERSION}" defer></script>\n<script src="assets/js/main.js?v={VERSION}" defer></script>\n<script src="assets/js/estimate.js?v={VERSION}" defer></script>',
        'hero-drawing': hero_svg(),
        'intro-badge': '<img class="di-logo" src="assets/img/logo-800.webp" srcset="assets/img/logo-400.webp 400w, assets/img/logo-800.webp 800w" sizes="(max-width: 700px) 70vw, 440px" alt="" width="800" height="656" fetchpriority="high" decoding="async">',
        'before-after': before_after(),
    }
    for name, content in blocks.items():
        pat = re.compile(r'(<!-- BUILD:%s -->).*?(<!-- /BUILD:%s -->)' % (re.escape(name), re.escape(name)), re.S)
        assert pat.search(s), name
        sep = '' if name in ('hero-drawing', 'intro-badge') else '\n'
        s = pat.sub(lambda m: m.group(1) + sep + content + sep + m.group(2), s)
    s = re.sub(r'href="assets/css/site\.css(\?v=\d+)?"', f'href="assets/css/site.css?v={VERSION}"', s)
    if '<link rel="canonical"' not in s:
        s = s.replace('<meta name="theme-color"', f'<link rel="canonical" href="{SITE}">\n<meta property="og:url" content="{SITE}">\n<meta name="theme-color"', 1)
    s = s.replace('<meta property="og:image" content="assets/img/share-card-2.jpg">', f'<meta property="og:image" content="{SITE}assets/img/share-card-2.jpg">')
    if 'og:image:width' not in s:
        s = s.replace(f'<meta property="og:image" content="{SITE}assets/img/share-card-2.jpg">', f'<meta property="og:image" content="{SITE}assets/img/share-card-2.jpg">\n' + OG_TAGS, 1)
    p.write_text(s)
    print('wrote index.html')


LEGAL = [
    ('privacy-policy', 'Privacy Policy', 'How Holldorf Garage Doors handles the information you share on this website, including estimate requests, and how to reach us with privacy questions.', [
        ('What we collect', 'If you send an estimate request, we receive what you enter: your name, phone number, email address, town, and the details about your door. If you call or email us, we also have what you share with us there.'),
        ('How we use it', 'We use it to call or email you back, prepare your estimate and schedule your work. We do not sell your information.'),
        ('How it reaches us', 'Estimate requests come to us by email. An email or form service may carry the message on our behalf, and it handles that message under its own privacy policy.'),
        ('Maps, fonts and links', 'This site shows a Google map and uses Google Fonts, so your browser connects to Google when you visit. Google may collect information such as your IP address, and the map may set cookies. We also link to our Facebook page. Google and Facebook handle that information under their own privacy policies.'),
        ('Your choices', 'You can ask what information we have about you, or ask us to correct or delete it, by calling or emailing us.'),
        ('Changes', 'If we change how we handle your information, we will update this page.'),
    ]),
    ('terms', 'Terms &amp; Conditions', 'Terms for using the Holldorf Garage Doors website, including how online estimate requests, the Door Builder and repair tips work.', [
        ('Using this site', 'This site is here to give you information about our products and services. We work to keep it accurate, but products, finishes and availability can change without notice.'),
        ('Estimate requests', 'Sending a request through this site starts a conversation. It is not a quote, a booked appointment or a contract. Pricing and scheduling are set once we have talked with you and agreed on the work.'),
        ('Door Builder', 'The Door Builder is an illustration to help you picture a door. Actual styles, colors, sizes and windows depend on the door you order.'),
        ('Repair tips', 'The repair information on this site is general. Garage door springs and cables are under high tension and can cause serious injury. If you are not sure, leave the door alone and call us.'),
        ('Photos and content', 'The text, photos and logo on this site belong to Holldorf Garage Doors or are used with permission. Please do not reuse them without asking.'),
        ('Other websites', 'We link to other sites, such as Facebook and Google Maps. We are not responsible for what is on them.'),
        ('Changes', 'We may update these terms. The current version is always on this page.'),
    ]),
]


def build_legal():
    root = home = '../'
    for slug, h1, desc, sections in LEGAL:
        name = h1.replace('&amp;', '&')
        secs = ''.join(f'<h2>{t}</h2><p>{x}</p>' for t, x in sections)
        body = f'''  <section class="section legal">
    <div class="wrap legal__in">
      {crumbs_nav([('Home', home), (name, '')])}
      <h1>{h1}</h1>
      <p class="legal__date">Last updated December 29, 2026</p>
      {secs}
      <h2>Contact</h2>
      <p>Holldorf Garage Doors LLC, Baldwin, WI 54002<br><a href="tel:{TEL}">{PHONE}</a><br><a href="mailto:{EMAIL}">{EMAIL}</a></p>
    </div>
  </section>'''
        write(f'{slug}/index.html', page(root, home, title=f'{name} | Holldorf Garage Doors', desc=desc, path=f'{slug}/', body=body,
                                         ld=[crumbs_ld([('Home', ''), (name, f'{slug}/')])]))


def build_seo():
    urls = [''] + ['work/'] + [f'work/{c["slug"]}/' for c in CATS] + ['free-estimate/', 'privacy-policy/', 'terms/']
    today = time.strftime('%Y-%m-%d')
    body = ''.join(f'\n  <url><loc>{SITE}{u}</loc><lastmod>{today}</lastmod></url>' for u in urls)
    write('sitemap.xml', f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{body}\n</urlset>\n')
    write('robots.txt', f'User-agent: *\nAllow: /\nDisallow: /thank-you.html\n\nSitemap: {SITE}sitemap.xml\n')


if __name__ == '__main__':
    build_index()
    build_work()
    build_estimate()
    build_legal()
    build_seo()
