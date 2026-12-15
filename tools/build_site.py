"""Builds the site's pages from its content.

The words come from classic/index.html (the old single-page site; sections are copied as they are, nothing
is rewritten) and the programs from data.js. This writes grad.html, law.html, jobs.html, guides.html, one
guide-*.html per guide, programs.html, about.html, plans.js (the year-by-year timelines as data) and
oldlinks.js (where links from the old site go) into the site's root. The home page (index.html) and the
handout are written by hand. Run it after content changes:  python tools/build_site.py
"""
import html as H
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HERE = ROOT  # pages are written to the site's root
SRC = open(os.path.join(ROOT, 'classic', 'index.html'), encoding='utf-8').read()
SRC = re.sub(r'</?qc\b[^>]*>', '', SRC)  # <qc> tags mark Queens College-only text for the general edition; this site keeps the text
DATA = open(os.path.join(ROOT, 'data.js'), encoding='utf-8').read()
a = DATA.index('window.PROGRAMS = ') + len('window.PROGRAMS = ')
PROGRAMS, _ = json.JSONDecoder().raw_decode(DATA[a:])
UPDATED = re.search(r'window.UPDATED = "([0-9-]+)"', DATA).group(1)
b = DATA.index('window.ALIASES = ') + len('window.ALIASES = ')
ALIASES, _ = json.JSONDecoder().raw_decode(DATA[b:])
PIDS = {p['id'] for p in PROGRAMS}
UP = ''  # from the pages to the site's root
CREDITS = json.load(open(os.path.join(HERE, 'assets', 'credits.json'), encoding='utf-8'))

