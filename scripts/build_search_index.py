#!/usr/bin/env python3
# 맘폼(MOMFORM) 통합 검색 인덱스 빌더 → assets/data/search-index.json
#   색인 대상: 전체 도구·서식·학습지 페이지, 개별 색칠 60(c/*.html), 위인 74, 국기 196,
#              나들이·키즈카페 77(+ 전국 공공 키즈카페 안내), 계산기·세금 하위 계산기
#   각 항목: {t:제목, c:카테고리, u:링크, d:설명, k:키워드, ch:제목 초성, kh:키워드 초성}
#   사용: python3 scripts/build_search_index.py  (저장소 루트에서 실행)
import os, re, json, html, glob

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

def strip_tags(x):
    return html.unescape(re.sub(r'<[^>]+>', ' ', x or '')).replace('\xa0', ' ').strip()

def norm_ws(x):
    return re.sub(r'\s+', ' ', x or '').strip()

INITIALS = 'ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ'
def chosung(text):
    out = []
    for ch in text or '':
        code = ord(ch)
        if 0xAC00 <= code <= 0xD7A3:
            out.append(INITIALS[(code - 0xAC00) // 588])
        elif ch.isalnum() and ord(ch) < 128:
            out.append(ch.lower())
    return ''.join(out)

def meta_content(src, attr, name):
    m = re.search(r'<meta %s="%s" content="([^"]*)"' % (attr, name), src)
    return html.unescape(m.group(1)) if m else ''

BRAND_WORDS = {'맘폼', 'MOMFORM', '한장서식'}
def clean_keywords(kw):
    parts = [p.strip() for p in (kw or '').split(',') if p.strip()]
    parts = [p for p in parts if p not in BRAND_WORDS]
    # 중복 제거(순서 유지)
    seen, out = set(), []
    for p in parts:
        if p not in seen:
            seen.add(p); out.append(p)
    return ', '.join(out)

items = []
seen_urls = set()
def add(t, c, u, d='', k='', ch=None, kh=None):
    if u in seen_urls:
        return
    seen_urls.add(u)
    t = norm_ws(t); c = norm_ws(c); d = norm_ws(d); k = norm_ws(k)
    items.append({'t': t, 'c': c, 'u': u, 'd': d[:120], 'k': k,
                  'ch': ch if ch is not None else chosung(t),
                  'kh': kh if kh is not None else chosung(k)})

# ---------- 1) 루트 도구 페이지 ----------
PAGES = [
 ('exp.html', '교외체험학습 신청서·보고서', '서식'),
 ('absent.html', '결석계·결석 신고서', '서식'),
 ('sticker.html', '칭찬스티커판', '서식'),
 ('move.html', '이사 체크리스트', '서식'),
 ('prep.html', '입학·입소 준비물', '서식'),
 ('school-safety.html', '학교폭력·관계심리 상황별 대처 17 & 피해 기록지', '사고력'),
 ('coloring.html', '테마 색칠 33종', '색칠공부'),
 ('jobs.html', '직업 색칠 15종', '색칠공부'),
 ('heritage.html', '한국 문화유산 12종', '색칠공부'),
 ('heroes.html', '우리나라를 빛낸 100명의 위인들 색칠공부', '색칠공부'),
 ('countries.html', '세계 국기 색칠 196개국', '색칠공부'),
 ('origami.html', '종이접기 12종 — 단계별 접기 도해', '종이접기'),
 ('hangul.html', '한글 따라쓰기', '학습지'),
 ('alphabet.html', '알파벳 쓰기', '학습지'),
 ('math-print.html', '수학 학습지 — 시계·구구단·초등 연산', '학습지'),
 ('concept-board.html', '개념 칠판 — 한 단계씩 그려 배우는 수학·영어 개념', '학습지'),
 ('maze.html', '미로찾기', '학습지'),
 ('proverbs.html', '속담·사자성어 100선', '학습지'),
 ('kids-news.html', '어린이 생각 신문지 — 내 신문 만들기·문해력 퀴즈', '학습지'),
 ('diary-dictation.html', '받아쓰기·그림일기·독서록', '학습지'),
 ('hanja8.html', '한자 전 급수 · 자격증', '학습지'),
 ('english-videos.html', '연령별 영어 영상', '학습지'),
 ('english-course.html', '영어 2~8단계 풀코스', '학습지'),
 ('english-books.html', '영어 원서 단계별 추천', '학습지'),
 ('alphablocks.html', '알파블록스 파닉스 워크지', '학습지'),
 ('video-worksheets.html', '영어 영상 연계 워크지', '학습지'),
 ('salary-calc.html', '연봉 실수령액 계산기', '계산기'),
 ('unemployment-calc.html', '실업급여 계산기', '계산기'),
 ('severance-calc.html', '퇴직금 계산기', '계산기'),
 ('savings-calc.html', '예금·적금 이자 계산기', '계산기'),
 ('tax-calc.html', '세금 계산기', '계산기'),
 ('loan-calc.html', '대출이자 계산기', '계산기'),
 ('kids-places.html', '나들이·키즈 호텔', '나들이'),
 ('events.html', '커피쿠폰·이벤트', '공구·이벤트'),
 ('gonggu.html', '인스타 공구 캘린더', '공구·이벤트'),
 ('gifts.html', '아이 학습 선물 추천 — 연령·가격대별 39선', '선물추천'),
 ('books.html', '연령별 책 추천 — 한국어 그림책·전집 35 + 영어 원서 27', '학습지'),
 ('christmas.html', '크리스마스 산타 특집 — 산타 이벤트 7 + 저자극 영어 영상 13', '나들이'),
 ('growth.html', '어린이 키 성장·영양제·운동 — 영양제 12종 비교·중복 상한 체크기·영양소 8종·운동 루틴', '학습지'),
]
for fn, title, cat in PAGES:
    if not os.path.exists(fn):
        continue
    src = open(fn, encoding='utf-8').read()
    h1m = re.search(r'<h1[^>]*>(.*?)</h1>', src, re.S)
    h1 = strip_tags(h1m.group(1)) if h1m else ''
    t = title if title else h1
    kw = clean_keywords(meta_content(src, 'name', 'keywords'))
    desc = meta_content(src, 'name', 'description')
    add(t, cat, fn, desc, kw)
    # H1이 제목과 다르면 검색어로 함께 잡히도록 키워드에 추가
    if h1 and h1 not in t:
        items[-1]['k'] = (items[-1]['k'] + ', ' + h1).strip(', ')
        items[-1]['kh'] = chosung(items[-1]['k'])

# 계산기 하위 모드(세금 계산기 4탭) — URL 쿼리 파라미터 딥링크
for u, t, k in [
 ('tax-calc.html?calc=withhold', '프리랜서 3.3% 원천징수 계산기', '프리랜서 3.3%, 원천징수, 세전 실수령, 실수령액 세전 역산, 사업소득세'),
 ('tax-calc.html?calc=income', '종합소득세 계산기', '종합소득세, 5월 신고, 필요경비, 소득공제, 기납부세액'),
 ('tax-calc.html?calc=gift', '증여세 계산기', '증여세, 증여재산 공제, 직계존속, 배우자 증여, 10년 합산'),
 ('tax-calc.html?calc=acq', '주택 취득세 계산기', '주택 취득세, 지방교육세, 농어촌특별세, 6억 9억'),
]:
    add(t, '계산기', u, k.split(',')[0] + ' 등', k)

# ---------- 2) 개별 색칠 도안 60 (c/*.html) ----------
for fpath in sorted(glob.glob('c/*.html')):
    src = open(fpath, encoding='utf-8').read()
    h1m = re.search(r'<h1[^>]*>(.*?)</h1>', src, re.S)
    t = strip_tags(h1m.group(1)) if h1m else strip_tags(re.search(r'<title>(.*?)</title>', src).group(1)).split('|')[0].strip()
    desc = meta_content(src, 'name', 'description')
    kw = clean_keywords(meta_content(src, 'name', 'keywords'))
    slug = os.path.basename(fpath)
    add(t, '색칠공부', 'c/' + slug, desc, kw)

# ---------- 3) 위인 74 (heroes.html?item=key) ----------
hsrc = open('heroes.html', encoding='utf-8').read()
for m in re.finditer(r'<article class="paper color-sheet img-sheet hero-sheet[^"]*" data-key="([^"]+)" data-label="([^"]+)" data-era="([^"]+)"[^>]*>(.*?)</article>', hsrc, re.S):
    key, label, era, body = m.group(1), m.group(2), m.group(3), m.group(4)
    deed = re.search(r'<p class="hero-deed">(.*?)</p>', body, re.S)
    lyric = re.search(r'<p class="hero-lyric">(.*?)</p>', body, re.S)
    deed_s = strip_tags(deed.group(1)) if deed else ''
    lyric_s = strip_tags(lyric.group(1)).strip('“”" ') if lyric else ''
    t = f'{label} 위인 색칠공부 도안'
    k = f'{label}, {era}, 위인 색칠공부, 우리나라를 빛낸 100명의 위인들' + (', ' + lyric_s if lyric_s else '')
    d = f'{era} · {deed_s}'
    add(t, '위인 색칠공부', 'heroes.html?item=' + key, d, k)

# ---------- 4) 세계 국기 196 (countries.html?c=id) ----------
csrc = open('countries.html', encoding='utf-8').read()
cm = re.search(r'var CTRY = (\[.*?\]);\s*\n', csrc, re.S)
assert cm, 'CTRY not found'
ctry = json.loads(cm.group(1))
for c in ctry:
    ko, en, cap, cap_en, id_ = c['ko'], c['en'], c['cap'], c['capEn'], c['id']
    t = f'{ko} 국기 색칠 — 수도 {cap}'
    k = f'{ko}, {en}, {cap}, {cap_en}, {c["contKo"]}, 국기 색칠, 세계 국기'
    d = c.get('tip', '')
    add(t, '세계 국기 색칠', 'countries.html?c=' + id_, d, k, ch=chosung(ko + ' ' + en + ' ' + cap))

# ---------- 5) 나들이·키즈카페 77 (kids-places.html?place=place-N) ----------
ksrc = open('kids-places.html', encoding='utf-8').read()
TYPE_CAT = {'spot': '무료 나들이', 'class': '공공 놀이·키즈카페', 'hotel': '키즈 호텔'}
for m in re.finditer(r'<article class="place-card" id="(place-\d+)" data-region="([^"]+)" data-type="([^"]+)">(.*?)</article>', ksrc, re.S):
    pid, region, typ, body = m.group(1), m.group(2), m.group(3), m.group(4)
    h3 = re.search(r'<h3>(.*?)</h3>', body, re.S)
    sub = re.search(r'<p class="pc-sub">(.*?)</p>', body, re.S)
    title = strip_tags(h3.group(1)) if h3 else ''
    sub_s = strip_tags(sub.group(1)) if sub else ''
    meta = {strip_tags(k): strip_tags(v) for k, v in re.findall(r'<div><dt>(.*?)</dt><dd>(.*?)</dd></div>', body, re.S)}
    fee = meta.get('요금', ''); age = meta.get('연령', ''); tip = meta.get('팁', ''); chk = meta.get('확인', '')
    d = ' · '.join(x for x in [sub_s, fee[:45], age[:40]] if x)
    k = ', '.join(x for x in [title, sub_s, fee[:60], age[:50], tip[:50], chk[:40], '키즈카페', '놀이터', '나들이'] if x)
    add(title, TYPE_CAT.get(typ, '나들이'), 'kids-places.html?place=' + pid, d, k)

# 전국 공공 키즈카페 안내 섹션 + 수원시민 단독 이용 불가 시설(안내표에만 있음)
add('전국 공공 키즈카페 (수원시민 이용 가능) 안내', '공공 놀이·키즈카페', 'kids-places.html#national-kids-cafe',
    '인천 아이사랑꿈터·김포·대구·대전·부산·세종 이용 조건·요금·주의·확인일 2026-12-21',
    '전국 공공 키즈카페, 인천 아이사랑꿈터, 연수 꿈빛나래, 강화행복키즈카페, 김포 아이사랑놀이터, 고양어린이박물관, 대구 드림팡팡, 대구 아이봄, 대구 서변부키랜드, 대구 네버랜드, 대전 놀이체험실, 대덕 놀이체험실, 너나우리놀이터, 나무상상놀이터, 부산 들락날락, 부산형 키즈카페, 세종 공동육아나눔터, 세종형 실내놀이터, 세종 모두의 놀이터')
for t, k in [
 ('부천 아이♥맘카페 (수원시민 단독 이용 불가)', '부천 아이러브맘카페, 부천시민 전용'),
 ('고양 아이똑똑 고양놀이터 (수원시민 단독 이용 불가)', '고양 아이똑똑 고양놀이터, 고양시 거주 전용'),
 ('안양 아이사랑놀이터 꿈놀이터 (수원시민 단독 이용 불가)', '안양 꿈놀이터, 만 36개월 이하, 안양시 거주 재직'),
 ('평택 아이사랑놀이터 (수원시민 단독 이용 불가)', '평택 아이사랑놀이터, 평택시민 동반'),
 ('파주 아이사랑놀이터 (수원시민 단독 이용 불가)', '파주 아이사랑놀이터 문산관 금촌관, 파주시 거주'),
 ('광주 키움뜰 실내놀이터 (수원시민 단독 이용 불가)', '광주 키움뜰, 전남광주통합특별시 관내'),
 ('광주 동구 아이꿈터 (수원시민 단독 이용 불가)', '광주 동구 아이꿈터, 동구 거주 재직'),
]:
    add(t, '공공 놀이·키즈카페', 'kids-places.html#national-kids-cafe', '수원시민 단독 이용 불가 — 헛걸음 방지 안내표 참고', k)

# ---------- 6) 어린이 생각 신문지 — 배경지식 기사 8편 (kids-news.html#article-id) ----------
if os.path.exists('kids-news.html'):
    ksrc = open('kids-news.html', encoding='utf-8').read()
    km = re.search(r'window\.KN_ARTICLES = (\[.*\]);\n', ksrc)
    if km:
        for a in json.loads(km.group(1)):
            kw = ', '.join([a['title'], a['cat'], '어린이 기사', '배경지식', '문해력 퀴즈', '어린이 신문'] + [w[0] for w in a.get('words', [])])
            add(a['title'], '학습지', 'kids-news.html#article-' + a['id'], a['fact'], kw)

# ---------- 7) 종이접기 12종 (origami.html#id) ----------
if os.path.exists('origami.html'):
    osrc = open('origami.html', encoding='utf-8').read()
    om = re.search(r'window\.OG_DATA = (\[.*?\]);', osrc, re.S)
    if om:
        for d in json.loads(om.group(1)):
            kws = [d['name'], d['emoji'] + ' ' + d['name'], '종이접기', '종이접기 도해', d['levelLabel'], d['papers'], '쉬운 종이접기', '색종이 접기']
            if d['id'] == 'claw':
                kws += ['용발톱 접기', '아이스크림 접기', '종이 발톱', '할로윈 발톱']
            if d['id'] == 'ttakji':
                kws += ['딱지 접기', '딱지 만들기', '고무줄 딱지']
            if d['id'] == 'boat':
                kws += ['종이배 접기', '배 접기', '물에 뜨는 배']
            if d['id'] == 'frog':
                kws += ['점프 개구리', '뛰는 개구리', '개구리 접기']
            if d['id'] == 'plane':
                kws += ['종이비행기 접기', '비행기 접기', '다트 비행기']
            if d['id'] == 'crown':
                kws += ['왕관 접기', '종이 왕관', '공주 왕관']
            if d['id'] == 'dog':
                kws += ['강아지 얼굴 접기', '강아지 접기']
            if d['id'] == 'heart':
                kws += ['하트 접기', '종이 하트', '하트 만들기']
            if d['id'] == 'fox':
                kws += ['여우 얼굴 접기', '고양이 얼굴 접기', '여우 접기', '고양이 접기']
            if d['id'] == 'cup':
                kws += ['종이컵 접기', '컵 접기', '소꿉놀이 컵']
            if d['id'] == 'crane':
                kws += ['종이학 접기', '학 접기', '두루미 접기', '학접기 기본형']
            if d['id'] == 'starbox':
                kws += ['별상자', '사각 상자 접기', '종이 상자', '상자 접기']
            desc = d['summary'] + ' ' + d['papers'] + ' · ' + str(len(d['steps'])) + '단계 · ' + d['time'] + '. ' + ' '.join(d['tips'][:1])
            add(d['name'] + ' 종이접기 도해', '종이접기', 'origami.html#' + d['id'], desc, ', '.join(kws))

# ---------- 8) 연령별 책 추천 62권 (books.html#book-N) ----------
if os.path.exists('books.html'):
    bsrc = open('books.html', encoding='utf-8').read()
    for m in re.finditer(r'<article class="gf-card bk-card" id="(book-\d+)"[^>]*data-bk-age="([^"]+)" data-bk-lang="([^"]+)" data-bk-types="([^"]+)"[^>]*>(.*?)</article>', bsrc, re.S):
        bid, age, lang, types, body = m.group(1), m.group(2), m.group(3), m.group(4), m.group(5)
        nm = re.search(r'<h3 class="gf-name">(.*?)</h3>', body, re.S)
        br = re.search(r'<p class="gf-brand">(.*?)<span', body, re.S)
        pr = re.search(r'<p class="gf-price"><b>(.*?)</b></p>', body, re.S)
        name = strip_tags(nm.group(1)) if nm else ''
        brand = strip_tags(br.group(1)) if br else ''
        price = strip_tags(pr.group(1)) if pr else ''
        tg = [strip_tags(x) for x in re.findall(r'<span class="gf-tag[^"]*">(.*?)</span>', body, re.S)]
        age_l = tg[0] if tg else ''
        tlist = types.split('|')
        k = ', '.join(x for x in [name, brand, age_l, '연령별 책 추천', '그림책', '전집', '영어 원서' if lang == 'en' else '한국어 그림책'] + tlist + tg if x)
        d = ' · '.join(x for x in [brand, price, ' / '.join(tlist)] if x)
        add(name + ' — ' + age_l + (' 영어 원서' if lang == 'en' else ' 그림책·전집'), '책 추천', 'books.html#' + bid, d, k)

# ---------- 9) 크리스마스 산타 특집 20 (christmas.html#cf-N) ----------
if os.path.exists('christmas.html'):
    xsrc = open('christmas.html', encoding='utf-8').read()
    for m in re.finditer(r'<article class="gf-card cf-card" id="(cf-\d+)"[^>]*data-cf-group="([^"]+)" data-cf-plat="([^"]+)"[^>]*>(.*?)</article>', xsrc, re.S):
        cid, grp, plat, body = m.group(1), m.group(2), m.group(3), m.group(4)
        nm = re.search(r'<h3 class="gf-name">(.*?)</h3>', body, re.S)
        br = re.search(r'<p class="gf-brand">(.*?)<span', body, re.S)
        name = strip_tags(nm.group(1)) if nm else ''
        brand = strip_tags(br.group(1)) if br else ''
        tg = [strip_tags(x) for x in re.findall(r'<span class="gf-tag[^"]*">(.*?)</span>', body, re.S)]
        cat = '산타 이벤트' if grp == 'santa' else '저자극 영어 영상'
        k = ', '.join(x for x in [name, brand, cat, '크리스마스', '산타 특집'] + tg if x)
        add(name + ' — ' + cat, '크리스마스', 'christmas.html#' + cid, brand + ' · ' + ' / '.join(tg[:3]), k)

# ---------- 저장 ----------
os.makedirs('assets/data', exist_ok=True)
out = 'assets/data/search-index.json'
with open(out, 'w', encoding='utf-8') as f:
    json.dump(items, f, ensure_ascii=False, separators=(',', ':'))
print('search index written:', out, 'items:', len(items), 'bytes:', os.path.getsize(out))
from collections import Counter
print(Counter(i['c'] for i in items))
