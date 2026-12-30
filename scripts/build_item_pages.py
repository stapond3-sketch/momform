#!/usr/bin/env python3
# 맘폼(MOMFORM) 개별 색칠 도안 정적 SEO 페이지 빌더
#   색칠 33종(coloring.html) + 직업 15종(jobs.html) + 문화유산 12종(heritage.html) = 60개 → c/{slug}.html
#   사용: python3 scripts/build_item_pages.py  (저장소 루트에서 실행)
import os, re, json, html
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
SITE = 'https://momform.pages.dev'
OUT = 'c'
os.makedirs(OUT, exist_ok=True)

def esc(x): return html.escape(str(x), quote=True)
def strip_tags(x): return re.sub(r'<[^>]+>', '', x or '').strip()

coloring_src = open('coloring.html', encoding='utf-8').read()
jobs_src = open('jobs.html', encoding='utf-8').read()
heritage_src = open('heritage.html', encoding='utf-8').read()

# ---------- 공통 헤더/푸터 (coloring.html 기준, ../ 상대경로로 변환) ----------
def grab(tag, src):
    m = re.search(r'<%s[^>]*>.*?</%s>' % (tag, tag), src, re.S)
    assert m, tag
    return m.group(0)

header = grab('header', coloring_src)
footer = grab('footer', coloring_src)

def relativize(fragment):
    f = fragment
    f = re.sub(r'(href|src)="assets/', r'\1="../assets/', f)
    f = re.sub(r'(href|src)="(?!https?:|#|\.\./|mailto:)([A-Za-z0-9_\-]+\.html)', r'\1="../\2', f)
    f = f.replace('href="../index.html"', 'href="../index.html"')
    return f

header = relativize(header)
footer = relativize(footer)

def header_for(kind):
    h = header
    # 현재 페이지 표시: 색칠공부 그룹은 has-current 유지, jobs/heritage 링크에 aria-current
    if kind == 'jobs':
        h = h.replace('<a href="../coloring.html" aria-current="page">색칠 도안 33종</a>', '<a href="../coloring.html">색칠 도안 33종</a>')
        h = h.replace('<a href="../jobs.html">직업 15종</a>', '<a href="../jobs.html" aria-current="page">직업 15종</a>')
    elif kind == 'heritage':
        h = h.replace('<a href="../coloring.html" aria-current="page">색칠 도안 33종</a>', '<a href="../coloring.html">색칠 도안 33종</a>')
        h = h.replace('<a href="../heritage.html">한국 문화유산 12종</a>', '<a href="../heritage.html" aria-current="page">한국 문화유산 12종</a>')
    return h

# 공통 스크립트(head 상단 스니펫: 애드센스·GA4) — coloring.html의 head 뒤쪽을 그대로 사용
head_tail_m = re.search(r'(<meta name="google-adsense-account".*?</script>\s*)</head>', coloring_src, re.S)
assert head_tail_m
ADS_GA = head_tail_m.group(1)

# ---------- 페이지별 추가 스타일 ----------
JOBS_STYLE = re.search(r'<style>.*?</style>', jobs_src, re.S).group(0)
HERITAGE_STYLE = re.search(r'<style>.*?</style>', heritage_src, re.S).group(0)
# jobs.html 인라인 스타일에는 .job-grid/.job-card 등 허브 전용 규칙도 있으나 도안 시트(.job-sheet·.job-trace) 규칙이 함께 들어 있어 그대로 사용한다.
PAGE_CSS = '''<style>
/* 개별 색칠 도안 페이지 (c/*.html) */
.item-badges { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 8px; }
.item-badge { font-size: 12px; font-weight: 700; color: var(--ink-2); background: var(--bg-soft); border: 1px solid var(--line); border-radius: 999px; padding: 2px 9px; }
.item-lead { margin: 10px 0 0; font-size: 14.5px; color: var(--ink-2); line-height: 1.75; }
.item-info { margin-top: 14px; display: grid; gap: 8px; }
.item-info .row { display: flex; gap: 10px; font-size: 13.5px; line-height: 1.6; }
.item-info .row b { flex: 0 0 78px; color: var(--ink); font-weight: 800; }
.item-info .row span { color: var(--muted); }
.item-panel h2 { font-size: 16px; margin: 0 0 8px; }
.item-panel p { margin: 0 0 8px; font-size: 14px; color: var(--ink-2); line-height: 1.75; }
.item-panel ul { margin: 0; padding-left: 20px; color: var(--muted); font-size: 13.5px; line-height: 1.8; }
.item-panel .example { margin-top: 12px; }
.related a span { display: block; }
@media print { .item-panel, .item-head-extra { display: none !important; } }
</style>'''

