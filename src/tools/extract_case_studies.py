"""One-off extraction of case-study copy from the approved v1.2 design boards.

Usage: python3 extract_case_studies.py <baseline-v1.2-folder>

Writes src/content/<slug>.sections.html (the numbered sections, word for word)
and src/content/<slug>.meta.json (header, facts, rail). The approved boards are
the source of truth; this keeps the copy byte-identical instead of retyping it.
"""
import csv, html, json, os, re, sys

base = sys.argv[1]
D = os.path.join(base, 'design')
OUT = os.path.join(os.path.dirname(__file__), '..', 'content')
blob = {}
with open(os.path.join(base, 'assets', 'asset-map-v1.2.csv')) as f:
    for row in csv.DictReader(f):
        blob[row['canvas_blob_id']] = os.path.basename(row['file']).rsplit('.', 1)[0]

def body(name):
    t = open(os.path.join(D, name + '.dc.html'), encoding='utf-8').read()
    return re.search(r'</helmet>(.*?)</x-dc>', t, re.S).group(1)

def clean(s):
    s = re.sub(r'\s(on[A-Z]\w*|ref)="\{\{[^}]*\}\}"', '', s)
    s = re.sub(r'/_blob/([0-9a-f]{32})', lambda m: '@img:' + blob[m.group(1)], s)
    s = s.replace('cursor:text', '').replace('cursor:none', '')
    return s

def sections(b):
    out = []
    for m in re.finditer(r'<section id="([^"]+)" class="sec txt"[^>]*>.*?</section>', b, re.S):
        out.append(clean(m.group(0)))
    return out

def header(b):
    h = re.search(r'<header[^>]*>(.*?)</header>', b, re.S).group(1)
    eyebrow = re.search(r'<p class="mono"[^>]*>(.*?)</p>', h, re.S).group(1)
    h1 = re.search(r'<h1[^>]*>(.*?)</h1>', h, re.S).group(1)
    lede = re.search(r'</h1><p[^>]*>(.*?)</p>|</h1>\s*<p[^>]*>(.*?)</p>', h, re.S)
    lede = lede.group(1) or lede.group(2)
    facts = re.findall(r'<dt[^>]*>(.*?)</dt><dd[^>]*>(.*?)</dd>', h, re.S)
    return dict(eyebrow=eyebrow, h1=h1, lede=lede, facts=facts)

def rail(b):
    r = re.search(r'aria-label="On this page".*?</nav>', b, re.S).group(0)
    return [(a, re.sub(r'<[^>]+>', '', t)) for a, t in re.findall(r'<a href="#([^"]+)"[^>]*>(.*?)</a>', r, re.S)]

def alt_of(b):
    m = re.search(r'<figure[^>]*>\s*<img src="[^"]*" alt="([^"]*)"', b)
    return m.group(1) if m else ''

jobs = {
    'posa': ['CaseStudy'],
    'anime-after-hours': ['CS-AAH', 'CS-AAH-2'],
    'work-force': ['CS-WF', 'CS-WF-2'],
}
for slug, boards in jobs.items():
    b0 = body(boards[0])
    secs = []
    for bd in boards:
        secs += sections(body(bd))
    meta = header(b0)
    meta['rail'] = rail(b0)
    meta['lead_alt'] = alt_of(b0)
    if slug == 'posa':
        # the unnumbered "Looking at the bigger picture" paragraph after the gallery
        m = re.search(r'<section class="sec txt"><p style="margin-top:24px">(.*?)</p></section>', b0, re.S)
        meta['after_gallery'] = m.group(1)
    if slug == 'work-force':
        lead = re.search(r'</header>(.*?)<div style="display:flex;padding', b0, re.S).group(1)
        meta['lead_pair'] = re.findall(r'<img src="/_blob/([0-9a-f]{32})" alt="([^"]*)"', lead)
        meta['lead_pair'] = [(blob[i], a) for i, a in meta['lead_pair']]
        meta['lead_captions'] = [clean(c) for c in re.findall(r'<figcaption[^>]*>(.*?)</figcaption>', lead, re.S)]
    json.dump(meta, open(os.path.join(OUT, slug + '.meta.json'), 'w'), ensure_ascii=False, indent=1)
    open(os.path.join(OUT, slug + '.sections.html'), 'w').write('\n'.join(secs) + '\n')
    print(slug, len(secs), 'sections')