# ---------------------------------------------------------------- guides and where every old link goes
# (id, file, title, one line, path) — path is grad, law or both
GUIDES = [
    ('g-howto', 'guide-how-to-use.html', 'How to use this site', 'Five steps through the site, and what to do with only ten minutes', 'both'),
    ('g-start', 'guide-start-graduate.html', 'Start here: graduate school', 'Ground rules for funded programs, and the first things to do', 'grad'),
    ('g-glossary', 'guide-glossary.html', 'Glossary', 'Plain-English meanings of the terms you will see, from predoc to the LSAT', 'both'),
    ('l-start', 'guide-start-law.html', 'Start here: law school', 'Three ground rules for pre-law students', 'law'),
    ('g-social', 'guide-professors.html', 'Talk to your professors', 'Office hours, and an email you can copy', 'both'),
    ('g-pair', 'guide-pair-your-major.html', 'Pair your major', 'Minors and second majors that open doors', 'grad'),
    ('g-writing', 'guide-writing.html', 'Writing well', 'Papers, policy memos, clear writing, books, videos and AI', 'both'),
    ('g-methods', 'guide-methods.html', 'Methods and skills', 'Statistics, R and the courses that teach them', 'grad'),
    ('l-qc', 'guide-qc-prelaw.html', 'QC and CUNY pre-law resources', 'Pre-law advising, the Legal Studies minor and clubs', 'law'),
    ('l-research', 'guide-prelaw-research.html', 'Research as a pre-law student', 'Honors theses and faculty research', 'law'),
    ('g-rbsi', 'guide-rbsi.html', 'Notes from RBSI', 'First-hand notes from the Ralph Bunche Summer Institute', 'grad'),
    ('g-help', 'guide-statements.html', 'Statements, help and AI', 'Who reads your statement, and where AI fits', 'both'),
    ('g-letters', 'guide-letters.html', 'Recommendation letters', 'How to ask, with a sample email', 'both'),
    ('g-apply', 'guide-applying.html', 'Applying to PhD programs', 'Fees, waivers, the GRE and the rest of the file', 'grad'),
    ('g-visit', 'guide-phd-visits.html', 'PhD visit programs', 'Funded campus visits; apply the summer before senior year', 'grad'),
    ('l-lsat', 'guide-lsat.html', 'LSAT and fees', 'Test dates, costs and the fee waiver', 'law'),
    ('g-samples', 'guide-resume-cv.html', 'Sample résumé and CV', 'Copy the structure, not the content', 'grad'),
    ('l-sample', 'guide-law-resume.html', 'Sample law school résumé', 'Hours per week, interests, no objective', 'law'),
    ('l-gap', 'guide-gap-years.html', 'Gap years', 'Most law students worked first', 'law'),
    ('g-funding', 'guide-scholarships.html', 'Scholarships and funding', "QC's own application, national awards and study abroad", 'both'),
    ('g-fields', 'guide-journalism-nonprofits-government.html', 'Journalism and public service', 'Paid internships and fellowships outside graduate school', 'both'),
    ('g-search', 'guide-job-search.html', 'Job search tools and AI', 'HireQC, free certificates and job alerts', 'both'),
    ('g-network', 'guide-network.html', 'Building a network', 'Professors, the career center and NYC events', 'both'),
    ('g-politics', 'guide-politics-campaigns.html', 'Politics and campaigns', 'Campaign jobs, party internships, poll work and New York election dates', 'both'),
    ('g-campus', 'guide-getting-involved.html', 'Getting involved on campus', 'Clubs, student government, leadership and honor societies', 'both'),
    ('g-present', 'guide-presenting-research.html', 'Presenting your research', 'Undergraduate conferences and journals that take student papers', 'both'),
    ('g-intl', 'guide-international-affairs.html', 'International affairs', 'The Foreign Service, the UN, master\'s degrees and how to get there', 'both'),
    ('g-teach', 'guide-teaching.html', 'Teaching social studies', 'Certification at Queens College, other routes and pay', 'grad'),
    ('g-pay', 'guide-paying-for-school.html', 'Paying for school', 'Graduate and law school: new loan limits, loan forgiveness and ways to pay less', 'both'),
    ('g-dual', 'guide-dual-degrees.html', 'Dual degrees', 'Law plus policy or international affairs, in four years instead of five', 'both'),
    ('g-daca', 'guide-undocumented-daca.html', 'Undocumented and DACA', 'Help at QC and CUNY, paying for school, work and the bar', 'both'),
    ('g-transfer', 'guide-transfer-working.html', 'Transfer and working students', 'Transfer credits, work-study, flexible courses and internships for credit', 'both'),
    ('g-support', 'guide-support.html', 'Support on campus', 'Counseling, food, emergency money, disability services and more', 'both'),
    ('g-ai', 'guide-ai.html', 'Using AI the right way', 'A helper and a proofreader, never the writer', 'both'),
    ('g-jobs', 'guide-jobs.html', 'Jobs you can get', 'Common first jobs for political science majors, what they ask for and what they pay', 'both'),
]
GROUPS = [
    ('start', 'Start here', ['g-howto', 'g-start', 'l-start', 'g-glossary']),
    ('ready', 'Get ready', ['g-social', 'g-campus', 'g-pair', 'g-methods', 'g-writing', 'l-qc', 'l-research', 'g-present', 'g-rbsi']),
    ('apply', 'Apply', ['g-help', 'g-letters', 'g-apply', 'g-visit', 'l-lsat', 'g-samples', 'l-sample', 'l-gap', 'g-dual']),
    ('careers', 'Jobs and careers', ['g-jobs', 'g-fields', 'g-politics', 'g-intl', 'g-teach', 'g-search', 'g-ai', 'g-network']),
    ('money', 'Paying for it', ['g-pay', 'g-funding']),
    ('support', 'Support and your situation', ['g-daca', 'g-transfer', 'g-support']),
]
# Search-result titles for guides, where the short title alone is too vague (the page heading stays the short title).
GUIDE_TITLE = {
    'g-start': 'Start here: graduate school',
    'l-gap': 'Gap years before law school',
    'l-lsat': 'LSAT dates, costs and fee waivers',
    'g-visit': 'PhD visit programs for undergraduates',
    'g-apply': 'Applying to political science PhD programs',
    'g-samples': 'Sample résumé and academic CV',
    'g-letters': 'How to ask for a recommendation letter',
    'g-social': 'How to talk to your professors',
    'g-intl': 'Careers in international affairs and the Foreign Service',
    'g-politics': 'Jobs in politics and campaigns',
    'g-teach': 'How to become a social studies teacher',
    'g-pay': 'Paying for graduate school and law school',
    'g-fields': 'Journalism, nonprofit and government internships',
    'g-jobs': 'Jobs with a political science degree',
    'l-qc': 'Queens College and CUNY pre-law resources',
    'g-pair': 'Minors and second majors to pair with political science',
    'g-methods': 'Statistics and R for political science students',
    'g-daca': 'Undocumented and DACA students: school and work',
    'g-search': 'Job search tools and AI for students',
    'g-present': 'Presenting undergraduate research: conferences and journals',
}
# Search-result descriptions for guides (the one-line text above is shown on the site).
GUIDE_DESC = {
    'guide-how-to-use.html': 'How to use this site in five steps: pick your goal and year, read your path, find opportunities, save them and set reminders. Includes a ten-minute route.',
    'guide-start-graduate.html': "Graduate school for Queens College political science majors: three ground rules for funded PhDs and policy master's programs, and the first steps to take.",
    'guide-glossary.html': 'Glossary of graduate school and law school terms in plain English, from predoc, PhD, MPP and MPA to the LSAT, with links to the pages that explain each.',
    'guide-start-law.html': 'Law school starting point for Queens College students: free pre-law programs, NYC internships, scholarships and LSAT logistics, plus three ground rules.',
    'guide-professors.html': 'How to talk to professors: office hours, an email you can copy, and why helping with research in any department, not only political science, counts.',
    'guide-pair-your-major.html': 'Minors and second majors to pair with political science, such as philosophy, history and urban studies, and which questions each one helps you study.',
    'guide-writing.html': 'Writing well for class papers, policy memos and applications: Writing Center help in Kiely Hall, writing-intensive courses, books, videos and AI use.',
    'guide-methods.html': 'Statistics and R for political science students: Queens College courses like PSCI 200 and DATA 205, free self-study sources and summer methods programs.',
    'guide-qc-prelaw.html': 'Pre-law advising, the Legal Studies minor, clubs and scholarships at Queens College and CUNY, and which research programs turn away law-bound students.',
    'guide-prelaw-research.html': 'Research as a pre-law student: honors theses, methods courses, faculty research work and data jobs at legal groups that build your law school application.',
    'guide-rbsi.html': 'First-hand notes on the Ralph Bunche Summer Institute from a Queens College student who attended, covering applying, the program and what came after.',
    'guide-statements.html': 'Statement of purpose help: choosing programs that fit, who to ask for feedback at Queens College, and why AI should proofread your draft, not write it.',
    'guide-letters.html': 'Recommendation letters: how to ask professors or supervisors, when to ask before the deadline, what to send in one email, and a sample email to copy.',
    'guide-applying.html': 'Applying to political science PhD programs: deadlines, application fees from $75 to $125, which programs waive them, the GRE and the rest of the file.',
    'guide-phd-visits.html': 'PhD visit programs that pay for campus trips, hotels and meals, and when to apply (the summer before senior year), plus fee waivers if you miss them.',
    'guide-lsat.html': 'LSAT fee waiver, 2026-27 test dates, registration deadlines and what the LSAT, CAS and school reports cost, with tips on when to apply for a waiver.',
    'guide-resume-cv.html': 'Sample one-page résumé and academic CV for a political science student, with advice on which to use for jobs, PhD programs, predocs and research programs.',
    'guide-law-resume.html': 'Sample law school résumé for a political science major, showing hours per week for jobs, an interests line, no objective statement and legal experience.',
    'guide-gap-years.html': 'Gap year before law school: why most law students worked first, how that work can shape your personal statement, and keeping letters and the LSAT on track.',
    'guide-scholarships.html': 'Scholarships and funding at Queens College: the General Application each semester, national awards through Honors and Scholarships, and study abroad aid.',
    'guide-journalism-nonprofits-government.html': 'Paid journalism, nonprofit and government internships and fellowships for students not heading straight to graduate school, including NYPIRG and City Year.',
    'guide-job-search.html': 'Job search tools for students: HireQC on Handshake, résumé reviews, free certificates, job simulations, micro-internships and job alerts, plus AI tips.',
    'guide-network.html': 'Building a professional network in New York City: asking professors, using the career center, going to events and career fairs, and following up by email.',
    'guide-politics-campaigns.html': 'Campaign jobs, party internships and poll work for students, what field organizers do, and how to get started in New York elections, whatever your party.',
    'guide-getting-involved.html': 'Getting involved at Queens College: clubs on UKnighted, Model United Nations, student government, leadership roles and honor societies for applications.',
    'guide-presenting-research.html': 'Presenting undergraduate research: preparing a paper and abstract, and conferences and journals at Queens College, CUNY and beyond that take student work.',
    'guide-international-affairs.html': "International affairs careers: Foreign Service, United Nations, think tanks, the International Politics track at Queens College and master's degrees.",
    'guide-teaching.html': 'Becoming a social studies teacher with a political science major: certification at Queens College, NYC Teaching Fellows and other routes.',
    'guide-paying-for-school.html': "Paying for graduate and law school: funded PhDs, the new federal loan limits, loan forgiveness and ways to lower the cost of a master's degree.",
    'guide-dual-degrees.html': "Dual degrees pairing law school with a policy or international affairs master's, such as JD/MPA programs, finished in four years instead of five.",
    'guide-undocumented-daca.html': 'Support for undocumented and DACA students at Queens College and CUNY: immigrant student services, free legal help, paying for school and work rules.',
    'guide-transfer-working.html': 'Transfer and working students at Queens College: credit evaluation, transfer advising, work-study, flexible courses and internships for credit.',
    'guide-support.html': 'Campus support at Queens College: free counseling, crisis lines, the Knights Table food pantry, emergency grants and disability services for students.',
    'guide-ai.html': "Using AI in a job search: how it helps with LinkedIn and Handshake profiles, finding jobs and interview practice, and why it shouldn't write applications.",
    'guide-jobs.html': 'Common first jobs for political science majors, such as legislative aide, with what each does, what employers ask for and typical pay in New York.',
}
G = {g[0]: g for g in GUIDES}
DEGREES = [
    ('phd', 'PhD', 'g-phd', ['g-phd-about', 'g-phd-fields'], 'g-timeline'),
    ('predoc', 'Predoc', 'g-predoc', ['g-predoc-about', 'g-predoc-reqs', 'g-predoc-writing'], 'g-predoc-timeline'),
    ('mpp', 'MPP', 'g-mpp', ['g-mpp-about'], 'g-mpp-timeline'),
    ('mpa', 'MPA', 'g-mpa', ['g-mpa-about'], 'g-mpa-timeline'),
    ('ma', 'MA', 'g-ma', ['g-ma-about'], 'g-ma-timeline'),
]
LINKS = {
    'home': './', 'grad': 'grad.html', 'law': 'law.html', 'about': 'about.html', 'opportunities': 'programs.html',
    'all-db': 'programs.html', 'g-opps': 'programs.html?degree=grad', 'g-opps-db': 'programs.html?degree=grad',
    'l-opps': 'programs.html?degree=jd', 'l-opps-db': 'programs.html?degree=jd', 'l-jd-db': 'programs.html?degree=jd',
    'g-degrees': 'grad.html#degrees', 'g-years': 'grad.html#path', 'l-years': 'law.html#path', 'l-jd': 'law.html#path',
    'g-guides': 'guides.html', 'g-ready': 'guides.html#ready', 'g-applying': 'guides.html#apply', 'g-money': 'guides.html#careers',
    'l-guides': 'guides.html', 'l-ready': 'guides.html#ready', 'l-applying': 'guides.html#apply',
    'l-path': 'law.html#takes', 'l-fields': 'law.html#fields', 'l-timeline': 'law.html#path',
}
for gid, f, *_ in GUIDES:
    LINKS[gid] = f
for key, name, fold, secs, plan in DEGREES:
    LINKS[fold] = 'grad.html?degree=%s#degrees' % key
    LINKS[plan] = 'grad.html?degree=%s#path' % key
    LINKS['g-%s-db' % key] = 'programs.html?degree=%s' % key
    for s in secs:
        LINKS[s] = 'grad.html?degree=%s#%s' % (key, s)
MISSING = set()


def link_for(target, dtype=''):
    pid = ALIASES.get(target, target)
    if pid in PIDS:
        return 'programs.html#' + pid
    url = LINKS.get(target)
    if url is None:
        MISSING.add(target)
        return '#' + target
    if dtype and url.startswith('programs.html'):
        url += ('&' if '?' in url else '?') + 'type=' + dtype
    return url