# ---------- 데이터 추출 ----------
book_re = re.compile(r'<article class="paper color-sheet img-sheet[^"]*" data-key="([^"]+)" data-label="([^"]+)" data-book="([^"]+)">(.*?)</article>', re.S)
coloring = []
for m in book_re.finditer(coloring_src):
    key, label, book, body = m.group(1), m.group(2), m.group(3), m.group(4)
    img = re.search(r'<img src="([^"]+)" alt="([^"]*)"', body)
    coloring.append({'key': key, 'label': label, 'book': book, 'img': img.group(1), 'alt': img.group(2), 'raw': m.group(0).strip()})
assert len(coloring) == 33, len(coloring)

job_re = re.compile(r'<article class="paper color-sheet img-sheet job-sheet[^"]*" data-key="([^"]+)" data-label="([^"]+)">(.*?)</article>', re.S)
jobs = []
for m in job_re.finditer(jobs_src):
    key, label, body = m.group(1), m.group(2), m.group(3)
    img = re.search(r'<img src="([^"]+)" alt="([^"]*)"', body)
    desc = re.search(r'<p class="job-desc">(.*?)</p>', body, re.S)
    en = re.search(r'<span class="job-en">(.*?)</span>', body)
    korean = label.split(' · ')[0].strip()
    jobs.append({'key': key, 'label': label, 'ko': korean, 'en': strip_tags(en.group(1)) if en else '',
                 'desc': strip_tags(desc.group(1)) if desc else '', 'img': img.group(1), 'alt': img.group(2), 'raw': m.group(0).strip()})
assert len(jobs) == 15, len(jobs)

her_re = re.compile(r'<article class="paper color-sheet img-sheet hero-sheet[^"]*" data-key="([^"]+)" data-label="([^"]+)" data-era="([^"]+)">(.*?)</article>', re.S)
heritage = []
for m in her_re.finditer(heritage_src):
    key, label, era, body = m.group(1), m.group(2), m.group(3), m.group(4)
    img = re.search(r'<img src="([^"]+)" alt="([^"]*)"', body)
    deed = re.search(r'<p class="hero-deed">(.*?)</p>', body, re.S)
    facts = re.findall(r'<span class="hero-fact"><b>([^<]*)</b>([^<]*)</span>', body)
    heritage.append({'key': key, 'label': label, 'era': era, 'deed': strip_tags(deed.group(1)) if deed else '',
                     'facts': facts, 'img': img.group(1), 'alt': img.group(2), 'raw': m.group(0).strip()})
assert len(heritage) == 12, len(heritage)

def clean_sheet(raw, kind):
    """허브의 article 전체 → 개별 페이지 미리보기 도안으로 변환 (숨김 해제·../ 경로·lazy 제거)"""
    b = raw
    b = b.replace('loading="lazy"', '')
    b = b.replace('src="assets/', 'src="../assets/')
    b = re.sub(r'(<article class="[^"]*?)\s+hidden(")', r'\1\2', b)
    return b

def img_size(rel):
    with Image.open(rel) as im:
        return im.size

