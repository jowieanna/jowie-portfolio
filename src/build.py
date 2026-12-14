#!/usr/bin/env python3
"""Static site generator for Jowie 2.0 (Approved Design Baseline v1.2).

No dependencies beyond the Python 3 standard library. Run from anywhere:

    python3 src/build.py

It reads the content collections in src/content/ (site, projects, gallery, lab)
and the case-study copy extracted word for word from the approved boards, and
writes one static HTML file per route into public/. Vercel serves public/ with
clean URLs (see vercel.json). The generated HTML is committed so the site can
be reviewed without running anything.
"""
import html
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'src')
PUB = os.path.join(ROOT, 'public')
C = json.load(open(os.path.join(SRC, 'content', 'site.json'), encoding='utf-8'))
SITE = C['site']
PROJECTS = C['projects']
BY_ID = {p['id']: p for p in PROJECTS}
LAB_FILE = os.environ.get('JOWIE_LAB_FILE', os.path.join(SRC, 'content', 'lab.json'))
LAB = json.load(open(LAB_FILE, encoding='utf-8'))
PUB = os.environ.get('JOWIE_OUT', PUB)
EXPERIMENTS = [x for x in LAB['experiments'] if x.get('published', True)]
WM_PATH = open(os.path.join(SRC, 'content', 'wordmark-path.txt')).read().strip()
CSS_V = JS_V = '1'

# Intrinsic sizes of the supplied renditions (asset-manifest.json).
IMG = {
    'posa-dashboard': (1600, 1218), 'aah-teaser-ui': (960, 600), 'aah-home': (1905, 862),
    'workforce-overview': (1600, 1328), 'workforce-mobile': (1400, 1813),
    'posa-take-order': (1440, 1024), 'posa-all-products': (1440, 1068),
    'posa-all-categories': (1440, 1068), 'posa-online-shop': (1440, 1481),
    'posa-subscription': (1440, 1916),
    # RiderPass (project files, converted for the web by the same WebP + AVIF pair)
    'rp-hero': (1600, 1000), 'rp-cover': (1380, 920), 'rp-overview': (2000, 1040),
    'rp-design-system': (1763, 1100), 'rp-quick-access': (720, 1599), 'rp-verification': (720, 1599),
    'rp-offline': (720, 1599), 'rp-checklist': (720, 1599), 'rp-expired': (720, 1599),
    'rp-reminders': (720, 1599),
}
OG_ALT = {
    'home': 'The jowie wordmark',
    'posa': 'POSA case study by Jowie: merchant dashboard',
    'aah': 'Anime After Hours case study by Jowie: home screen',
    'wf': 'Work Force case study by Jowie: admin dashboard with concept data',
    'rp': 'RiderPass case study by Jowie: home screen and a saved driver\'s licence',
}

e = html.escape


def pic(name, alt, cls='', style='', loading='lazy', extra=''):
    w, h = IMG[name]
    a = ' class="%s"' % cls if cls else ''
    s = ' style="%s"' % style if style else ''
    return ('<picture><source srcset="/images/%s.avif" type="image/avif">'
            '<img src="/images/%s.webp" alt="%s" width="%d" height="%d" loading="%s" decoding="async"%s%s%s></picture>'
            % (name, name, e(alt), w, h, loading, a, s, extra))


def wordmark(cls='wm', label=None, dots_cls=''):
    """The approved wordmark as SVG (D4): letters as one outline, tittles as two circles.
    The viewBox is the CSS em box, so 1em of font-size gives the same box as live type."""
    lab = ' role="img" aria-label="%s"' % label if label else ' aria-hidden="true"'
    return ('<svg class="%s" viewBox="0 -1723 4443 2000"%s focusable="false">'
            '<use href="#wm-glyphs" x="0" y="-1723" width="4443" height="2000"/>'
            '<circle class="wm-dot wm-j%s" cx="289.4" cy="-1353" r="170"/>'
            '<circle class="wm-dot wm-i%s" cx="3242.5" cy="-1353" r="170"/></svg>'
            % (cls, lab, dots_cls, dots_cls))


SPRITE = ('<svg width="0" height="0" style="position:absolute" aria-hidden="true" focusable="false">'
          '<symbol id="wm-glyphs" viewBox="0 -1723 4443 2000" overflow="visible"><path fill="currentColor" d="%s"/></symbol>'
          '</svg>' % WM_PATH)

TOGGLE = ('<button class="t-tog" type="button" data-theme-toggle aria-pressed="false" aria-label="Switch to dark mode" data-cursor-theme>'
          '<svg width="22" height="22" viewBox="0 0 24 24" aria-hidden="true" style="overflow:visible">'
          '<g class="t-rays" stroke="currentColor" stroke-width="1.8" stroke-linecap="round">'
          '<line x1="19.6" y1="12.0" x2="22.2" y2="12.0"/><line x1="17.4" y1="17.4" x2="19.2" y2="19.2"/>'
          '<line x1="12.0" y1="19.6" x2="12.0" y2="22.2"/><line x1="6.6" y1="17.4" x2="4.8" y2="19.2"/>'
          '<line x1="4.4" y1="12.0" x2="1.8" y2="12.0"/><line x1="6.6" y1="6.6" x2="4.8" y2="4.8"/>'
          '<line x1="12.0" y1="4.4" x2="12.0" y2="1.8"/><line x1="17.4" y1="6.6" x2="19.2" y2="4.8"/></g>'
          '<circle class="t-core" cx="12" cy="12" r="4.5" fill="var(--accent)"/>'
          '<circle class="t-bite" cx="30" cy="-4" r="6.5" fill="var(--bg)"/></svg></button>')