def relink(s):
    def tag(m):
        t = m.group(0)
        hm = re.search(r'href="#([^"]+)"', t)
        if not hm:
            return t
        dm = re.search(r'data-type="([^"]+)"', t)
        qm = re.search(r'data-q="([^"]+)"', t)
        om = re.search(r'data-open="1"', t)
        t = re.sub(r'\s(data-type|data-go|data-q|data-open)="[^"]*"', '', t)
        url = link_for(hm.group(1), dm.group(1) if dm else '')
        if qm and url.startswith('programs.html'):
            url += ('&' if '?' in url else '?') + 'q=' + qm.group(1)
        if om and url.startswith('programs.html'):
            url += ('&' if '?' in url else '?') + 'open=1'
        return t.replace(hm.group(0), 'href="%s"' % H.escape(url, quote=True))
    return re.sub(r'<a\b[^>]*>', tag, s)


def section(sid):
    i = SRC.index('<section id="%s"' % sid)
    i = SRC.index('>', i) + 1
    j = SRC.index('</section>', i)
    inner = SRC[i:j]
    m = re.search(r'\s*<div class="sh"><h2>(.*?)</h2></div>', inner)
    title = re.sub('<[^>]+>', '', m.group(1)) if m else ''
    if m:
        inner = inner[:m.start()] + inner[m.end():]
    inner = inner.replace('<div class="sheet"', '<div data-ui class="sheet"')
    inner = inner.replace('href="../downloads/', 'href="' + UP + 'downloads/')  # classic/ links up to the sample files
    return title, relink(inner).strip()


def demote(s):
    """Headings inside a section sit one level under the section's own title."""
    s = re.sub(r'<h4\b', '<h5', s).replace('</h4>', '</h5>')
    s = re.sub(r'<h3\b', '<h4', s).replace('</h3>', '</h4>')
    return s


# ---------------------------------------------------------------- the year-by-year plans as data
def plans():
    out = {}
    for key, sid in [('phd', 'g-timeline'), ('predoc', 'g-predoc-timeline'), ('mpp', 'g-mpp-timeline'),
                     ('mpa', 'g-mpa-timeline'), ('ma', 'g-ma-timeline'), ('jd', 'l-timeline')]:
        _, inner = section(sid)
        rows = []
        for li in re.findall(r'<li class="plan-yr[^"]*">(.*?)\n    </li>', inner, re.S):
            head = re.search(r'<div class="plan-head"><h3>(.*?)</h3><p>(.*?)</p>(?:<span class="plan-tag">(.*?)</span>)?</div>', li)
            terms = []
            for tn, ul in re.findall(r'<div class="term"><p class="term-name">(.*?)</p><ul>(.*?)</ul></div>', li):
                terms.append({'name': tn, 'items': re.findall(r'<li>(.*?)</li>', ul)})
            rows.append({'label': head.group(1), 'focus': head.group(2), 'tag': head.group(3) or '', 'terms': terms})
        assert rows, sid
        out[key] = rows
    return out


# ---------------------------------------------------------------- page frame
def credits_line():
    return 'Photos (shown in black and white), via Wikimedia Commons: ' + '; '.join(
        '<a href="%s">%s</a> by %s, %s' % (H.escape(c['page']), H.escape(c['title']), H.escape(c['creator']), H.escape(c['license']))
        for c in CREDITS) + '.'


NAV = [('grad.html', 'Graduate school'), ('law.html', 'Law school'), ('jobs.html', 'Jobs'), ('programs.html', 'Opportunities'), ('guides.html', 'Guides'), ('about.html', 'About')]
CAREER_CENTER = 'https://www.qc.cuny.edu/academics/cei/'


SITE = 'https://maljahmi.github.io/qc-polisci-pathways/'  # the live address, for the search and link-preview tags and the sitemap
BRAND = ' · Political Science Pathways'  # added to a search title only when the result stays under 66 characters
CRUMBS = {'grad.html': 'Graduate school', 'law.html': 'Law school', 'jobs.html': 'Jobs', 'programs.html': 'Opportunities',
          'guides.html': 'Guides', 'about.html': 'About'}


def seo_title(t):
    return t + BRAND if len(t + BRAND) <= 65 else t


def ld_json(fname, title, extra=()):
    """Structured data for search engines: the breadcrumb trail, plus anything the page adds."""
    topics = {t[0]: t[1] for t in TOPICS}
    trail = [('Home', SITE)]
    if fname.startswith('guide-'):
        trail.append(('Guides', SITE + 'guides.html'))
    elif fname in topics:
        trail.append(('Opportunities', SITE + 'programs.html'))
    trail.append((topics.get(fname) or CRUMBS.get(fname) or title.split(' · ')[0], SITE + fname))
    graph = [{'@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': u} for i, (n, u) in enumerate(trail)]}] + list(extra)
    s = json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False).replace('</', '<\\/')
    return '<script type="application/ld+json">' + s + '</script>'


def page(fname, title, desc, body_class, main, scripts=(), here='', ld=(), canon=None):
    links = ''.join('<a href="%s"%s>%s</a>' % (u, ' aria-current="page"' if u == here else '', t) for u, t in NAV)
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{H.escape(title)}</title>
<meta name="description" content="{H.escape(desc)}">
<link rel="canonical" href="{SITE}{canon or fname}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Queens College Political Science Pathways">
<meta property="og:title" content="{H.escape(title)}">
<meta property="og:description" content="{H.escape(desc)}">
<meta property="og:url" content="{SITE}{canon or fname}">
<meta property="og:image" content="{SITE}assets/share.jpg">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#E71939">
<link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
<link rel="icon" href="assets/favicon-32.png" sizes="32x32" type="image/png">
{ld_json(fname, title, ld)}
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cabin:wght@400..700&family=Libre+Baskerville:wght@400;700&display=swap">
<link rel="stylesheet" href="taste.css">
<link rel="stylesheet" href="pages.css">
<script>document.documentElement.classList.add('js')</script>
<script data-goatcounter="https://maljahmi.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>
</head>
<body class="path-page sub {body_class}">

<header class="topbar">
  <a class="wordmark" href="./"><span class="long">Queens College Political Science </span>Pathways</a>
  <nav class="top-links" aria-label="Main">{links}</nav>
  <a class="btn btn-small" href="./#path">Find your year</a>
</header>

<main>
{main}
</main>

<footer class="foot foot-short">
  <div class="foot-top">
    <div class="invite">
      <h2>Start with<br>this semester</h2>
      <a class="btn btn-ink" href="./#path">Find your year</a>
    </div>
    <nav class="foot-links" aria-label="More">{''.join('<a href="%s">%s</a>' % (u, t) for u, t in NAV)}<a href="{CAREER_CENTER}">QC Career Center</a></nav>
  </div>
  <p class="credits"><span>Photos via Wikimedia Commons; <a href="about.html#credits">photo credits</a>.</span><span>Career help on campus: the <a href="{CAREER_CENTER}">Center for Career Engagement and Internships</a>, Frese Hall 213.</span><span>Details change often: always check each program's official website for the most accurate, up-to-date information before you apply.</span><span>Know an opportunity we're missing? <a href="{SUGGEST}">Suggest an opportunity</a>.</span><span>Student-made; not an official Queens College or CUNY publication. Questions: <a href="mailto:mohamed.aljahmi@qc.cuny.edu">mohamed.aljahmi@qc.cuny.edu</a>.</span></p>
  <p class="giant" aria-hidden="true">Pathways</p>
</footer>
<script src="search.js" defer></script>
<script src="abbr.js" defer></script>

<script src="data.js"></script>
<script src="plans.js"></script>
<script src="common.js"></script>
{''.join('<script src="%s"></script>' % s for s in scripts)}
</body>
</html>
'''


def hero(title, lede, pic, alt, pos='50% 50%', extra=''):
    return f'''<section class="page-hero">
  <div class="ph-text">
    <h1 class="lines"><span class="line"><span data-line style="--i:0">{title}</span></span></h1>
    <p class="ph-lede" data-rise>{lede}</p>
    {extra}
  </div>
  <figure class="ph-pic"><img src="assets/{pic}" width="1920" height="1280" alt="{H.escape(alt)}" style="object-position:{pos}" fetchpriority="high"></figure>