def page_html(d):
    """d: dict(title, desc, keywords, slug, kind, h1, badges[], lead, info[(k,v)], body_sections[(h, [p...])], sheet, related[(href,label,sub)], hub_links[(href,label,sub)], crumbs[(name,url)], image_abs, img_w, img_h, alt)"""
    url = SITE + '/c/' + d['slug']
    crumbs_ld = []
    for i, (name, cu) in enumerate(d['crumbs'], 1):
        crumbs_ld.append({'@type': 'ListItem', 'position': i, 'name': name, 'item': SITE + cu if cu.startswith('/') else cu})
    ld = {
        '@context': 'https://schema.org',
        '@graph': [
            {'@type': 'WebPage', '@id': url + '#webpage', 'url': url, 'name': d['title'], 'description': d['desc'],
             'inLanguage': 'ko-KR', 'dateModified': '2026-12-21',
             'isPartOf': {'@type': 'WebSite', 'name': '맘폼', 'alternateName': 'MOMFORM', 'url': SITE + '/'},
             'primaryImageOfPage': {'@id': url + '#image'},
             'breadcrumb': {'@id': url + '#breadcrumb'}},
            {'@type': 'ImageObject', '@id': url + '#image', 'contentUrl': d['image_abs'], 'url': d['image_abs'],
             'name': d['alt'], 'caption': d['h1'], 'description': d['desc'],
             'width': d['img_w'], 'height': d['img_h'], 'encodingFormat': 'image/png',
             'creator': {'@type': 'Organization', 'name': '맘폼'}, 'creditText': '맘폼', 'copyrightNotice': '가정·학교·원 내 개인 인쇄 무료 · 상업적 판매 금지'},
            {'@type': 'BreadcrumbList', '@id': url + '#breadcrumb', 'itemListElement': crumbs_ld},
        ],
    }
    crumb_html = ' <span aria-hidden="true">›</span> '.join(
        ('<a href="%s">%s</a>' % (esc(hu), esc(nm))) if hu else ('<span>%s</span>' % esc(nm))
        for nm, hu in d['crumbs_visible'])
    badges = ''.join('<span class="item-badge">%s</span>' % esc(b) for b in d['badges'])
    info = ''.join('<div class="row"><b>%s</b><span>%s</span></div>' % (esc(k), esc(v)) for k, v in d['info'])
    secs = ''
    for h, paras in d['body_sections']:
        secs += '<h2>%s</h2>\n' % esc(h)
        for p in paras:
            if isinstance(p, tuple) and p[0] == 'ul':
                secs += '<ul>' + ''.join('<li>%s</li>' % x for x in p[1]) + '</ul>\n'
            else:
                secs += '<p>%s</p>\n' % p
    rel = ''.join('<a href="%s">%s<span>%s</span></a>' % (esc(h), esc(l), esc(s)) for h, l, s in d['related'])
    hubs = ''.join('<a href="%s">%s<span>%s</span></a>' % (esc(h), esc(l), esc(s)) for h, l, s in d['hub_links'])
    extra_style = d.get('extra_style', '')
    t = '''<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="keywords" content="{keywords}">
<meta name="robots" content="index, follow">
<link rel="canonical" href="{url}">
<meta property="og:type" content="article">
<meta property="og:site_name" content="맘폼">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{image_abs}">
<meta property="og:image:width" content="{img_w}">
<meta property="og:image:height" content="{img_h}">
<meta property="og:image:alt" content="{alt}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="{image_abs}">
<meta property="og:locale" content="ko_KR">
<meta name="theme-color" content="#FAF8F4">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="icon" type="image/png" sizes="48x48" href="/assets/favicon-48.png">
<link rel="icon" type="image/png" sizes="96x96" href="/assets/favicon-96.png">
<link rel="icon" type="image/png" sizes="192x192" href="/assets/icon-192.png">
<link rel="stylesheet" href="../assets/style.css">
{extra_style}
{PAGE_CSS}
<script type="application/ld+json">
{ld}
</script>
{ADS_GA}
</head>
<body>
<a class="skip-link" href="#main">본문으로 바로 가기</a>

{header}

<main id="main" class="tool">
  <div class="wrap">
    <nav class="breadcrumb no-print" aria-label="위치">{crumb}</nav>

    <div class="tool-head no-print item-head-extra">
      <h1>{h1}</h1>
      <div class="item-badges">{badges}</div>
      <p class="item-lead">{lead}</p>
    </div>

    <div class="workspace">
      <div>
        <section class="panel no-print">
          <h2><span class="dot"></span>도안 미리보기 · 인쇄</h2>
          <div class="field">
            <label for="childName">아이 이름</label>
            <input type="text" id="childName" placeholder="예: 하늘" autocomplete="off" maxlength="12">
            <span class="hint">도안의 ‘이름’ 칸에 들어가요</span>
          </div>
          <div class="btn-row" style="margin-top:8px">
            <button class="btn btn-primary" type="button" data-print>🖨 A4 인쇄</button>
            <button class="btn btn-sm btn-png" type="button" data-save-png onclick="if(window.HJ&amp;&amp;window.HJ.savePng)window.HJ.savePng();">🖼 PNG 저장</button>
            <a class="btn btn-sm" href="{hub_url}">{hub_label} 전체 보기</a>
          </div>
          <div class="item-info">{info}</div>
        </section>

        <div class="panel no-print item-panel" style="margin-top:16px">
          {secs}
        </div>
      </div>

      <div class="preview">
        <div class="preview-bar no-print">
          <span id="currentName">{preview_name}</span>
          <div class="btn-row"><button class="btn btn-sm" type="button" data-print>인쇄 / PDF</button></div>
        </div>
        <div id="printArea">
          {sheet}
        </div>
      </div>
    </div>

    <div class="related no-print">
      <h2>{related_title}</h2>
      <div class="related-grid">{rel}</div>
    </div>

    <div class="related no-print">
      <h2>함께 보면 좋은 도구</h2>
      <div class="related-grid">{hubs}</div>
    </div>

    <div class="ad-slot no-print" aria-hidden="true">
      <div>
        <div class="ad-label">ADVERTISEMENT</div>
        <div class="ad-note">애드센스 승인 후 이 자리에 광고가 표시됩니다.</div>
      </div>
    </div>
  </div>
</main>

{footer}

<script src="../assets/app.js"></script>
<script>
(function(){
  var inp = document.getElementById('childName');
  if (!inp) return;
  inp.addEventListener('input', function(){
    var name = this.value.trim() || '○○○';
    document.querySelectorAll('.nb-name').forEach(function(el){ el.textContent = name; });
    document.querySelectorAll('.nb-trace').forEach(function(el){ el.textContent = name; });
  });
})();
</script>
</body>
</html>
'''
    return (t.replace('{title}', esc(d['title'])).replace('{desc}', esc(d['desc'])).replace('{keywords}', esc(d['keywords'] + ', MOMFORM, 한장서식'))
            .replace('{url}', url).replace('{image_abs}', d['image_abs']).replace('{img_w}', str(d['img_w'])).replace('{img_h}', str(d['img_h']))
            .replace('{alt}', esc(d['alt'])).replace('{extra_style}', extra_style).replace('{PAGE_CSS}', PAGE_CSS)
            .replace('{ld}', json.dumps(ld, ensure_ascii=False, indent=2)).replace('{ADS_GA}', ADS_GA.strip())
            .replace('{header}', header_for(d['kind'])).replace('{crumb}', crumb_html).replace('{h1}', esc(d['h1']))
            .replace('{badges}', badges).replace('{lead}', d['lead']).replace('{hub_url}', d['hub_url']).replace('{hub_label}', esc(d['hub_label']))
            .replace('{info}', info).replace('{secs}', secs).replace('{preview_name}', esc(d['preview_name']))
            .replace('{sheet}', d['sheet']).replace('{related_title}', esc(d['related_title'])).replace('{rel}', rel)
            .replace('{hubs}', hubs).replace('{footer}', footer))