def head(title, desc, path, og_image=None, og_title=None, og_alt='', og_type='website', noindex=False, preload_lead=None):
    url = SITE['origin'] + path
    meta = ['<meta charset="utf-8">',
            '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">',
            '<title>%s</title>' % e(title),
            '<meta name="description" content="%s">' % e(desc) if desc else '']
    if noindex:
        meta.append('<meta name="robots" content="noindex">')
    else:
        meta += ['<link rel="canonical" href="%s">' % url,
                 '<meta property="og:type" content="%s">' % og_type,
                 '<meta property="og:site_name" content="Jowie">',
                 '<meta property="og:title" content="%s">' % e(og_title or title),
                 '<meta property="og:description" content="%s">' % e(desc),
                 '<meta property="og:url" content="%s">' % url,
                 '<meta property="og:image" content="%s%s">' % (SITE['origin'], og_image),
                 '<meta property="og:image:width" content="1200">',
                 '<meta property="og:image:height" content="630">',
                 '<meta property="og:image:alt" content="%s">' % e(og_alt),
                 '<meta name="twitter:card" content="summary_large_image">']
    meta += ['<meta name="theme-color" content="#F6F1EC" media="(prefers-color-scheme: light)">',
             '<meta name="theme-color" content="#17131A" media="(prefers-color-scheme: dark)">',
             '<link rel="icon" href="/favicon.ico" sizes="32x32">',
             '<link rel="icon" href="/favicon.svg" type="image/svg+xml">',
             '<link rel="apple-touch-icon" href="/apple-touch-icon.png">',
             '<link rel="mask-icon" href="/safari-pinned-tab.svg" color="#A3436B">',
             '<link rel="manifest" href="/site.webmanifest">',
             '<link rel="preload" href="/fonts/Fraunces-Variable.subset.woff" as="font" type="font/woff" crossorigin>',
             '<link rel="preload" href="/fonts/InstrumentSans-Variable.subset.woff" as="font" type="font/woff" crossorigin>',
             # Theme before first paint: saved choice, else the system preference.
             '<script>(function(){var d=document.documentElement,t=null;try{t=localStorage.getItem("jowie-theme")}catch(e){}'
             'if(t!=="dark"&&t!=="light")t=matchMedia("(prefers-color-scheme: dark)").matches?"dark":"light";'
             'd.classList.add("t-root","js");if(t==="dark")d.classList.add("t-dark");'
             # Splash: every fresh home load, never internal navigation; plays under Reduce Motion too (Jowie, 8 Dec).
             # Splash: every fresh homepage document load (first visit, reload, new tab, reopened tab, new session).
             # Never right after this tab was on another page of the site (a link or Back/Forward between our pages):
             # every page leaves a short note in this tab when it is left (pagehide), and the home page skips the splash
             # only when that note is fresh and the load is not a reload. Notes live in this tab only (window.name,
             # sessionStorage) and expire after 10 s, so nothing can suppress a later fresh visit.
             'var n=0;try{n=+sessionStorage.getItem("jowie-nav")||0;sessionStorage.removeItem("jowie-nav")}catch(e){}'
             'var m=/jowie-nav:(\\d+)/.exec(window.name||"");if(m){n=Math.max(n,+m[1]);window.name=window.name.replace(m[0],"")}'
             'var nt=(performance.getEntriesByType&&performance.getEntriesByType("navigation")[0]||{}).type;'
             'var internal=nt!=="reload"&&Date.now()-n<10000;'
             'if(d.getAttribute("data-page")==="home"&&!internal)d.classList.add("sp")}())</script>',
             '<link rel="stylesheet" href="/css/site.css?v=%s">' % CSS_V,
             '<script src="/js/site.js?v=%s" defer></script>' % JS_V]
    if preload_lead:
        meta.append('<link rel="preload" as="image" href="/images/%s.avif" type="image/avif" fetchpriority="high">' % preload_lead)
    return '\n'.join(m for m in meta if m)


def nav(current=None, back=None, current_is_section=False):
    """N1 persistent nav. current: 'work' | 'about' | 'lab' | None. back: project id for '← Work'."""
    def link(key, label, href):
        cur = ' aria-current="%s"' % ('location' if current_is_section else 'page') if current == key else ''
        return '<a href="%s" data-nav="%s"%s>%s<i aria-hidden="true"></i></a>' % (href, key, cur, label)
    back_link = ('<a class="nav-back mono" href="/#%s">← Work</a>' % back) if back else ''
    return ('<header class="nav" data-nav-bar><div class="nav-in wrap">'
            '<div class="nav-l"><a class="nav-wm" href="/" aria-label="jowie, home">%s</a>%s</div>'
            '<div class="nav-r"><nav class="nav-links" aria-label="Main">%s%s%s</nav>%s'
            '<button class="pill mono nav-copy" type="button" data-copy aria-describedby="copy-status">Get in touch</button>'
            '<button class="pill mono nav-menu" type="button" data-menu-open aria-haspopup="dialog" aria-controls="menu" aria-expanded="false">Menu</button>'
            '</div></div></header>'
            % (wordmark(), back_link, link('work', 'Work', '/work/' + PROJECTS[0]['slug']), link('about', 'About', '/#about'),
               link('lab', 'Lab', '/lab'), TOGGLE))