</section>'''


def guide_list(ids):
    return '<ul class="guide-list">' + ''.join(
        '<li><a href="%s">%s</a><span>%s</span></li>' % (G[i][1], H.escape(G[i][2]), H.escape(G[i][3])) for i in ids) + '</ul>'


def new_tab(text):
    """Links to other sites, and PDFs and images to download, open in a new tab."""
    def tag(m):
        t = m.group(0)
        if ' target=' in t or ' download' in t or not re.search(r'href="(https?://|[^"]*\.(pdf|png)")', t):
            return t
        return t[:-1] + ' target="_blank" rel="noopener">'
    return re.sub(r'<a\b[^>]*>', tag, text)


def write(fname, text):
    if fname.endswith('.html'):
        text = new_tab(text)
    open(os.path.join(HERE, fname), 'w', encoding='utf-8', newline='\n').write(text)


# ---------------------------------------------------------------- graduate school
def grad_page():
    band, panels = [], []
    for key, name, fold, secs, plan in DEGREES:
        m = re.search(r'<details class="deg" id="%s"[^>]*>\s*<summary><span class="fold-name">[^<]+</span><span class="fold-sum">([^<]+)</span>' % fold, SRC)
        what, _, length = m.group(1).partition('. ')
        band.append(f'<button type="button" data-degree="{key}" aria-pressed="false"><b>{name}</b><span>{H.escape(what)}</span><small>{H.escape(length)}</small></button>')
        body = ''
        for s in secs:
            t, inner = section(s)
            body += f'<section class="article-part" id="{s}"><h3>{H.escape(t)}</h3>{demote(inner)}</section>'
        panels.append(f'<div class="deg-panel" data-panel="{key}" hidden>{body}</div>')
    grad_guides = [g for g in ['g-start', 'g-social', 'g-methods', 'g-pair', 'g-letters', 'g-help', 'g-apply', 'g-visit', 'g-samples', 'g-funding', 'g-fields', 'g-network'] if g in G]
    main = hero('Graduate school', 'PhD, predoc, MPP, MPA and MA: what each degree is, what to do each year of college, and the programs that help you get there.',
                'new-york-state-capitol-albany-new-york.jpg', 'Inside the New York State Capitol in Albany', '50% 40%') + f'''
<section class="degrees" id="degrees" aria-labelledby="deg-h">
  <h2 id="deg-h">Which degree?</h2>
  <p class="sec-lede">Pick one. The details, the year-by-year path and the programs below all switch to it. Not sure? <a href="./#quiz">Take the quiz</a>.</p>
  <div class="deg-band" role="group" aria-label="Degree">{''.join(band)}</div>
  <div class="deg-panels article">{''.join(panels)}</div>
</section>
<div class="stages" id="path" data-path data-goal-from="degree"></div>
<section class="next-programs" id="programs" aria-labelledby="np-h">
  <h2 id="np-h">Opportunities to apply to</h2>
  <p class="sec-lede" data-np-lede>The next deadlines for this degree.</p>
  <ol class="apply np" data-next-programs></ol>
  <a class="all-link" data-all-programs href="programs.html">All opportunities</a>
</section>
<section class="more-guides" id="guides" aria-labelledby="mg-h">
  <h2 id="mg-h">Guides for graduate school</h2>
  {guide_list(grad_guides)}
</section>'''
    write('grad.html', page('grad.html', 'Graduate school guide: PhD, predoc, MPP, MPA and MA',
                            'PhD, predoc, MPP, MPA and MA for Queens College students in political science or any major: the degrees, a year-by-year path and the programs to apply to.',
                            'grad-page', main, ['path-core.js', 'subject.js'], 'grad.html'))


# ---------------------------------------------------------------- law school
def law_page():
    t1, takes = section('l-path')
    t2, fields = section('l-fields')
    law_guides = ['l-start', 'g-social', 'l-qc', 'l-research', 'g-letters', 'g-help', 'l-lsat', 'l-sample', 'l-gap', 'g-funding', 'g-fields', 'g-network']
    main = hero('Law school', 'The JD: what admissions weighs, what to do each year, the fields of law, pre-law programs and internships, and the LSAT. Not sure law school is for you? <a href="./#quiz">Take the quiz</a>.',
                'courthouses-on-foley-square.jpg', 'The courthouses on Foley Square in Lower Manhattan', '50% 30%') + f'''
<section class="article-band" id="takes" aria-labelledby="takes-h">
  <h2 id="takes-h">{H.escape(t1)}</h2>
  <div class="article wide">{demote(takes)}</div>
</section>
<section class="article-band tone" id="fields" aria-labelledby="fields-h">
  <h2 id="fields-h">{H.escape(t2)}</h2>
  <div class="article wide">{demote(fields)}</div>
</section>
<div class="stages" id="path" data-path data-goal="jd"></div>
<section class="next-programs" id="programs" aria-labelledby="np-h">
  <h2 id="np-h">Opportunities to apply to</h2>
  <p class="sec-lede" data-np-lede>The next deadlines for students headed to law school.</p>
  <ol class="apply np" data-next-programs></ol>
  <a class="all-link" data-all-programs href="programs.html?degree=jd">All opportunities</a>
  <a class="all-link" href="programs.html?type=pipeline">Pre-law pipeline programs</a>
</section>
<section class="more-guides" id="guides" aria-labelledby="mg-h">
  <h2 id="mg-h">Guides for law school</h2>
  {guide_list(law_guides)}
</section>'''
    write('law.html', page('law.html', 'Law school and pre-law guide for political science majors',
                           'Law school for Queens College students in political science or any major: what admissions weighs, the fields of law, a year-by-year path, the LSAT and the programs to apply to.',
                           'law-page', main, ['path-core.js', 'subject.js'], 'law.html'))


# ---------------------------------------------------------------- guides
PICS = ['main-st-qns-college-td-32-queens.jpg', 'manhattan-seen-from-queens-college.jpg', 'new-york-state-capitol-albany-new-york.jpg',
        'courthouses-on-foley-square.jpg', 'united-states-capitol-washington-dc.jpg']
ALTS = ['Queens Hall on the Queens College campus', 'The Manhattan skyline seen across the Queens College Quad', 'Inside the New York State Capitol in Albany',
        'The courthouses on Foley Square in Lower Manhattan', 'The United States Capitol in Washington']
# which programs to show at the end of a guide, as a filter the page applies to data.js
GUIDE_PROGRAMS = {
    'g-start': {'degrees': ['phd', 'mpp', 'mpa'], 'types': ['summer-research']},
    'l-start': {'degrees': ['jd'], 'types': ['pipeline']},
    'g-social': {'types': ['summer-research'], 'years': ['fr', 'so']},
    'g-methods': {'types': ['summer-research', 'course']},
    'l-qc': {'degrees': ['jd'], 'types': ['campus']},
    'l-research': {'degrees': ['jd'], 'types': ['summer-research', 'fellowship']},
    'g-visit': {'types': ['visit']},
    'g-intl': {'types': ['international']},
    'g-politics': {'types': ['politics']},
    'g-campus': {'types': ['campus']},
    'g-present': {'ids': ['gp-psa-student-research-conference', 'gp-mpsa-undergraduate-posters', 'gp-ncur', 'gp-borough-queens-undergraduate-research',
                          'gp-cuny-celebration-undergraduate-research', 'gp-nyspsa-undergraduate', 'gp-nepsa-annual-meeting'], 'limit': 7},
    'g-daca': {'open': True},
    'g-apply': {'degrees': ['phd'], 'types': ['fellowship', 'visit']},
    'l-lsat': {'degrees': ['jd'], 'types': ['pipeline']},
    'l-gap': {'degrees': ['jd'], 'types': ['after']},
    'g-funding': {'types': ['fellowship']},
    'g-fields': {'types': ['journalism', 'after', 'summer-internship']},
    'g-search': {'types': ['summer-internship', 'fall-internship', 'spring-internship']},
    'g-network': {'types': ['conference'], 'limit': 8},
}


def guides_pages():
    order = [i for _, _, ids in GROUPS for i in ids]
    for n, gid in enumerate(order):
        _, fname, title, line, path = G[gid]
        t, inner = section(gid)
        prev_g = G[order[n - 1]] if n > 0 else None
        next_g = G[order[n + 1]] if n + 1 < len(order) else None
        grp = next(name for key, name, ids in GROUPS if gid in ids)
        pathname = {'grad': 'Graduate school', 'law': 'Law school', 'both': 'Graduate school and law school'}[path]
        spec = GUIDE_PROGRAMS.get(gid)
        progs = (f'''<section class="next-programs in-guide" aria-labelledby="gp-h">
  <h2 id="gp-h">Opportunities to apply to</h2>
  <ol class="apply np" data-next-programs data-spec='{H.escape(json.dumps(spec), quote=True)}'></ol>
  <a class="all-link" href="programs.html">All opportunities</a>