# ---------- 색칠 33 ----------
THEMES = {
    'easy':    {'name': '유아 도안',   'emoji': '🐣', 'age': '18개월~4세', 'level': '굵은 선 첫 색칠 도안', 'tip': '선이 굵고 요소가 적어 첫 색칠에 좋아요.'},
    'fairy':   {'name': '요정·공주',   'emoji': '✨', 'age': '4~7세',       'level': '고퀄 창작 선화',      'tip': '드레스·왕관·마법봉의 무늬를 색연필로 채우기 좋아요.'},
    'robot':   {'name': '변신로봇',    'emoji': '🤖', 'age': '4~8세',       'level': '고퀄 창작 선화',      'tip': '로봇 몸체를 여러 색으로 나누어 칠해 보세요.'},
    'vehicle': {'name': '탈것·우주',   'emoji': '🚒', 'age': '3~7세',       'level': '고퀄 창작 선화',      'tip': '사이렌·바퀴·별처럼 좋아하는 부분을 먼저 칠해 보세요.'},
    'animal':  {'name': '동물·바다',   'emoji': '🐼', 'age': '3~7세',       'level': '고퀄 창작 선화',      'tip': '동물의 털과 무늬를 여러 색으로 표현해 보세요.'},
    'job':     {'name': '파티·계절',   'emoji': '🎂', 'age': '3~7세',       'level': '고퀄 창작 선화',      'tip': '생일·겨울·봄처럼 계절 행사에 함께 쓰기 좋아요.'},
}
THEME_COUNT = {'easy': 6, 'fairy': 6, 'robot': 4, 'vehicle': 6, 'animal': 7, 'job': 4}
def cslug(key): return key.replace('_', '-')