def menu_sheet(current=None):
    items = [('work', '01', 'Work', '/work/' + PROJECTS[0]['slug']), ('about', '02', 'About', '/#about'), ('lab', '03', '<em>Lab</em>', '/lab')]
    links = ''.join('<a href="%s" class="m-big" data-menu-link="%s"%s><span class="mono">%s</span>%s<i aria-hidden="true"></i></a>'
                    % (h, k, ' aria-current="page"' if k == current else '', n, lab) for k, n, lab, h in items)
    return ('<div class="menu t-night" id="menu" role="dialog" aria-modal="true" aria-label="Menu" hidden>'
            '<div class="menu-top"><a class="nav-wm" href="/" aria-label="jowie, home">%s</a>'
            '<button class="pill mono menu-close" type="button" data-menu-close aria-label="Close menu">Close ✕</button></div>'
            '<nav class="menu-links" aria-label="Main">%s</nav>'
            '<div class="menu-foot">'
            '<div class="menu-theme"><span class="mono">Theme</span><div class="seg" role="group" aria-label="Colour theme">'
            '<button type="button" data-set-theme="light" aria-pressed="true"><i aria-hidden="true"></i>Light</button>'
            '<button type="button" data-set-theme="dark" aria-pressed="false"><i aria-hidden="true"></i>Dark</button></div></div>'
            '<button class="menu-email" type="button" data-copy data-copy-short><span>%s</span><span class="mono" data-copy-label>Copy</span></button>'
            '<div class="menu-social"><a href="%s" class="sm"><span class="mono">LinkedIn ↗</span><span>%s</span></a>'
            '<a href="%s" class="sm"><span class="mono">GitHub ↗</span><span>%s</span></a></div>'
            '</div></div>'
            % (wordmark(), links, SITE['email'], SITE['linkedin'], SITE['linkedin_short'], SITE['github'], SITE['github_short']))


def live_wm(cls, eyes=False):
    """Live-type wordmark for the parts that animate letter by letter (splash, footer eyes)."""
    if eyes:
        j = '<i class="eye" data-eye="j" aria-hidden="true"><i class="hopper"><i class="pu"></i></i></i>'
        i = '<i class="eye eye-i" data-eye="i" aria-hidden="true"><i class="pu"></i></i>'
    else:
        j = '<i class="dt" style="left:58%"></i>'
        i = '<i class="dt" style="left:50%"></i>'
    return ('<span class="%s"><span class="l lj">ȷ%s</span><span class="l">o</span><span class="l">w</span>'
            '<span class="l li">ı%s</span><span class="l">e</span></span>' % (cls, j, i))


def splash_template():
    """The splash wordmark as five SVG letters (kit outlines, Fraunces 800 SOFT 100 WONK 1, -0.02em tracking).
    Same letter boxes as the live type it replaces, so the approved animation applies unchanged — but nothing
    waits for a font download, so the splash can start on first paint."""
    W = json.load(open(os.path.join(SRC, 'content', 'wordmark-letters.json'), encoding='utf-8'))
    up, top = W['upm'], W['line_top']
    out = []
    for L in W['letters']:
        cls = 'l lj' if L['ch'] == 'ȷ' else 'l li' if L['ch'] == 'ı' else 'l'
        dot = '<i class="dt"></i>' if L['ch'] in 'ȷı' else ''
        out.append('<span class="%s" style="width:%.4fem"><svg viewBox="%s %s %s %s" aria-hidden="true" focusable="false">'
                   '<path fill="currentColor" d="%s"/></svg>%s</span>'
                   % (cls, L['box'] / up, L['x'], -top, L['box'], up, L['d'], dot))
    return ('<template id="sp-tpl"><div class="sp-sheet"></div><div class="sp-mover"><span class="sp-wm">%s</span></div></template>'
            % ''.join(out))


def footer():
    return ('<footer class="foot t-night fx-bg" data-footer>'
            '<div class="foot-in wrap"><div class="foot-info fx">'
            '<div><p class="foot-name">Joanna Osigbeme</p><p class="mono foot-role">Product Designer</p></div>'
            '<div class="row"><span class="mono">Email</span><button type="button" class="foot-email" data-copy data-cursor="Copy" data-cursor-done="Copied ✓">%s</button></div>'
            '<div class="row"><span class="mono">LinkedIn</span><a href="%s" data-cursor="↗">%s</a></div>'
            '<div class="row"><span class="mono">GitHub</span><a href="%s" data-cursor="↗">%s</a></div>'
            '</div>'
            '<div class="foot-wm" role="img" aria-label="jowie" data-cursor-hide>%s</div>'
            '<p class="mono foot-toast" data-foot-toast aria-hidden="true">Copied</p>'
            '</div></footer>'
            % (SITE['email'], SITE['linkedin'], SITE['linkedin_label'], SITE['github'], SITE['github_label'],
               live_wm('lw', eyes=True)))


def page(head_html, body_cls, inner, current=None, back=None, section_nav=False):
    proj = ' data-project="%s"' % e(BY_ID[back]['name']) if back else ''
    hp = ' data-page="home"' if body_cls == 'home' else ''
    return ('<!doctype html>\n<html lang="en"%s>\n<head>\n%s\n</head>\n<body class="%s"%s>\n%s\n'
            '<a class="skip" href="#main">Skip to content</a>\n%s\n%s\n%s\n'
            '<p id="copy-status" class="sr-only" role="status" aria-live="polite"></p>\n'
            '<p id="theme-status" class="sr-only" role="status" aria-live="polite"></p>\n'
            '<div class="cursor" aria-hidden="true"><span></span></div>\n</body>\n</html>\n'
            % (hp, head_html, body_cls, proj, SPRITE, nav(current, back, section_nav), inner, menu_sheet(current)))