</section>''' if spec else '')
        main = f'''<article class="guide">
  <header class="guide-head">
    <h1 class="lines"><span class="line"><span data-line style="--i:0">{H.escape(title)}</span></span></h1>
    <p class="guide-meta" data-rise>{H.escape(line)}. Part of {H.escape(grp)}, for {H.escape(pathname.lower() if path != 'both' else 'graduate school and law school')}.</p>
  </header>
  <figure class="guide-pic"><img src="assets/{PICS[n % len(PICS)]}" width="1920" height="1280" alt="{H.escape(ALTS[n % len(ALTS)])}"></figure>
  <div class="article">{demote(inner)}</div>
</article>
{progs}
<nav class="guide-nav" aria-label="More guides">
  {('<a class="prev" href="%s">Previous: %s</a>' % (prev_g[1], H.escape(prev_g[2]))) if prev_g else '<span></span>'}
  <a class="back" href="./#path">Back to your year</a>
  {('<a class="next" href="%s">Next: %s</a>' % (next_g[1], H.escape(next_g[2]))) if next_g else '<span></span>'}
</nav>'''
        write(fname, page(fname, seo_title(GUIDE_TITLE.get(gid, title)), GUIDE_DESC.get(fname, line + '.'), 'guide-page', main,
                          ['path-core.js', 'guide.js'], 'guides.html', canon='jobs.html' if gid == 'g-jobs' else None))
    # the index
    groups = ''
    for key, name, ids in GROUPS:
        items = ''.join('<li><a href="%s">%s</a><span>%s · %s</span></li>' % (
            G[i][1], H.escape(G[i][2]), H.escape(G[i][3]),
            {'grad': 'graduate school', 'law': 'law school', 'both': 'both paths'}[G[i][4]]) for i in ids)
        gi = [g[0] for g in GROUPS].index(key)
        pic = f'<img src="assets/{PICS[gi % len(PICS)]}" width="1920" height="1280" alt="{H.escape(ALTS[gi % len(ALTS)])}" loading="lazy" decoding="async">'
        groups += f'<section class="guide-group" id="{key}" aria-labelledby="gg-{key}"><div class="gg-side"><h2 id="gg-{key}">{name}</h2>{pic}</div><ul class="guide-list big">{items}</ul></section>'
    main = hero('Guides', 'How to do the things on the path: talk to professors, ask for letters, take the LSAT, find funding and apply. Each guide ends with programs to apply to.',
                'manhattan-seen-from-queens-college.jpg', 'The Manhattan skyline seen across the Queens College Quad', '40% 70%') + f'<div class="guide-groups">{samples_block()}{groups}</div>'
    write('guides.html', page('guides.html', 'Guides for political science students',
                              'Guides for Queens College students in political science or any major: professors, letters, statements, the LSAT, funding and applying.',
                              'guides-index', main, [], 'guides.html'))


def samples_block():
    """Samples to copy, at the top of the Guides page."""
    return f'''<section class="guide-group samples" id="samples" aria-labelledby="gg-samples"><div class="gg-side"><h2 id="gg-samples">Samples to copy</h2><p class="sec-lede">Templates for a fictional student: copy the structure, not the content.</p></div><ul class="guide-list big">
<li><a href="guide-resume-cv.html">One-page résumé and academic CV</a><span>For jobs, internships and master's programs, and for PhD and research programs. Download the résumé (<a href="{UP}downloads/Sample_Resume_Alex_Rivera.docx" download>Word</a>, <a href="{UP}downloads/Sample_Resume_Alex_Rivera.pdf">PDF</a>) or the CV (<a href="{UP}downloads/Sample_CV_Alex_Rivera.docx" download>Word</a>, <a href="{UP}downloads/Sample_CV_Alex_Rivera.pdf">PDF</a>).</span></li>
<li><a href="guide-law-resume.html">Law school résumé</a><span>Hours per week for jobs, an interests line, no objective. Download it (<a href="{UP}downloads/Sample_Law_Resume_Jordan_Lee.docx" download>Word</a>, <a href="{UP}downloads/Sample_Law_Resume_Jordan_Lee.pdf">PDF</a>).</span></li>
<li><a href="guide-professors.html">Email to a professor asking for advice</a><span>Ask for office hours and offer to help with research.</span></li>
<li><a href="guide-letters.html">Email asking for a recommendation letter</a><span>Your interest, the program and deadline, and the class you took with them.</span></li>
</ul></section>'''


# ---------------------------------------------------------------- jobs
def jobs_page():
    t1, jobs = section('g-jobs')
    toolkit = ['g-ai', 'g-search', 'g-network', 'g-letters', 'g-fields', 'g-funding']
    main = hero('Getting a job', 'Not headed straight to graduate school or law school? Most political science majors work first. Here are the jobs you can get, what they ask for, and how to land one.',
                'manhattan-seen-from-queens-college.jpg', 'The Manhattan skyline seen across the Queens College Quad', '40% 70%') + f'''
<section class="article-band" id="jobs" aria-labelledby="jobs-h">
  <h2 id="jobs-h">{H.escape(t1)}</h2>
  <div class="article wide">{demote(jobs)}</div>
</section>
<section class="article-band tone" id="toolkit" aria-labelledby="tk-h">
  <h2 id="tk-h">How to land one</h2>
  <p class="sec-lede">Guides for each step, from your résumé to the interview.</p>
  {guide_list(toolkit)}
  <h3 class="tk-sub">Samples to copy</h3>
  <ul class="guide-list">
    <li><a href="guide-resume-cv.html">One-page résumé</a><span>Download it (<a href="{UP}downloads/Sample_Resume_Alex_Rivera.docx" download>Word</a>, <a href="{UP}downloads/Sample_Resume_Alex_Rivera.pdf">PDF</a>) and copy the structure.</span></li>
    <li><a href="guide-professors.html">Email asking for advice</a><span>Professors and alumni will help when you make it easy.</span></li>
  </ul>
</section>
<section class="next-programs" id="programs" aria-labelledby="np-h">
  <h2 id="np-h">Paid jobs and fellowships after college</h2>
  <p class="sec-lede">The next deadlines for graduating seniors and recent graduates, soonest first.</p>
  <ol class="apply np" data-next-programs data-spec=\'{{"types": ["after"]}}\'></ol>
  <a class="all-link" href="programs.html?type=after">All after-college programs</a>
</section>
<section class="next-programs" id="internships" aria-labelledby="in-h">
  <h2 id="in-h">Paid internships while you're in school</h2>
  <p class="sec-lede">Internships are how most first jobs start.</p>
  <ol class="apply np" data-next-programs data-spec=\'{{"types": ["summer-internship", "fall-internship", "spring-internship"], "paid": true}}\'></ol>
  <a class="all-link" href="programs.html?type=summer-internship">All internships</a>
</section>
<section class="cta-band" aria-labelledby="cc-h">
  <h2 id="cc-h">Get help at the career center</h2>
  <p>Queens College's <a href="{CAREER_CENTER}">Center for Career Engagement and Internships</a> reviews résumés, runs mock interviews and career fairs, and posts jobs on HireQC (Handshake). It's in Frese Hall 213; book a career educator on <a href="https://www.qc.cuny.edu/navigate/">QC Navigate</a>.</p>
  <a class="btn btn-ink" href="{CAREER_CENTER}">Visit the career center</a>