manifest = []
for i, it in enumerate(coloring):
    th = THEMES[it['book']]
    slug = cslug(it['key'])
    w, h = img_size(it['img'])
    same = [x for x in coloring if x['book'] == it['book'] and x['key'] != it['key']]
    others = [x for x in coloring if x['key'] != it['key'] and x['book'] != it['book']]
    rel_items = same[:4] + others[:max(0, 4 - len(same[:4]))]
    rel = [(cslug(x['key']) + '.html', x['label'], THEMES[x['book']]['name']) for x in rel_items[:4]]
    title = f"{it['label']} 색칠공부 도안 무료 A4 인쇄 | 맘폼"
    desc = f"{it['alt']}. {th['name']} 테마 · {th['age']} · 아이 이름을 넣어 A4 한 장에 무료 인쇄하고 PNG로 저장하세요."
    assert len(title) <= 60, (title, len(title)); assert 60 <= len(desc) <= 150, (desc, len(desc))
    lead = f"{it['alt']}입니다. <b>{th['emoji']} {th['name']}</b> 테마 {THEME_COUNT[it['book']]}종 중 하나로, {th['age']} 아이가 색칠하기 좋은 {th['level']}입니다."
    html_page = page_html({
        'kind': 'coloring', 'slug': slug, 'title': title, 'desc': desc,
        'keywords': f"{it['label']} 색칠공부, {it['label']} 색칠 도안, {it['label']} 색칠공부 도안, {th['name']} 색칠공부, 유아 색칠공부, 무료 색칠공부, A4 색칠 도안, 색칠공부 도안 인쇄, 맘폼",
        'h1': f"{it['label']} 색칠공부 도안",
        'badges': [f"{th['emoji']} {th['name']}", th['age'], 'A4 1장', '무료 인쇄 · PNG 저장'],
        'lead': lead,
        'info': [('테마', f"{th['emoji']} {th['name']} ({THEME_COUNT[it['book']]}종)"), ('권장 연령', th['age']), ('난이도', th['level']),
                 ('형식', 'A4 210×297mm 1장 · 이름·날짜 칸'), ('용도', '가정·어린이집·유치원·학교 수업 무료 인쇄 (상업적 판매 금지)')],
        'body_sections': [
            ('이 도안의 특징', [
                f"<b>{it['label']}</b>은(는) {th['name']} 테마의 {th['level']}입니다. {th['tip']} 이름 칸과 날짜 칸이 있어 아이가 직접 이름을 쓰고 날짜를 남길 수 있습니다.",
                f"맘폼의 색칠 도안 33종은 캐릭터를 그대로 옮긴 그림이 아니라 이 사이트에서 직접 그린 창작 선화입니다. 가정·어린이집·유치원·학교 수업처럼 아이들과 함께 쓰는 용도로 자유롭게 인쇄해 주세요."]),
            ('이렇게 활용하세요', [('ul', [
                f"도안을 인쇄한 뒤 {it['label']}에서 눈에 띄는 부분부터 색을 골라 칠해 보세요.",
                f"같은 {th['name']} 테마의 다른 도안 2개를 나란히 칠해 색의 차이를 비교해 보세요.",
                "다 칠한 그림은 버리지 말고 날짜를 적어 벽이나 냉장고에 붙여 주세요. 몇 달 뒤 비교하면 아이의 손 힘과 집중력이 어떻게 자랐는지 보입니다."])]),
            ('A4에 꽉 차게 인쇄하는 방법', [
                "인쇄 창에서 용지를 <b>A4</b>, 배율을 <b>100%</b>, 여백을 ‘기본’ 또는 ‘최소’로 두세요. ‘페이지에 맞추기’를 켜면 여백이 생겨 그림이 작아질 수 있습니다. 80g 복사용지도 괜찮지만 색연필로 여러 번 칠할 계획이라면 100g 이상 도화용지를 추천합니다.",
                "인쇄가 어려운 앱(카카오톡·네이버·인스타그램) 안 브라우저라면 인쇄 버튼을 눌렀을 때 뜨는 안내에 따라 크롬·사파리 같은 외부 브라우저로 열어 주세요."]),
        ],
        'sheet': clean_sheet(it['raw'], 'coloring'),
        'preview_name': f"{it['label']} · A4 미리보기",
        'related_title': f"{th['name']} 테마와 이어지는 색칠 도안 4개",
        'related': rel,
        'hub_url': '../coloring.html', 'hub_label': '색칠 도안 33종',
        'crumbs': [('홈', '/'), ('색칠공부', '/coloring'), (it['label'], f'/c/{slug}')],
        'crumbs_visible': [('홈', '../index.html'), ('색칠공부', '../coloring.html'), (it['label'], '')],
        'image_abs': f"{SITE}/{it['img']}", 'img_w': w, 'img_h': h, 'alt': it['alt'],
        'hub_links': [('../coloring.html', '색칠 도안 33종', '유아 도안·요정·공주·로봇·탈것·동물·파티 33종'),
                      ('../jobs.html', '직업 15종', '직업명 한글·영어·설명·따라쓰기'),
                      ('../heritage.html', '한국 문화유산 12종', '거북선·첨성대·경복궁 색칠 도안'),
                      ('../sticker.html', '칭찬스티커판', '색칠 후 붙여 보기'),
                      ('../diary-dictation.html', '그림일기·독서록', '오늘의 그림을 일기로 남기기'),
                      ('../heroes.html', '우리나라를 빛낸 100명의 위인들', '1~5절 전곡 도안')],
    })
    open(os.path.join(OUT, slug + '.html'), 'w', encoding='utf-8').write(html_page)
    manifest.append({'kind': 'coloring', 'slug': slug, 'label': it['label'], 'title': title, 'desc': desc, 'url': f'/c/{slug}', 'hub': '/coloring', 'img': it['img']})