# ---------------------------------------------------------------- home

def teaser(p, cls):
    chip = '<span class="chip mono">Concept data</span>' if p['concept'] else ''
    img = pic(p['teaser_img'], p['teaser_alt'], 'shot', loading='eager')
    if p['id'] in ('posa', 'rp'):  # the two top cards of the desk: name and meta above the shot
        body = ('<span class="tz-head"><span class="tz-name">%s</span><span class="mono tz-meta">%s</span></span>%s'
                % (e(p['name']), e(p['teaser_meta']), img))
    else:
        body = ('<span class="tz-img">%s%s</span><span class="tz-cap"><span class="tz-name">%s</span>'
                '<span class="mono tz-meta">%s</span></span>' % (img, chip, e(p['name']), e(p['teaser_meta'])))
    return ('<div class="deal %s"><a href="#%s" class="tz" data-teaser="%s" data-cursor="See %s ↓" aria-label="%s, jump to project">%s</a></div>'
            % (cls, p['id'], p['id'], e(p['name']), e(p['name']), body))


ABOUT = [
    # (paragraph pieces) — word for word from the approved Spread board.
    [('t', "I'm a Product Designer interested in how people use technology and how businesses build products around their needs."),
     ('sp', ' '),
     ('t', "I enjoy getting into the details of a problem, "),
     ('l', 'wf', "untangling complicated workflows and figuring out how to make an experience clearer"),
     ('t', '.')],
    [('t', 'My work goes beyond designing screens.'), ('sp', ' '),
     ('l', 'posa', "I've worked with product requirements, explored feature ideas, identified gaps in user flows and collaborated with developers through implementation and testing."),
     ('sp', ' '),
     ('l', 'all', "I enjoy understanding the decisions behind a product, not just how it looks when it's finished.")],
    [('t', 'I work across design, product decisions and delivery.'), ('sp', ' '),
     ('l', 'aah', "I'm also exploring how AI and code can help me turn ideas into working products.")],
]
PILL = {'posa': ('#posa', '→ See POSA'), 'aah': ('#aah', '→ See Anime After Hours'),
        'wf': ('#wf', '→ See Work Force'), 'all': ('#work-list', '→ See all three')}


def about_html():
    ps = []
    for para in ABOUT:
        out = []
        for piece in para:
            if piece[0] == 't':
                out.append('<span class="s">%s</span>' % e(piece[1]))
            elif piece[0] == 'sp':
                out.append(' ')
            else:
                k = piece[1]
                href = '#posa' if k == 'all' else '#' + k
                desc = ' aria-describedby="%s-name"' % k if k != 'all' else ''
                out.append('<a href="%s" class="s lk" data-lit="%s"%s>%s</a>'
                           % (href, k, desc, e(piece[2])))
        ps.append('<p>%s</p>' % ''.join(out))
    tags1 = ['UX & interaction design', 'Information architecture', 'User flows', 'Visual interface design',
             'Prototyping', 'Design systems', 'Responsive experiences']
    tags2 = ['Problem exploration', 'Requirements & user stories', 'Feature ideation', 'Prioritisation support',
             'Acceptance criteria', 'QA & delivery coordination']
    tg = lambda ts: ''.join('<span class="tag">%s</span>' % e(t) for t in ts)
    return ('<aside class="about" id="about-col" aria-label="About"><div class="about-in fx">'
            '<p class="mono eyebrow">About</p>'
            '<h2 class="about-h" id="about">I like understanding how products work, and finding ways to make them work better.</h2>'
            '<div class="about-body">%s</div>'
            '<div class="bring"><p class="mono eyebrow">What I bring</p><div class="bring-grid">'
            '<div><h3>Product design</h3><p>Turning user needs, business context and complex workflows into clear, considered digital experiences.</p><div class="tags">%s</div></div>'
            '<div><h3>Product thinking &amp; delivery</h3><p>Working through product requirements, exploring feature ideas and helping translate decisions into clear tasks and deliverables.</p><div class="tags">%s</div></div>'
            '</div></div></div></aside>' % (''.join(ps), tg(tags1), tg(tags2)))


def project_unit(p):
    href = '/work/' + p['slug']
    chip = '<span class="chip mono">Concept data</span>' if p['concept'] else ''
    img = pic(p['plate_img'], p['plate_alt'], 'pan' if p['plate_pan'] else 'nopan')
    tags = ''.join('<span class="tag">%s</span>' % e(t) for t in p['tags'])
    return ('<article class="pj fx" id="%s" data-project="%s">'
            '<a href="%s" class="plate" data-cursor="Read the case study ↗" data-vt aria-label="%s, read the case study"><span class="win">%s</span>%s</a>'
            '<div class="pj-row"><span class="pj-name" id="%s-name">%s</span><span class="mono pj-meta">%s</span></div>'
            '<h3 class="pj-title">%s</h3><p class="pj-sum">%s</p><div class="tags">%s</div>'
            '<a href="%s" class="pj-read">Read the case study ↗</a></article>'
            % (p['id'], p['id'], href, e(p['name']), img, chip, p['id'], e(p['name']), e(p['meta']),
               e(p['title']), e(p['summary']), tags, href))


def lab_data():
    """The experiment map's data: one active dot per published experiment."""
    items = [{'slug': x['slug'], 'title': x['title'], 'category': x['category'],
              'href': x.get('url') or '/lab#' + x['slug']} for x in EXPERIMENTS]
    return ('<script type="application/json" class="lab-data">%s</script>'
            % json.dumps(items, ensure_ascii=False).replace('</', '<\\/'))