</section>'''
    write('jobs.html', page('jobs.html', 'What can you do with a political science degree? Jobs and pay',
                            'What you can do with a political science degree: common first jobs, what employers ask for, what they pay in New York, and how to land one.',
                            'jobs-page', main, ['path-core.js', 'guide.js'], 'jobs.html'))


# ---------------------------------------------------------------- calendar feeds
BASE = 'https://maljahmi.github.io/qc-polisci-pathways/'
SUGGEST = 'https://docs.google.com/forms/d/e/1FAIpQLScuMAft3ugwxD3rQqsacUJmvgmMoaC3UW9NwzEER4ZQV-UTeg/viewform'  # Mohamed's Google Form (responses go to his Google account)


def ics_text(t):
    return t.replace('\\', '\\\\').replace(';', '\\;').replace(',', '\\,').replace('\n', '\\n')


def ics_fold(line):
    """Calendar lines are at most 75 bytes; longer ones continue on the next line after a space."""
    out, cur = [], b''
    for ch in line:
        b = ch.encode('utf-8')
        if len(cur) + len(b) > (75 if not out else 74):
            out.append(cur)
            cur = b''
        cur += b
    out.append(cur)
    return b'\r\n '.join(out).decode('utf-8')


def cal_description(p):
    """What goes in a calendar entry: what it is, where and when, the facts (who, pay, cost, how to apply) and links."""
    def plain(t):  # links keep their address: "Register for the fair (https://...)"
        t = re.sub(r'<a [^>]*href="(https?:[^"]+)"[^>]*>(.*?)</a>', r'\2 (\1)', t or '', flags=re.S)
        return H.unescape(re.sub(r'<[^>]+>', '', t)).strip()
    out = [plain(p.get('body'))]
    if p.get('meta'):
        out.append('Where and when: ' + plain(p['meta']))
    out += ['%s: %s' % (plain(k), plain(v)) for k, v in p.get('facts', [])]
    if p.get('opens'):
        out.append('Opens: ' + plain(p['opens']))
    if p.get('status') == 'estimate':
        out.append('This date is an estimate.')
    out += ['', 'Details: ' + BASE + 'programs.html#' + p['id'], 'Official website: ' + p['url'],
            'Always confirm the date on the official website.']
    return '\n'.join(x for x in out if x is not None)


def calendars():
    """deadlines.ics (every program), deadlines-grad.ics and deadlines-law.ics. Students subscribe once; the weekly
    update rebuilds them, so new programs and changed dates reach their calendars on their own."""
    import datetime
    today = datetime.date.today()
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    feeds = {
        'deadlines.ics': ('QC Political Science Pathways: all deadlines', lambda p: True),
        'deadlines-grad.ics': ('QC Political Science Pathways: graduate school deadlines', lambda p: any(d != 'jd' for d in p['degrees'])),
        'deadlines-law.ics': ('QC Political Science Pathways: law school deadlines', lambda p: 'jd' in p['degrees']),
    }
    for fname, (calname, keep) in feeds.items():
        lines = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//QC Political Science Pathways//Deadlines//EN', 'CALSCALE:GREGORIAN',
                 'METHOD:PUBLISH', 'X-WR-CALNAME:' + ics_text(calname), 'X-WR-TIMEZONE:America/New_York',
                 'REFRESH-INTERVAL;VALUE=DURATION:P1D', 'X-PUBLISHED-TTL:P1D']
        for p in PROGRAMS:
            if not p.get('due') or p.get('status') not in ('confirmed', 'estimate') or not keep(p):
                continue
            day = datetime.date.fromisoformat(p['due'])
            if day < today:
                continue
            name = p.get('short') or re.sub(r'\s*\([^)]*\)\s*$', '', re.sub('<[^>]+>', '', p['name']))
            est = p['status'] == 'estimate'
            desc = cal_description(p)
            where = ['LOCATION:' + ics_text(re.sub(r'<[^>]+>', '', p['meta']).split(' · ')[0])] if p.get('event') and p.get('meta') else []
            if p.get('event'):
                alarms = ['BEGIN:VALARM', 'ACTION:DISPLAY', 'DESCRIPTION:' + ics_text(name + ' is tomorrow'), 'TRIGGER:-P1D', 'END:VALARM']
            else:
                alarms = []
                for trig, when in (('-P14D', 'in two weeks'), ('-P2D', 'in two days')):
                    alarms += ['BEGIN:VALARM', 'ACTION:DISPLAY', 'DESCRIPTION:' + ics_text(name + ' is due ' + when), 'TRIGGER:' + trig, 'END:VALARM']
            lines += ['BEGIN:VEVENT', 'UID:%s-%s@qc-polisci-pathways' % (p['id'], p['due']), 'DTSTAMP:' + stamp,
                      'DTSTART;VALUE=DATE:' + day.strftime('%Y%m%d'),
                      'DTEND;VALUE=DATE:' + (day + datetime.timedelta(days=1)).strftime('%Y%m%d'),
                      'SUMMARY:' + ics_text(('Event: ' if p.get('event') else 'Deadline: ') + name + (' (estimated)' if est else '')),
                      'DESCRIPTION:' + ics_text(desc), 'URL:' + BASE + 'programs.html#' + p['id'], 'TRANSP:TRANSPARENT'] + where + alarms + ['END:VEVENT']
        lines.append('END:VCALENDAR')
        open(os.path.join(HERE, fname), 'w', encoding='utf-8', newline='').write('\r\n'.join(ics_fold(x) for x in lines) + '\r\n')


def calendar_links(which='deadlines.ics'):
    url = BASE + which
    web = 'webcal://' + url[len('https://'):]
    google = 'https://calendar.google.com/calendar/render?cid=' + web.replace(':', '%3A').replace('/', '%2F')
    return ('<a href="%s">Google Calendar</a> · <a href="%s">Apple or Outlook</a> · <a href="%s" download>download the file</a>'
            % (H.escape(google, quote=True), web, which))


# ---------------------------------------------------------------- programs
TRACKER = 'https://docs.google.com/spreadsheets/d/1gjCQ993BwtNfZgZxkzykkB982B7k5j4RjeVYvyMe4oE/copy'  # the "make a copy" link for the Google Sheets tracker


def programs_page():
    main = hero('Opportunities', 'Every internship, fellowship, program and event on this site in one list. Search, tap a popular filter, or narrow it down by goal, year and type.',
                'united-states-capitol-washington-dc.jpg', 'The United States Capitol in Washington', '50% 50%',
                '<p class="updated" data-updated></p><p class="updated"><b>Details change often: always check each program\'s official website for the most accurate, up-to-date information before you apply.</b></p><p class="updated cal-line"><b>Get every deadline in your calendar,</b> updated every week: ' + calendar_links() + '. Only <a href="' + 'webcal://maljahmi.github.io/qc-polisci-pathways/deadlines-grad.ics' + '">graduate school</a> or <a href="' + 'webcal://maljahmi.github.io/qc-polisci-pathways/deadlines-law.ics' + '">law school</a> deadlines.</p><p class="updated cal-line"><b>Keep track of your applications</b> in your own spreadsheet: <a href="' + TRACKER + '">Google Sheets</a> · <a href="downloads/Pathways_Application_Tracker.xlsx" download>Excel</a>. Then use "Copy for tracker" under any opportunity.</p><p class="updated cal-line"><b>Lists by topic:</b> ' + ' · '.join('<a href="%s">%s</a>' % (f, t) for f, t, *_ in TOPICS) + '.</p>') + '''
<section class="programs" aria-label="All opportunities">
  <div class="filters">
    <label class="f-search"><span>Search all <span data-count></span> opportunities</span><input type="search" data-f="q" placeholder="A name or topic, like CIA, journalism or Brooklyn" autocomplete="off"></label>
    <div class="presets" role="group" aria-label="Popular filters"><span class="presets-h">Popular</span><button type="button" data-preset='{"soon": 30}' aria-pressed="false">Closing in 30 days</button><button type="button" data-preset='{"paid": true}' aria-pressed="false">Paid or fully funded</button><button type="button" data-preset='{"type": "summer-internship", "paid": true}' aria-pressed="false">Paid summer internships</button><button type="button" data-preset='{"type": "summer-research"}' aria-pressed="false">Summer research</button><button type="button" data-preset='{"type": "fellowship"}' aria-pressed="false">Scholarships and fellowships</button><button type="button" data-preset='{"degree": "jd"}' aria-pressed="false">Pre-law</button><button type="button" data-preset='{"type": "pipeline"}' aria-pressed="false">Pre-law pipeline programs</button><button type="button" data-preset='{"type": "international"}' aria-pressed="false">International affairs</button><button type="button" data-preset='{"type": "politics"}' aria-pressed="false">Politics and campaigns</button><button type="button" data-preset='{"type": "conference"}' aria-pressed="false">Events and career fairs</button><button type="button" data-preset='{"type": "after"}' aria-pressed="false">After college</button><button type="button" data-preset='{"q": "housing"}' aria-pressed="false">Covers housing</button><button type="button" data-preset='{"open": true}' aria-pressed="false">Open to DACA students</button><button type="button" data-preset='{"outside": true}' aria-pressed="false">Live outside NYC</button><button type="button" data-preset='{"year": "fr"}' aria-pressed="false">For freshmen</button></div>
    <details class="more-f" open>
      <summary>More filters: goal, year and type</summary>
      <div class="more-f-body">
        <label><span>Your goal</span><select data-f="degree"><option value="">Any goal</option><option value="grad">Any graduate degree</option><option value="phd">PhD</option><option value="predoc">Predoc (research job)</option><option value="mpp">Public policy master's (MPP)</option><option value="mpa">Public administration master's (MPA)</option><option value="ma">Master's (MA)</option><option value="jd">Law school</option></select></label>
        <label><span>Your year</span><select data-f="year"><option value="">Any year</option><option value="fr">Freshman</option><option value="so">Sophomore</option><option value="jr">Junior</option><option value="sr">Senior</option><option value="grad">After college</option></select></label>
        <label><span>Type</span><select data-f="type"><option value="">Any type</option></select></label>
        <label class="f-check"><input type="checkbox" data-f="paid"> Paid or fully funded</label>
        <label class="f-check"><input type="checkbox" data-f="open"> Open to DACA, undocumented or international students</label>
        <label class="f-check"><input type="checkbox" data-f="outside"> I live outside New York City (hide NYC-residents-only)</label>
      </div>
    </details>
    <div class="p-status"><p class="p-count" aria-live="polite"></p><div class="p-active"></div></div>
  </div>
  <div class="p-list"></div>
  <p class="p-note">Dates are this cycle's where posted; otherwise last cycle's, which are usually close. Confirm on the official page.</p>