# ---------- 직업 15 ----------
for i, it in enumerate(jobs):
    slug = 'job-' + it['key']
    w, h = img_size(it['img'])
    rel_items = [jobs[(i + k) % len(jobs)] for k in range(1, 5)]
    rel = [('job-' + x['key'] + '.html', x['ko'], x['en']) for x in rel_items]
    title = f"{it['ko']} 직업 색칠공부 도안 무료 A4 인쇄 | 맘폼"
    desc = f"{it['desc']} {it['ko']}({it['en']}) 직업 색칠 도안으로 직업명 한글·영어 따라쓰기와 이름 칸을 함께 담아 A4로 무료 인쇄·PNG 저장하세요."
    assert len(title) <= 60, (title, len(title)); assert 60 <= len(desc) <= 150, (f"{it['ko']}:{len(desc)}", desc)
    lead = f"{it['desc']} <b>{it['ko']}({it['en']})</b> 직업 색칠공부 15종 중 하나입니다."
    html_page = page_html({
        'kind': 'jobs', 'slug': slug, 'title': title, 'desc': desc,
        'keywords': f"{it['ko']} 색칠공부, {it['ko']} 색칠 도안, {it['ko']} 직업 색칠공부, {it['en']} coloring, 직업 색칠공부, 직업 15종, 직업명 따라쓰기, 유아 직업 놀이, A4 색칠 도안, 맘폼",
        'h1': f"{it['ko']} 직업 색칠공부 도안",
        'badges': ['직업 15종', f"{it['ko']} · {it['en']}", 'A4 1장', '한글·영어 따라쓰기'],
        'lead': lead,
        'info': [('직업명', f"{it['ko']} · {it['en']}"), ('권장 연령', '4~8세'), ('형식', 'A4 210×297mm 1장 · 이름·날짜 칸'),
                 ('따라쓰기', '한글 이름 2칸 · 영어 4선지 · 이름 따라쓰기 2칸'), ('용도', '가정·어린이집·유치원·학교 수업 무료 인쇄 (상업적 판매 금지)')],
        'body_sections': [
            ('이 도안의 특징', [
                f"<b>{it['ko']}({it['en']})</b> 직업을 아이 눈높이의 일러스트와 한 줄 설명으로 소개합니다. {it['desc']}",
                "도안 아래에는 한글 직업명 두 칸, 영어 4선지 점선, 이름 따라쓰기 두 칸이 있어 색칠한 뒤 읽고 따라 쓰며 직업 이름을 자연스럽게 익힐 수 있습니다."]),
            ('이렇게 활용하세요', [('ul', [
                f"먼저 {it['ko']} 도안을 색칠하고, 아이와 함께 {it['ko']}이(가) 하는 일을 이야기해 보세요.",
                "한글 점선과 영어 4선지 점선을 따라 쓰며 직업 이름을 소리 내어 읽어 보세요.",
                "아이 이름을 넣으면 위쪽 이름 칸과 맨 아래 이름 따라쓰기 칸이 함께 바뀝니다."])]),
            ('인쇄 팁', [
                "인쇄 창에서 용지를 <b>A4</b>, 배율을 <b>100%</b>, 여백을 ‘기본’ 또는 ‘최소’로 두면 도안이 한 장을 채웁니다. 15종 전체를 묶어 미니 직업 책으로 만들고 싶다면 <a href=\"../jobs.html\">직업 15종</a> 페이지의 전체 인쇄를 이용하세요."]),
        ],
        'sheet': clean_sheet(it['raw'], 'jobs'),
        'preview_name': f"{it['label']} · A4 미리보기",
        'related_title': '같은 직업 색칠공부 15종 — 이어지는 도안 4개',
        'related': rel,
        'hub_url': '../jobs.html', 'hub_label': '직업 15종',
        'crumbs': [('홈', '/'), ('색칠공부', '/coloring'), ('직업 15종', '/jobs'), (it['ko'], f'/c/{slug}')],
        'crumbs_visible': [('홈', '../index.html'), ('색칠공부', '../coloring.html'), ('직업 15종', '../jobs.html'), (it['ko'], '')],
        'image_abs': f"{SITE}/{it['img']}", 'img_w': w, 'img_h': h, 'alt': it['alt'],
        'extra_style': JOBS_STYLE,
        'hub_links': [('../jobs.html', '직업 15종', '직업명 한글·영어·설명·따라쓰기 색칠 도안'),
                      ('../coloring.html', '색칠 도안 33종', '유아 도안·요정·공주·로봇·탈것·동물·파티 33종'),
                      ('../hangul.html?tab=cons', '한글 자음 따라쓰기 (ㄱ~ㅎ)', '자음 ㄱ~ㅎ 14자 점선 학습지 · 나머지 탭은 함께 쓰면 좋은 학습지'),
                      ('../sticker.html', '칭찬스티커판', '직업 이름을 따라 쓴 뒤 붙여 보기'),
                      ('../diary-dictation.html', '그림일기·독서록', '오늘의 직업 이야기를 일기로 남기기')],
    })
    open(os.path.join(OUT, slug + '.html'), 'w', encoding='utf-8').write(html_page)
    manifest.append({'kind': 'jobs', 'slug': slug, 'label': it['ko'], 'title': title, 'desc': desc, 'url': f'/c/{slug}', 'hub': '/jobs', 'img': it['img']})