def lab_links(cls='sr-only'):
    if not EXPERIMENTS:
        return ''
    return ('<ul class="%s" aria-label="Lab experiments">%s</ul>'
            % (cls, ''.join('<li><a href="%s">%s · %s</a></li>' % (e(x.get('url') or '/lab#' + x['slug']), e(x['title']), e(x['category']))
                           for x in EXPERIMENTS)))


def lab_field(cls=''):
    return ('<div class="lab-field %s" data-lab-map data-cursor="+" data-cursor-plain>'
            '<canvas aria-hidden="true"></canvas><div class="lab-tip" role="status" hidden></div>%s%s</div>'
            % (cls, lab_data(), lab_links()))


def lab_band():
    featured = [x for x in EXPERIMENTS if x.get('featured')][:3]
    feat = ''
    if featured:
        feat = ('<ul class="lab-feat">%s</ul>' % ''.join(
            '<li><a href="%s"><span class="mono">%s</span><span class="lab-feat-t">%s</span></a></li>'
            % (e(x.get('url') or '/lab#' + x['slug']), e(x['category']), e(x['title'])) for x in featured))
    return ('<section class="lab fx-bg" id="lab" aria-label="The Lab"><div class="lab-in wrap">'
            '<div class="lab-intro fx"><p class="mono eyebrow">The Lab</p>'
            '<h2 class="lab-h">Things I\'m exploring.</h2>'
            '<p class="lab-p">A multidisciplinary playground for design, visual culture and technology. Exploring graphic design, branding, motion, 3D, interactive experiences and creative code.</p>'
            '<div class="lab-line"><p>Selected Work shows what I can do. The Lab shows what I\'m curious enough to explore.</p></div>'
            '%s<a class="lab-cta" href="/lab">Explore the Lab →</a></div>'
            '%s</div></section>' % (feat, lab_field('fx')))


def home():
    pg = C['pages']['home']
    P = BY_ID
    desk = ('<section class="desk" id="work" aria-label="Introduction" data-desk><div class="stage">'
            '%s%s%s'
            '<section class="intro" aria-label="Introduction card"><h1 class="intro-wm">%s</h1>'
            '<p class="mono intro-role">Product Designer</p><p class="intro-p">%s</p></section>'
            '<p class="mono avail"><i aria-hidden="true"></i>%s</p>'
            '</div></section>'
            % (teaser(P['rp'], 'd-rp') + teaser(P['posa'], 'd-posa'), teaser(P['aah'], 'd-aah'), teaser(P['wf'], 'd-wf'),
               wordmark('wm', label='jowie'), e(SITE['intro']), e(SITE['availability'])))
    spread = ('<div class="spread wrap" data-spread>%s'
              '<div class="gutter" aria-hidden="true"><i class="gd"></i><i class="gd"></i><i class="gd"></i>'
              '<span class="gd-chip mono" hidden></span></div>'
              '<section class="work" id="work-list" aria-label="Selected work"><p class="mono eyebrow fx">Selected work · %d</p>%s</section>'
              '</div>' % (about_html(), len(PROJECTS), ''.join(project_unit(p) for p in PROJECTS)))
    inner = '<main id="main" tabindex="-1">%s%s%s</main>%s%s' % (desk, spread, lab_band(), footer(), splash_template())
    h = head(pg['title'], pg['description'], '/', pg['og_image'], pg['og_title'], OG_ALT['home'], preload_lead='rp-cover')
    return page(h, 'home', inner, current='work', section_nav=True)


# ---------------------------------------------------------------- case studies

def lb_trigger(img_name, alt, set_id, idx, name, cap='', sub='', concept=False, img_cls='', img_style='', loading='lazy'):
    chip = '<span class="chip mono">Concept data</span>' if concept else ''
    data = (' data-lb="%s" data-lb-i="%d" data-lb-img="%s" data-lb-name="%s" data-lb-sub="%s" data-lb-cap="%s"%s'
            % (set_id, idx, img_name, e(name), e(sub), e(cap), ' data-lb-concept' if concept else ''))
    label = ('Open %s screen' % name) if set_id.endswith('gallery') else ('Open larger image: %s' % alt)
    return ('<button type="button" class="zi" aria-label="%s"%s>%s%s</button>'
            % (e(label), data, pic(img_name, alt, img_cls, img_style, loading), chip))


def transform_sections(sec_html, slug):
    """Turn the extracted in-text figures into lightbox triggers (D6) and image tags into <picture>."""
    n = [0]

    def fig(m):
        whole = m.group(0)
        img = re.search(r'<img src="@img:([\w-]+)" alt="([^"]*)"(?: style="([^"]*)")?>', whole)
        name, alt = img.group(1), img.group(2)
        cap = re.search(r'<figcaption class="cap"[^>]*>(.*?)</figcaption>', whole)
        cap_txt = html.unescape(cap.group(1)) if cap else ''
        concept = False  # v1.3 (Jowie): no Concept data pills anywhere
        n[0] += 1
        trig = lb_trigger(name, html.unescape(alt), '%s-fig%d' % (slug, n[0]), 0, cap_txt or html.unescape(alt),
                          concept=concept, img_cls='fig-img' + (' fig-narrow' if 'max-width:600px' in (img.group(3) or '') else ''))
        caption = '<figcaption class="cap">%s</figcaption>' % cap.group(1) if cap else ''
        return '<figure class="wide fig fx">%s%s</figure>' % (trig, caption)

    def screens(m):
        whole = m.group(0)
        n[0] += 1
        set_id = '%s-fig%d' % (slug, n[0])
        imgs = re.findall(r'<img src="@img:([\w-]+)" alt="([^"]*)" data-name="([^"]*)">', whole)
        cap = re.search(r'<figcaption class="cap"[^>]*>(.*?)</figcaption>', whole)
        trigs = ''.join(lb_trigger(name, html.unescape(alt), set_id, i, html.unescape(label), img_cls='scr-img')
                        for i, (name, alt, label) in enumerate(imgs))
        caption = '<figcaption class="cap">%s</figcaption>' % cap.group(1) if cap else ''
        return '<figure class="wide fig screens fx"><div class="scr-row">%s</div>%s</figure>' % (trigs, caption)

    sec_html = re.sub(r'<figure class="wide fig screens">.*?</figure>', screens, sec_html, flags=re.S)
    out = re.sub(r'<figure class="wide fig">.*?</figure>', fig, sec_html, flags=re.S)
    # remaining in-copy images (none expected) would fail loudly:
    assert '@img:' not in out, 'unhandled image in ' + slug
    out = out.replace('class="sec txt"', 'class="sec txt fx"')
    return out