</section>'''
    write('programs.html', page('programs.html', 'Political science internships, fellowships and programs',
                                'Every internship, fellowship, program and event for Queens College students in political science or any major in one searchable list, grouped by month.',
                                'programs-page', main, ['path-core.js', 'programs.js'], 'programs.html'))


# ---------------------------------------------------------------- topic pages
# One page per common search, with its opportunities written into the page (the Opportunities list is built by script).
# (file, title, lede, keep, type for the filtered link, picture, alt)
TOPICS = [
    ('pre-law-pipeline-programs.html', 'Pre-law pipeline programs', 'Pre-law pipeline programs for CUNY and college students',
     'Programs that help college students get ready for law school: LSAT preparation, mentoring, writing and application help.',
     lambda p: 'pipeline' in p['types'], 'pipeline', 'courthouses-on-foley-square.jpg', 'Courthouses on Foley Square in Manhattan'),
    ('political-science-internships.html', 'Internships for political science majors', 'Political science internships: summer, fall and spring',
     'Internships in government, law, policy, politics, journalism and international affairs, paid and unpaid, for every term.',
     lambda p: any(t in p['types'] for t in ('summer-internship', 'fall-internship', 'spring-internship')), None,
     'main-st-qns-college-td-32-queens.jpg', 'Queens Hall on the Queens College campus, seen from Main Street'),
    ('paid-summer-internships.html', 'Paid summer internships', 'Paid summer internships in government, law and policy',
     'Summer internships in government, law, policy, politics and journalism that are paid or fully funded.',
     lambda p: 'summer-internship' in p['types'] and p.get('paid') is True, 'summer-internship',
     'united-states-capitol-washington-dc.jpg', 'The United States Capitol in Washington'),
    ('fellowships-scholarships.html', 'Fellowships and scholarships', 'Fellowships and scholarships for college students',
     'Fellowships and scholarships for undergraduates and recent graduates, from summer funding to graduate school awards.',
     lambda p: 'fellowship' in p['types'], 'fellowship', 'new-york-state-capitol-albany-new-york.jpg', 'The New York State Capitol in Albany'),
    ('summer-research-programs.html', 'Summer research programs', 'Summer research programs for political science students',
     'Summer research programs and institutes for students thinking about a PhD, research jobs or policy work.',
     lambda p: 'summer-research' in p['types'], 'summer-research', 'manhattan-seen-from-queens-college.jpg', 'Manhattan seen from Queens College'),
    ('application-deadlines.html', 'Deadlines by month', 'Internship and fellowship deadlines by month',
     'Every upcoming application deadline on this site, month by month: internships, fellowships, research programs and pre-law programs.',
     lambda p: topic_dated(p) and not p.get('event'), None,
     'courthouses-on-foley-square.jpg', 'Courthouses on Foley Square in Manhattan'),
]


def topic_dated(p):
    import datetime
    return bool(p.get('due') and p.get('status') in ('confirmed', 'estimate')
                and datetime.date.fromisoformat(p['due']) >= datetime.date.today())


def topic_when(p, today):
    import datetime
    if topic_dated(p):
        d = datetime.date.fromisoformat(p['due'])
        word = 'Event' if p.get('event') else 'Due'
        return '%s %s %d, %d%s' % (word, d.strftime('%b'), d.day, d.year, ' (estimated)' if p['status'] == 'estimate' else '')
    return ' '.join(x for x in (p.get('whenB'), p.get('whenS')) if x)


def topic_pages():
    import datetime
    today = datetime.date.today()
    plain = lambda p: re.sub('<[^>]+>', '', p['name'])
    for fname, title, stitle, lede, keep, ftype, pic, alt in TOPICS:
        rows = [p for p in PROGRAMS if keep(p)]
        rows.sort(key=lambda p: (0, p['due']) if topic_dated(p) else (1, plain(p).lower()))
        groups = {}
        for p in rows:
            g = datetime.date.fromisoformat(p['due']).strftime('%B %Y') if topic_dated(p) else 'Rolling, or no date posted yet'
            groups.setdefault(g, []).append(p)
        lists = ''.join('<h2>%s</h2><ol class="topic-list">%s</ol>' % (g, ''.join('<li><h3>%s</h3><p>%s</p></li>' % (
            p['name'], ' · '.join(x for x in (p.get('meta'), topic_when(p, today)) if x)) for p in ps)) for g, ps in groups.items())
        paid = sum(1 for p in rows if p.get('paid') is True or p.get('cost') == 'funded')
        nxt = next((p for p in rows if topic_dated(p) and not p.get('event')), None)
        lead = '%d opportunities, soonest deadline first.' % len(rows)
        if paid == len(rows):
            lead += ' All of them are paid or fully funded.'
        elif paid:
            lead += ' %d are paid or fully funded.' % paid
        if nxt:
            d = datetime.date.fromisoformat(nxt['due'])
            lead += ' The next deadline is %s, %s %d, %d%s.' % (nxt.get('short') or plain(nxt), d.strftime('%B'), d.day, d.year,
                                                              ' (estimated)' if nxt['status'] == 'estimate' else '')
        link = 'programs.html?type=%s' % ftype if ftype else 'programs.html'
        others = ' · '.join('<a href="%s">%s</a>' % (f, t) for f, t, *_ in TOPICS if f != fname)
        main = hero(title, lede, pic, alt, '50% 50%',
                    '<p class="updated"><b>Details change often: always check each program\'s official website for the most accurate, up-to-date information before you apply.</b></p>') + f'''
<section class="topic" aria-label="{H.escape(title)}">
  <p class="topic-count">{H.escape(lead)} To filter by your year or goal, save them or add them to your calendar, <a href="{link}">open them in Opportunities</a>.</p>
  {lists}
  <p class="topic-more">More lists: {others}.</p>
</section>'''
        ld = [{'@type': 'CollectionPage', 'name': stitle, 'url': SITE + fname, 'description': lede,
               'isPartOf': {'@type': 'WebSite', 'name': 'Queens College Political Science Pathways', 'url': SITE},
               'mainEntity': {'@type': 'ItemList', 'numberOfItems': len(rows), 'itemListElement': [
                   {'@type': 'ListItem', 'position': i + 1, 'name': plain(p), 'url': SITE + 'programs.html#' + p['id']}
                   for i, p in enumerate(rows)]}}]
        write(fname, page(fname, stitle, '%s Sorted by deadline.' % lede, 'topic-page', main, ld=ld))


# ---------------------------------------------------------------- about
def about_page():
    i = SRC.index('<section id="about"')
    j = SRC.index('</section>', i)
    inner = SRC[SRC.index('<div class="about-grid">', i):j]
    inner = inner[:inner.rindex('</div>')]  # drop the .wrap close
    inner = relink(inner).replace('href="../downloads/', 'href="' + UP + 'downloads/')
    # Mohamed's note goes near the bottom (Oct 21, 2026): students come for the handouts and sources first
    pre = re.search(r'<div class="preface">(.*?)</div>', inner, re.S)
    inner = inner.replace(pre.group(0), '').replace('<div class="about-grid">', '<div>', 1)
    preface = re.sub(r'<h[34] class="kick">(.*?)</h[34]>', r'<h2 id="pf-h">\1</h2>', pre.group(1).strip(), count=1)
    note = re.search(r'<aside class="note-from"[^>]*>(.*?)</aside>', SRC, re.S).group(1)
    note = re.sub(r'<p class="sig">.*?</p>', '', note, flags=re.S).strip()
    main = hero('About this guide', 'A student-made guide for Queens College political science majors, and for students in any major headed to law school, graduate school or public service. Checked against official pages and updated every week.',
                'main-st-qns-college-td-32-queens.jpg', 'Queens Hall on the Queens College campus, seen from Main Street', '60% 50%',
                '<p class="updated" data-updated></p>') + f'''
