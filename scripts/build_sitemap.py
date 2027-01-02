#!/usr/bin/env python3
# 맘폼(MOMFORM) sitemap.xml 빌더 — 루트 정적 페이지 + 개별 색칠 도안(c/*.html) 전체 반영
#   사용: python3 scripts/build_sitemap.py  (저장소 루트에서 실행)
import os, glob, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
SITE = 'https://momform.pages.dev'
LASTMOD = '2027-01-02'
SKIP = {'404.html', 'googlefe7c8546568153fb.html', 'naver69e685eac009aa6848444ef883ec5f1d.html', 'alphablocks.html', 'video-worksheets.html'}

PRIORITY = {
    'index.html': ('1.0', 'weekly'),
    'events.html': ('0.9', 'daily'),
    'forms.html': ('0.9', 'weekly'),
    'calc.html': ('0.9', 'weekly'),
    'care.html': ('0.9', 'weekly'),
    'deals.html': ('0.9', 'weekly'),
    'trips.html': ('0.9', 'weekly'),
}
DEFAULT = ('0.9', 'monthly')
LOW = {'about.html': ('0.4', 'yearly'), 'privacy.html': ('0.3', 'yearly'), 'contact.html': ('0.3', 'yearly')}

urls = []
for f in sorted(glob.glob('*.html')):
    if f in SKIP:
        continue
    if f == 'index.html':
        loc = SITE + '/'
    else:
        loc = SITE + '/' + f[:-5]
    pr, cf = PRIORITY.get(f, LOW.get(f, DEFAULT))
    urls.append((loc, pr, cf))

# 초등 국어 교과서 단원별 — 학년별 페이지 6개 (korean-elem, 2027-01-02). 학년마다 canonical 이 따로다.
if os.path.exists('korean-elem.html'):
    for g in range(1, 7):
        urls.append((SITE + '/korean-elem?grade=%d' % g, '0.8', 'monthly'))

for f in sorted(glob.glob('c/*.html')):
    slug = os.path.basename(f)[:-5]
    urls.append((SITE + '/c/' + slug, '0.7', 'monthly'))

lines = ['<?xml version="1.0" encoding="UTF-8"?>',
         '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for loc, pr, cf in urls:
    lines += ['  <url>', '    <loc>%s</loc>' % loc, '    <lastmod>%s</lastmod>' % LASTMOD,
              '    <changefreq>%s</changefreq>' % cf, '    <priority>%s</priority>' % pr, '  </url>']
lines.append('</urlset>')
open('sitemap.xml', 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
print('sitemap written:', len(urls), 'urls (root', len(urls) - len(glob.glob('c/*.html')), '+ c/', len(glob.glob('c/*.html')), ')')