def cs_header(meta):
    facts = ''.join('<div><dt class="mono">%s</dt><dd>%s</dd></div>' % (dt, dd) for dt, dd in meta['facts'])
    lede = '<p class="cs-lede">%s</p>' % meta['lede']
    if meta.get('lede_more'):  # a second intro paragraph (RiderPass)
        lede = '<p class="cs-lede cs-lede-a">%s</p><p class="cs-lede">%s</p>' % (meta['lede'], meta['lede_more'])
    return ('<header class="cs-head wrap"><p class="mono eyebrow">%s</p><h1 class="cs-h1">%s</h1>'
            '%s<dl class="facts f%d">%s</dl></header>'
            % (meta['eyebrow'], meta['h1'], lede, len(meta['facts']), facts))


def rail(meta):
    links = ''.join('<a href="#%s" data-rail="%s"><i aria-hidden="true"></i>%s</a>' % (a, a, e(html.unescape(t)))
                    for a, t in meta['rail'])
    return ('<nav class="rail" aria-label="On this page"><div class="rail-in"><p class="mono eyebrow">On this page</p>'
            '<div class="mono rail-links">%s</div></div></nav>' % links)


def section_bar(meta):
    links = ''.join('<a href="#%s" data-rail="%s"><span class="mono">%02d</span>%s</a>' % (a, a, i + 1, e(html.unescape(t)))
                    for i, (a, t) in enumerate(meta['rail']))
    first = meta['rail'][0]
    return ('<div class="secbar" data-secbar><div class="secbar-in wrap">'
            '<span class="mono secbar-now"><span class="secbar-n">01</span> / <span class="secbar-t">%s</span></span>'
            '<button type="button" class="pill mono secbar-btn" aria-expanded="false" aria-controls="secbar-list">Sections ▾</button>'
            '</div><i class="secbar-prog" aria-hidden="true"></i>'
            '<div class="secbar-list" id="secbar-list" hidden><div class="wrap">%s</div></div></div>'
            % (e(html.unescape(first[1])), links))


def gallery(p):
    slides = C['gallery']['posa']
    out = []
    for i, s in enumerate(slides):
        trig = lb_trigger(s['img'], s['alt'], 'posa-gallery', i, s['name'], s['cap'], s['sub'], img_cls='sl-img')
        cap = ('<figcaption><p class="mono sl-name"><span class="acc">%s</span> — %s<span class="mu">%s</span></p>%s</figcaption>'
               % (s['n'], e(s['name']), e(s['sub']), '<p class="sl-cap">%s</p>' % e(s['cap']) if s['cap'] else ''))
        out.append('<figure class="sl">%s%s</figure>' % (trig, cap))
    return ('<div class="gal-wrap fx" data-gallery>'
            '<div class="gal" role="region" aria-label="POSA screens, scroll sideways" tabindex="0" data-cursor="← drag →">%s<div class="gal-end" aria-hidden="true"></div></div>'
            '<div class="gal-ctl"><button type="button" class="circ mono" data-gal-prev aria-label="Previous screen" aria-disabled="true">←</button>'
            '<button type="button" class="circ mono" data-gal-next aria-label="Next screen">→</button>'
            '<span class="mono gal-count" aria-live="polite"><span data-gal-i>1</span> / %d</span></div></div>'
            % (''.join(out), len(slides)))