# ---------- 문화유산 12 ----------
for i, it in enumerate(heritage):
    slug = 'heritage-' + it['key'].replace('_', '-')
    w, h = img_size(it['img'])
    rel_items = [heritage[(i + k) % len(heritage)] for k in range(1, 5)]
    rel = [('heritage-' + x['key'].replace('_', '-') + '.html', x['label'], x['era']) for x in rel_items]
    era_short = it['era'].replace(' · ', ' ')
    title = f"{it['label']} 색칠공부 도안 무료 A4 인쇄 — {era_short} | 맘폼"
    desc = f"{it['deed']} {it['label']}({it['era']}) 색칠 도안으로 A4로 무료 인쇄·PNG 저장하세요."
    assert len(title) <= 60, (title, len(title)); assert 60 <= len(desc) <= 150, (f"{it['label']}:{len(desc)}", desc)
    lead = f"{it['deed']} <b>{it['label']}</b>은(는) 한국 문화유산 색칠공부 12종 중 하나입니다."
    facts_str = ' · '.join(f"{k} {v}" for k, v in it['facts'])
    html_page = page_html({
        'kind': 'heritage', 'slug': slug, 'title': title, 'desc': desc,
        'keywords': f"{it['label']} 색칠공부, {it['label']} 색칠 도안, {it['label']} 문화유산, 한국 문화유산 색칠공부, {era_short}, 역사 색칠 도안, A4 색칠 도안, 맘폼",
        'h1': f"{it['label']} 문화유산 색칠공부 도안",
        'badges': ['한국 문화유산 12종', it['era'], 'A4 1장', '이름 따라쓰기'],
        'lead': lead,
        'info': [('시대·지정', era_short), ('성격', facts_str), ('권장 연령', '5~10세 (초등 저학년 이상)'),
                 ('형식', 'A4 210×297mm 1장 · 이름 따라쓰기 칸'), ('용도', '가정·어린이집·유치원·학교 수업 무료 인쇄 (상업적 판매 금지)')],
        'body_sections': [
            ('이 도안의 특징', [
                f"<b>{it['label']}</b> 도안에는 이름과 시대·지정 정보({facts_str})가 함께 들어 있어, 색칠하면서 우리 문화유산의 이름과 시대를 자연스럽게 기억할 수 있습니다.",
                f"{it['deed']}" + " 맨 아래에는 이름 따라쓰기 칸이 있어 아이가 자기 이름을 써 볼 수 있습니다."]),
            ('이렇게 활용하세요', [('ul', [
                f"{it['label']} 도안을 색칠한 뒤, 시대와 함께 어떤 모습인지 아이와 이야기해 보세요.",
                "아래 이름 따라쓰기 칸에 아이 이름을 따라 써 보세요. 위쪽 ‘아이 이름’에 이름을 넣으면 자동으로 채워집니다.",
                "한국 문화유산 12종을 모두 모아 나만의 문화유산 색칠 책으로 묶어 보세요."])]),
            ('인쇄 팁', [
                "인쇄 창에서 용지를 <b>A4</b>, 배율을 <b>100%</b>, 여백을 ‘기본’ 또는 ‘최소’로 두세요. 12종 전체를 한 번에 인쇄하려면 <a href=\"../heritage.html\">한국 문화유산 12종</a> 페이지의 전체 인쇄를 이용하세요."]),
        ],
        'sheet': clean_sheet(it['raw'], 'heritage'),
        'preview_name': f"{it['label']} · {it['era']} · A4 미리보기",
        'related_title': '한국 문화유산 12종 — 이어지는 도안 4개',
        'related': rel,
        'hub_url': '../heritage.html', 'hub_label': '한국 문화유산 12종',
        'crumbs': [('홈', '/'), ('색칠공부', '/coloring'), ('한국 문화유산 12종', '/heritage'), (it['label'], f'/c/{slug}')],
        'crumbs_visible': [('홈', '../index.html'), ('색칠공부', '../coloring.html'), ('한국 문화유산 12종', '../heritage.html'), (it['label'], '')],
        'image_abs': f"{SITE}/{it['img']}", 'img_w': w, 'img_h': h, 'alt': it['alt'],
        'extra_style': HERITAGE_STYLE,
        'hub_links': [('../heritage.html', '한국 문화유산 12종', '거북선·첨성대·경복궁·훈민정음 색칠 도안'),
                      ('../coloring.html', '색칠 도안 33종', '유아 도안·요정·공주·로봇·탈것·동물·파티 33종'),
                      ('../heroes.html', '우리나라를 빛낸 100명의 위인들', '1~5절 전곡 도안 · 노래 가사·업적'),
                      ('../hanja8.html', '한자 전 급수', '한국어문회 8급~1급 3,500자'),
                      ('../cert-roadmap.html', '유아·초등 자격증 로드맵', '5~7세~초등 고학년 자격·인증 기준표 2장'),
                      ('../proverbs.html', '속담·사자성어 200선·맞춤법 50', '속담 100·사자성어 100·맞춤법·띄어쓰기 50')],
    })
    open(os.path.join(OUT, slug + '.html'), 'w', encoding='utf-8').write(html_page)
    manifest.append({'kind': 'heritage', 'slug': slug, 'label': it['label'], 'title': title, 'desc': desc, 'url': f'/c/{slug}', 'hub': '/heritage', 'img': it['img']})

print(f"generated {len(manifest)} pages in {OUT}/")
kinds = {}
for m in manifest: kinds[m['kind']] = kinds.get(m['kind'], 0) + 1
print(kinds)