<section class="about-text article">{demote(inner)}</section>
<section class="about-text" id="credits" aria-labelledby="cr-h"><h2 id="cr-h">Photo credits</h2><p class="sec-lede">Every photo on the site is a real, openly licensed photo from Wikimedia Commons, shown in black and white.</p><ul class="credit-grid">{credit_grid()}</ul></section>
<section class="about-text article" aria-labelledby="pf-h"><div class="preface">{preface}</div></section>
<section class="about" aria-labelledby="note-h">
  <div class="about-left">
    <h2 id="note-h">Made by a student,<br>for students</h2>
    <figure class="arch"><img src="assets/manhattan-seen-from-queens-college.jpg" width="1920" height="1273" alt="The Manhattan skyline seen across the Queens College Quad" loading="lazy" decoding="async" style="object-position:40% 70%"></figure>
  </div>
  <div class="about-right">
    <div><h3>Why this exists</h3>{note}<p class="sig">Mohamed Aljahmi</p></div>
    <div><h3>Not an official page</h3><p>This guide is student-made, not a Queens College or CUNY publication. Dates change every year, so confirm each one on the program's official page before you apply.</p></div>
    <a class="btn" href="mailto:mohamed.aljahmi@qc.cuny.edu?subject=Queens%20College%20Political%20Science%20Pathways">Email Mohamed</a>
  </div>
</section>'''
    write('about.html', page('about.html', seo_title('About'),
                             'About this student-made guide: who made it, how it is checked, and its sources.', 'about-page', main, [], 'about.html'))


def credit_grid():
    return ''.join('<li><img src="%s" width="%s" height="%s" alt="%s" loading="lazy" decoding="async"><p><a href="%s">%s</a> by %s, %s</p></li>' % (
        H.escape(c['file'].replace('_mockup-taste/', '')), c['width'], c['height'], H.escape(c['title']), H.escape(c['page']),
        H.escape(c['title']), H.escape(c['creator']), H.escape(c['license'])) for c in CREDITS)


def site_map():
    """Where the year-by-year path's guide links and program links go."""
    return {'guides': {g[0]: g[1] for g in GUIDES}}


def old_links():
    # links to the old single-page site (index.html#g-phd, #gp-truman-scholarship) open the new page
    ids = set(re.findall(r'\sid="([a-z][\w-]*)"', SRC)) | {'home', 'grad', 'law', 'opportunities', 'about'}
    m = {i: LINKS[i] for i in sorted(ids) if i in LINKS and LINKS[i] not in ('index.html', './')}
    js = ('// Generated by tools/build_site.py. Old links to the single-page site (index.html#id) open the new page.\n'
          '(function(){\n'
          '  var L = ' + json.dumps(m, separators=(',', ':')) + ', A = ' + json.dumps(ALIASES, separators=(',', ':')) + ';\n'
          '  var h = decodeURIComponent(location.hash.slice(1));\n'
          '  if (!h) return;\n'
          '  var to = L[h] || (/^(gp|lp)-/.test(h) ? "programs.html#" + (A[h] || h) : "");\n'
          '  if (to) location.replace(to);\n'
          '})();\n')
    write('oldlinks.js', js)


def search_index():
    """search-index.js: the guides and main pages, as plain text for the search box (search.js)."""
    def plain(h):
        return re.sub(r'\s+', ' ', H.unescape(re.sub(r'<[^>]+>', ' ', h))).strip()

    def text(sid):
        try:
            return plain(section(sid)[1])[:3000]
        except ValueError:
            return ''
    pages = [
        ('./#path', 'Your year-by-year path', 'Pick your goal and year: what to do, how to do it and what to apply to', None),
        ('./#quiz', 'Not sure where to start? Take the quiz', 'Eight quick questions point you to a path that fits', None),
        ('grad.html', 'Graduate school', 'PhD, predoc, MPP, MPA and MA, and the plan for each year', None),
        ('grad.html#g-phd-about', 'The PhD', 'What a political science PhD is and who it fits', 'g-phd-about'),
        ('grad.html#g-predoc-about', 'Predocs', 'Paid research jobs before a PhD', 'g-predoc-about'),
        ('grad.html#g-mpp-about', "The MPP (public policy master's)", "What a public policy master's is and who it fits", 'g-mpp-about'),
        ('grad.html#g-mpa-about', "The MPA (public administration master's)", "What a public administration master's is and who it fits", 'g-mpa-about'),
        ('grad.html#g-ma-about', 'The MA', "What a master's of arts is and who it fits", 'g-ma-about'),
        ('law.html', 'Law school', 'The JD, the plan for each year and what to apply to', None),
        ('law.html#fields', 'Fields of law', 'Kinds of law, with a free guide to each', 'l-fields'),
        ('jobs.html', 'Jobs', 'First jobs, internships and job search tools', None),
        ('programs.html', 'Opportunities', 'Every internship, fellowship, program and event, with filters and calendar buttons', None),
        ('guides.html', 'All guides', 'Every guide, grouped by when you need it', None),
        ('about.html', 'About, handouts and QR codes', 'Sources, handouts in standard and large print, a flyer and QR codes', None),
        ('handout.html?path=grad', 'Graduate school handout', 'To print or email, in standard or large print', None),
        ('handout.html?path=law', 'Law school handout', 'To print or email, in standard or large print', None),
    ]
    out = [{'t': t, 'd': d, 'u': u, 'x': text(sid) if sid else ''} for u, t, d, sid in pages]
    out += [{'t': title, 'd': line, 'u': fname, 'x': text(gid)} for gid, fname, title, line, path in GUIDES]
    write('search-index.js', '// Generated by tools/build_site.py: the guides and main pages, for the search box (search.js).\nwindow.SEARCH = '
          + json.dumps(out, ensure_ascii=False) + ';\n')


def home_date():
    import datetime
    d = datetime.date.fromisoformat(UPDATED)
    q = os.path.join(HERE, 'index.html')
    t = open(q, encoding='utf-8', newline='').read()
    n = re.sub(r'<span data-updated>[^<]*</span>', '<span data-updated>last updated %s %d, %d</span>' % (d.strftime('%B'), d.day, d.year), t)
    if n != t:
        open(q, 'w', encoding='utf-8', newline='').write(n)


def sitemap():
    pages = sorted(f for f in os.listdir(HERE) if f.endswith('.html') and not f.startswith(('_', 'google'))
                   and f not in ('index.html', 'guide-jobs.html'))
    urls = ''.join('  <url><loc>%s</loc><lastmod>%s</lastmod></url>\n' % (SITE + f, UPDATED) for f in [''] + pages)
    write('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + '</urlset>\n')


if __name__ == '__main__':
    P = plans()
    for k in P:
        for r in P[k]:
            for t in r['terms']:
                t['items'] = [relink(x) for x in t['items']]
    write('plans.js', '// Generated by tools/build_site.py from classic/index.html. The year-by-year timelines, as data.\nwindow.PLANS = '
          + json.dumps(P, ensure_ascii=False, indent=1) + ';\nwindow.SITEMAP = ' + json.dumps(site_map(), ensure_ascii=False) + ';\n')
    grad_page()
    law_page()
    guides_pages()
    programs_page()
    topic_pages()
    home_date()
    jobs_page()
    about_page()
    old_links()
    calendars()
    search_index()
    sitemap()
    print('built; unknown link targets:', sorted(MISSING) or 'none')