def ending(p):
    i = PROJECTS.index(p)
    total = len(PROJECTS)
    prev = PROJECTS[(i - 1) % total]
    nxt = PROJECTS[(i + 1) % total]

    def card(q, side):
        chip = '<span class="chip mono">Concept data</span>' if q['concept'] else ''
        return ('<div class="e-card e-%s" aria-hidden="true"><div class="e-card-in">%s%s</div></div>'
                % (side, pic(q['teaser_img'] if q['id'] != 'aah' else 'aah-teaser-ui', '', 'e-img'), chip))

    def edge(q, side):
        lab = '← Previous' if side == 'prev' else 'Next →'
        return ('<a href="/work/%s" class="edge edge-%s" data-edge="%s" data-cursor="%s" aria-label="%s case study: %s">'
                '<span class="mono e-lab">%s</span><span class="e-name">%s</span><span class="mono e-desc">%s</span></a>'
                % (q['slug'], side, side, '←' if side == 'prev' else '→', 'Previous' if side == 'prev' else 'Next',
                   e(q['name']), lab, e(q['name']), e(q['descriptor'])))

    def mcard(q, side):
        chip = '<span class="chip mono">Concept data</span>' if q['concept'] else ''
        lab = '← Previous' if side == 'prev' else 'Next →'
        return ('<a href="/work/%s" class="m-card m-%s" aria-label="%s case study: %s"><span class="m-thumb">%s%s</span>'
                '<span class="m-txt"><span class="mono m-lab">%s</span><span class="m-name">%s</span><span class="mono m-desc">%s</span></span></a>'
                % (q['slug'], side, 'Previous' if side == 'prev' else 'Next', e(q['name']),
                   pic(q['teaser_img'], '', 'm-img'), chip, lab, e(q['name']), e(q['descriptor'])))

    dots = ''.join('<i class="%s" title="%s"></i>' % ('on' if q is p else '', e(q['name'])) for q in PROJECTS)
    return ('<section class="ending t-night" aria-label="End of case study" data-ending>'
            '<div class="e-lines"><p class="big" aria-label="Curious by nature."><span aria-hidden="true">Cur<span class="l">ı<i class="glance"></i></span>ous by nature.</span></p>'
            '<p class="big">Always building.<i class="caret" aria-hidden="true"></i></p>'
            '<p class="e-thanks">Thanks for spending time with this project.</p></div>'
            '<div class="e-edges">%s%s</div>'
            '<div class="e-cards">%s%s</div>'
            '<div class="e-mcards">%s%s</div>'
            '<div class="e-bar wrap"><a href="/#%s" class="mono e-back">Back to all work</a>'
            '<div class="e-dots" role="img" aria-label="Case study %d of %d">%s<span class="mono">%d / %d · %s</span></div>'
            '<a href="#main" class="mono e-top" data-top>Back to top ↑</a></div>'
            '</section>'
            % (edge(prev, 'prev'), edge(nxt, 'next'), card(prev, 'prev'), card(nxt, 'next'),
               mcard(nxt, 'next'), mcard(prev, 'prev'), p['id'], p['n'], total, dots, p['n'], total, e(p['name'])))


def case_study(p):
    slug = p['slug']
    meta = json.load(open(os.path.join(SRC, 'content', slug + '.meta.json'), encoding='utf-8'))
    secs = open(os.path.join(SRC, 'content', slug + '.sections.html'), encoding='utf-8').read()
    secs = transform_sections(secs, slug)
    if p['id'] == 'wf':
        figs = []
        for i, ((img, alt), cap) in enumerate(zip(meta['lead_pair'], meta['lead_captions'])):
            figs.append('<figure class="lead-fig">%s<figcaption class="cap">%s</figcaption></figure>'
                        % (lb_trigger(img, alt, 'wf-lead', i, html.unescape(re.sub('<[^>]+>', '', cap)), concept=False,
                                      img_cls='lead-img', loading='eager'), cap))
        lead = '<div class="lead lead-pair wrap">%s</div>' % ''.join(figs)
    else:
        lead = ('<figure class="lead wrap"><div class="lead-plate">%s</div></figure>'
                % lb_trigger(p['lead_img'], meta['lead_alt'] and html.unescape(meta['lead_alt']), slug + '-lead', 0,
                             html.unescape(meta['lead_alt']), img_cls='lead-img', loading='eager'))
    if p['id'] == 'posa':
        # Sections 01–05, then the gallery (full bleed to the right), then 06–08.
        parts = re.split(r'(?=<section id="system")', secs)
        body = ('<div class="cs-cols wrap">%s<div class="cs-text">%s</div></div>%s'
                '<div class="cs-cols wrap cs-after"><div class="rail-space"></div><div class="cs-text">'
                '<section class="sec txt fx"><p class="after-gal"><b>%s</b>%s</p></section>%s</div></div>'
                % (rail(meta), parts[0], gallery(p), *re.match(r'<b[^>]*>(.*?)</b>(.*)', meta['after_gallery'], re.S).groups(), parts[1]))
    else:
        body = '<div class="cs-cols wrap">%s<div class="cs-text">%s</div></div>' % (rail(meta), secs)
    inner = ('<main id="main" tabindex="-1" class="cs cs-%s">%s%s%s%s</main>%s'
             % (p['id'], cs_header(meta), lead, section_bar(meta), body, ending(p)))
    h = head(p['page_title'], p['description'], '/work/' + slug, p['og_image'], p['og_title'], OG_ALT[p['id']],
             og_type='article', preload_lead=p['lead_img'])
    return page(h, 'case', inner, current='work', back=p['id'])


# ---------------------------------------------------------------- /lab

def lab_entry(x, i):
    c = x.get('cover') or {}
    href = x.get('url')
    img = ''
    if c.get('src'):
        img = ('<img src="%s" alt="%s" width="%s" height="%s" loading="%s" decoding="async">'
               % (e(c['src']), e(c.get('alt', '')), c.get('width', ''), c.get('height', ''), 'eager' if i < 2 else 'lazy'))
    title = e(x['title'])
    if href:
        ext = href.startswith('http')
        title = '<a href="%s"%s>%s%s</a>' % (e(href), ' rel="noopener"' if ext else '', title, ' ↗' if ext else '')
    meta = ' · '.join(e(v) for v in (x['category'], x.get('format', ''), str(x.get('year', ''))) if v)
    return ('<article class="lx lx-%s fx" id="%s" data-cat="%s"><figure class="lx-fig">%s</figure>'
            '<div class="lx-txt"><p class="mono lx-meta">%s</p><h2 class="lx-t">%s</h2><p class="lx-sum">%s</p></div></article>'
            % (e(x.get('size', 'm')), e(x['slug']), e(x['category']), img, meta, title, e(x.get('summary', ''))))


def lab_page():
    pg = C['pages']['lab']
    head_block = ('<header class="lp-head wrap"><div class="lp-intro">'
                  '<p class="mono eyebrow">%s</p><h1 class="lp-h">%s</h1><p class="lp-p">%s</p>%s</div>'
                  '%s</header>')
    if EXPERIMENTS:
        cats = [c for c in LAB['categories'] if any(x['category'] == c for x in EXPERIMENTS)]
        filters = ''
        if len(cats) > 1:
            filters = ('<div class="lp-filters" role="group" aria-label="Filter by category">'
                       '<button type="button" class="tag" data-filter="" aria-pressed="true">All</button>%s</div>'
                       % ''.join('<button type="button" class="tag" data-filter="%s" aria-pressed="false">%s</button>' % (e(c), e(c)) for c in cats))
        top = head_block % ('The Lab · %d experiment%s' % (len(EXPERIMENTS), '' if len(EXPERIMENTS) == 1 else 's'),
                            'Things I\'m exploring.',
                            'A multidisciplinary playground for design, visual culture and technology. Exploring graphic design, branding, motion, 3D, interactive experiences and creative code.',
                            filters, lab_field('lp-map'))
        body = '<section class="lp-grid wrap" aria-label="Experiments">%s</section>' % ''.join(lab_entry(x, i) for i, x in enumerate(EXPERIMENTS))
    else:
        cats = ''.join('<li class="tag">%s</li>' % e(c) for c in LAB['categories'])
        top = head_block % ('<i class="status-dot" aria-hidden="true"></i>The Lab is warming up',
                            'Something interesting is taking shape.',
                            'This is where experiments, unexpected ideas and creative explorations will live. I\'m currently putting the first collection together.',
                            '<div class="lp-soon"><p class="mono eyebrow">On the workbench</p><ul class="tags lp-cats">%s</ul>'
                            '<p class="lp-close">Come back soon. The interesting stuff is on its way.</p>'
                            '<a class="text-link" href="/#work">Meanwhile, see selected work</a></div>' % cats,
                            lab_field('lp-map lp-warm'))
        body = ''
    inner = '<main id="main" tabindex="-1" class="lp%s">%s%s</main>%s' % ('' if EXPERIMENTS else ' lp-empty', top, body, footer())
    h = head(pg['title'], pg['description'], '/lab', pg['og_image'], 'The Lab · Things I\'m exploring', 'The Lab by Jowie')
    return page(h, 'labpage', inner, current='lab')


# ---------------------------------------------------------------- 404

def not_found():
    inner = ('<main id="main" tabindex="-1" class="nf"><div class="cs-head wrap fx">'
             '<p class="mono eyebrow"><i class="status-dot" aria-hidden="true"></i>Error 404</p>'
             '<h1 class="cs-h1">Page not found.</h1>'
             '<p class="cs-lede">The page you\'re looking for doesn\'t exist or has moved.</p>'
             '<p class="nf-links"><a class="text-link" href="/">Back to home</a><a class="text-link" href="/#work">See selected work</a></p>'
             '</div></main>%s' % footer())
    h = head('Page not found — Jowie', '', '/404', noindex=True)
    return page(h, 'notfound', inner)


def write(rel, s):
    path = os.path.join(PUB, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(s)
    print('wrote', rel, len(s))


def guard(home_html):
    """Fail the build if the approved splash could be silently lost."""
    js = open(os.path.join(ROOT, 'public', 'js', 'site.js'), encoding='utf-8').read()
    css = open(os.path.join(ROOT, 'public', 'css', 'site.css'), encoding='utf-8').read()
    checks = {
        'home marked as home': 'data-page="home"' in home_html,
        'splash bootstrap in <head>': 'd.classList.add("sp")' in home_html and 'jowie-nav' in home_html,
        'splash builder in site.js': "s.className = 'splash'" in js and 'sp-wm' in js,
        'internal-link hand-off in site.js': "'jowie-nav'" in js and "'pagehide'" in js,
        'Back/Forward type alone never skips the splash': 'back_forward' not in home_html,
        'splash styles in site.css': '.sp-sheet' in css and '@keyframes sp-toNav' in css,
        'no "seen" memory for the splash': 'jowie-splash' not in home_html and 'jowie-splash' not in js,
        'automatic scroll never skips the splash': "'keydown', 'scroll']" not in js,
        'splash template in the home page': 'id="sp-tpl"' in home_html and '<svg viewBox=' in home_html.split('id="sp-tpl"')[1],
        'splash starts on first paint on the real site': 'framed' in js and "getElementById('sp-tpl')" in js,
    }
    bad = [k for k, ok in checks.items() if not ok]
    if bad:
        raise SystemExit('splash guard failed: ' + ', '.join(bad))


if __name__ == '__main__':
    h = home()
    guard(h)
    write('index.html', h)
    for p in PROJECTS:
        write('work/%s.html' % p['slug'], case_study(p))
    write('lab.html', lab_page())
    routes = ['/'] + ['/work/' + p['slug'] for p in PROJECTS] + ['/lab']
    write('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
          + ''.join('  <url><loc>%s%s</loc></url>\n' % (SITE['origin'], r if r != '/' else '/') for r in routes) + '</urlset>\n')
    write('robots.txt', 'User-agent: *\nAllow: /\n\nSitemap: %s/sitemap.xml\n' % SITE['origin'])
    write('404.html', not_found())
