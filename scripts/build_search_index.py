#!/usr/bin/env python3
# 맘폼(MOMFORM) 통합 검색 인덱스 빌더 → assets/data/search-index.json
#   색인 대상: 전체 도구·서식·학습지 페이지, 개별 색칠 60(c/*.html), 우리나라를 빛낸 100명의 위인들, 국기 196,
#              나들이·키즈카페 77(+ 전국 공공 키즈카페 안내), 계산기·세금 하위 계산기
#   각 항목: {t:제목, c:카테고리, u:링크, d:설명, k:키워드, ch:제목 초성, kh:키워드 초성}
#   사용: python3 scripts/build_search_index.py  (저장소 루트에서 실행)
import os, re, json, html, glob, urllib.parse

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
 ('exp.html', '교외체험학습 신청서·보고서', '서식·계산기'),
 ('absent.html', '결석계·결석 신고서', '서식·계산기'),
 ('sticker.html', '칭찬스티커판', '육아·건강'),
 ('school-ready.html', '입학 전 체크리스트 29 — 예비 초1 입학 준비 A4 2장 무료 인쇄', '서식·계산기'),
 ('child-meal.html', '유아 식단·제철 반찬 달력 — 1~12월 제철 농산물·반찬3·국1·간식 조합·배식량·알레르기 19종', '육아·건강'),
 ('school-safety.html', '학교폭력·관계심리 상황별 대처 22 & 피해 기록지', '육아·건강'),
 ('media-safety.html', '미디어·AI 육아 가이드 — 유튜브 쇼츠 줄이는 설정 3·아이 사진 딥페이크 예방·AI 시대 부모 체크리스트 4', '육아·건강'),
 ('discipline.html', '연령·상황별 훈육법 17 — 아이 말에 바로 쓰는 대체 한마디', '육아·건강'),
 ('parenting-tips.html', '엄마표 생활·대화 팁 — 아침 루틴·감정 놀이·하원 후 질문·아이 자존감·마음을 키우는 대화 팁 8가지', '육아·건강'),
 ('coloring.html', '색칠 도안 33종', '학습지·색칠'),
 ('jobs.html', '직업 15종', '학습지·색칠'),
 ('heritage.html', '한국 문화유산 12종', '학습지·색칠'),
 ('heroes.html', '우리나라를 빛낸 100명의 위인들', '학습지·색칠'),
 ('countries.html', '세계 국기 196개국', '학습지·색칠'),
 ('origami.html', '종이접기·종이놀이 86종 — 단계별 접기 도해', '학습지·색칠'),
 ('math-roadmap.html', '수학 로드맵 (유아~수능) — 유아·초등·중등·고등·수능 단원·핵심 공식', '학습지·색칠'),
 ('math-basic.html', '기초 연산·수세기 — 1~20 따라쓰기·1~100 빈칸·덧셈뺄셈·곱셈나눗셈', '학습지·색칠'),
 ('math-times.html', '구구단 연습 — 2~9단 구구단 학습지·눌러서 답 보기', '학습지·색칠'),
 ('math-clock.html', '시계 보기 — 시곗바늘 읽기 학습지·바늘 돌려보기', '학습지·색칠'),
 ('math-fractions.html', '분수·도형·단위 — 분수·소수·도형 둘레·넓이·화폐·단위', '학습지·색칠'),
 ('maze.html', '미로찾기', '학습지·색칠'),
 ('line-tracing.html', '선긋기 활동지 — 7단계 50장 (직선·대각선·지그재그·물결·소용돌이·도형·길 따라가기)', '학습지·색칠'),
 ('supersimple-songs.html', '슈퍼심플송 전곡 워크지 — 고유 405곡 (영단어 따라쓰기·한글 뜻 선잇기·곡 활동·공식 영상)', '학습지·색칠'),
 ('thinking.html', '시지각·사고력 퍼즐 12종 — 같은 그림·규칙·미로 길·그림자·틀린 그림·대칭·점 잇기', '학습지·색칠'),
 ('hanja8.html', '한자 전 급수', '학습지·색칠'),
 ('cert-roadmap.html', '유아·초등 자격증 로드맵 — 5~7세·초등 저학년·고학년 자격·인증 기준표 2장', '육아·건강'),
 ('salary-calc.html', '연봉 실수령액 계산기', '서식·계산기'),
 ('unemployment-calc.html', '실업급여 계산기', '서식·계산기'),
 ('severance-calc.html', '퇴직금 계산기', '서식·계산기'),
 ('savings-calc.html', '예금·적금 이자 계산기', '서식·계산기'),
 ('tax-calc.html', '세금 계산기', '서식·계산기'),
 ('loan-calc.html', '대출이자 계산기', '서식·계산기'),
 ('kids-places.html', '나들이·키즈 호텔', '나들이·산타'),
 ('events.html', '커피쿠폰·이벤트', '공구·이벤트·선물'),
 ('gonggu.html', '인스타 공구 캘린더', '공구·이벤트·선물'),
 ('gifts.html', '아이 학습 선물 추천 — 연령·가격대별 65선', '공구·이벤트·선물'),
 ('books.html', '연령별 책 추천 — 한국어 그림책·전집 435 + 영어 원서 92 (527권)', '학습지·색칠'),
 ('christmas.html', '크리스마스 산타 특집 — 산타 이벤트 7 + 저자극 영어 영상 13', '나들이·산타'),
 ('popups.html', '팝업·전시 캘린더 — 전국 8권역 한시 전시·팝업·시즌 행사 181곳', '나들이·산타'),
 ('growth.html', '어린이 키 성장·영양제·운동 — 속설·팩트 7·운동 8동작·골든타임 체크리스트 13', '육아·건강'),
 ('supplements.html', '어린이 영양제·상한 체크 — 영양제 34종 연령별 상한 비교·영양소 8종 기준표', '육아·건강'),
 ('korean-videos.html', '한국어 영상 추천 — 유아·어린이 19작품 98개 영상 + EBS 무료 과학 실험 영상 3선', '학습지·색칠'),
 ('science-qa.html', '호기심 과학 Q&A 34 — 무료 가상 실험실 4곳·과학 실험 영상 3선·A4 활동지', '학습지·색칠'),
]
def add_page(fn, title, cat):
    if not os.path.exists(fn):
        return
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

for fn, title, cat in PAGES:
    add_page(fn, title, cat)

# 유아 식단·제철 반찬 달력 하위 보기 딥링크
if os.path.exists('child-meal.html'):
    add('1인 1회 적정 배식량·어린이집 급식 수칙', '육아·건강', 'child-meal.html?view=portion',
        '만 1~2세·3~5세·초등 배식량 · 어린이집 식단 수칙 9 · 저염·당류·편식 지도',
        '배식량, 1인 1회 적정 배식량, 어린이집 급식 수칙, 어린이집 식단, 저염, 당류, 편식 지도')
    add('알레르기 유발식품 19종·관리 포인트', '육아·건강', 'child-meal.html?view=allergy',
        '난류·우유·대두·밀 등 19종 + 관리 포인트 9',
        '알레르기 19종, 식품알레르기, 알레르기 유발식품, 대체식, 제거식, 아나필락시스')

# 계산기 하위 모드(세금 계산기 4탭) — URL 쿼리 파라미터 딥링크
for u, t, k in [
 ('tax-calc.html?calc=withhold', '프리랜서 3.3% 원천징수 계산기', '프리랜서 3.3%, 원천징수, 세전 실수령, 실수령액 세전 역산, 사업소득세'),
 ('tax-calc.html?calc=income', '종합소득세 계산기', '종합소득세, 5월 신고, 필요경비, 소득공제, 기납부세액'),
 ('tax-calc.html?calc=gift', '증여세 계산기', '증여세, 증여재산 공제, 직계존속, 배우자 증여, 10년 합산'),
 ('tax-calc.html?calc=acq', '주택 취득세 계산기', '주택 취득세, 지방교육세, 농어촌특별세, 6억 9억'),
]:
    add(t, '서식·계산기', u, k.split(',')[0] + ' 등', k)

# ---------- 1-b) 국어 12종 — 2027-01-02 네이버 실측 검색량 기준 이름(유아 5종 + 초등 6종) ----------
#   ① 선긋기 활동지 ② 이름 따라쓰기 ③ 한글 자음모음(자음 19+모음 21 통합) ④ 한글 낱말쓰기(받침 64낱말) ⑤ 한글 놀이 학습지 40종
#   ⑥ 받아쓰기 급수표 1~10급 ⑦ 그림일기장
#   ⑧ 초등 일기 쓰기 ⑨ 일기장 ⑩ 사자성어·속담 200선·맞춤법 50 ⑪ 어린이신문 ⑫ 독서록
#   외곽 4종: 한글 따라쓰기 800 · 글씨 연습 200 · 문해력 · 어휘력 1,000
KO_TABS = {
    'hangul.html?tab=cons': ('한글 자음모음', '자음 19자 + 모음 21자 · 전체 40자 인쇄',
     '한글 자음모음, 자음모음, 한글자음모음, 한글 자음모음 쓰기, 한글 자음 따라쓰기, 한글 모음 따라쓰기, 자음 19자, 모음 21자, 쌍자음 따라쓰기, ㄲㄸㅃㅆㅉ, 이중모음 따라쓰기, ㅐㅒㅔㅖㅘㅙㅚㅝㅞㅟㅢ, 자음 획순, 모음 획순, 획순 따라쓰기'),
    'hangul.html?tab=words': ('한글 낱말쓰기', '받침 7대표 소리 + 쌍·겹받침 · 64낱말',
     '한글 낱말쓰기, 낱말 따라쓰기, 받침, 받침 7대표 소리, 쌍받침, 겹받침, 기초 낱말, 낱말 카드, 한글 낱말, 받침 있는 낱말, 쌍겹받침'),
    'hangul.html?tab=name': ('이름 따라쓰기', '이름 4분할 큰 칸 · 점선',
     '이름 따라쓰기, 내 이름 따라쓰기, 이름 점선 따라쓰기, 이름 쓰기, 4분할 칸'),
    'hangul.html?tab=act': ('한글 놀이 학습지 40종 (자음·쌍자음·모음·이중모음)', '자음 14·쌍자음 5·모음 10·이중모음 11 · 한 장에 5가지 활동',
     '한글 놀이 학습지, 한글 놀이 활동지 40종, 한글 활동지 40종, 자음 활동지 14종, 쌍자음 활동지 5종, ㄲㄸㅃㅆㅉ, 모음 활동지 10종, 이중모음 활동지 11종, 이중모음 ㅐㅒㅔㅖㅘㅙㅚㅝㅞㅟㅢ, 같은 글자 찾기, 그림 낱말 선 잇기'),
    'diary-dictation.html?tab=dict': ('받아쓰기 급수표 1~10급', '1~10급 · 5줄 2장 · 빈 10칸 공책',
     '받아쓰기 급수표, 받아쓰기 급수표 1~10급, 초등 받아쓰기, 10칸 받아쓰기, 받아쓰기 공책, 받아쓰기 문장, 받아쓰기 1~10급, 빈 10칸 공책, 점선 따라쓰기'),
    'diary-dictation.html?tab=diary': ('그림일기장', '날짜·날씨·그림·글쓰기 칸',
     '그림일기장, 그림일기, 그림일기 양식, 초등 그림일기, 유치원 그림일기, 10칸 원고지, 큰 줄글'),
    'diary-dictation.html?tab=think': ('초등 일기 쓰기', '주제 20선 · 마음 낱말 표',
     '초등 일기 쓰기, 일기 쓰기, 3칸 일기, 생각 정리 일기, 3칸 생각 일기, 마음 낱말 표, 감정 어휘, 감정 낱말, 쓸 거리 주제, 일기 주제'),
    'diary-dictation.html?tab=today': ('일기장', '주제 12선 · 긴 글쓰기',
     '일기장, 초등 일기장, 오늘의 일기, 초등 고학년 일기, 방학 일기, 긴 글쓰기, 길게 쓰는 비법, 일기 주제'),
    'diary-dictation.html?tab=book': ('독서록', '읽은 날짜·별점·감상 쓰기',
     '독서록, 독서기록장, 독서록 양식, 초등 독서록, 별점, 감상 쓰기'),
}
KO_ORDER = [
    'korean-roadmap.html',
    'hangul.html?tab=cons',
    'hangul.html?tab=name',
    'hangul.html?tab=words',
    'hangul.html?tab=act',
    'korean-words.html',
    'korean-sentences.html',
    'diary-dictation.html?tab=dict',
    'diary-dictation.html?tab=diary',
    'diary-dictation.html?tab=think',
    'diary-dictation.html?tab=today',
    'proverbs.html',
    'kids-news.html',
    'kids-news.html?tab=quiz',
    'korean-vocab.html',
    'korean-high-lit.html',
    'korean-high-reading.html',
    'diary-dictation.html?tab=book',
]
for u in KO_ORDER:
    if u == 'proverbs.html':
        add_page(u, '사자성어·속담 200선·맞춤법 50', '학습지·색칠')
        add('사자성어 100 — 고사성어 100선 뜻풀이·예문·따라쓰기', '학습지·색칠', 'proverbs.html?tab=idiom',
            '초등 사자성어 100 · 한자·뜻·예문 + 점선 따라쓰기 A4 20장',
            '사자성어, 사자성어 100선, 고사성어, 고사성어 100선, 초등 사자성어, 사자성어 학습지, 사자성어 따라쓰기')
        add('맞춤법·띄어쓰기 50 — 헷갈리는 맞춤법 30·띄어쓰기 20', '학습지·색칠', 'proverbs.html?tab=spelling',
            '틀린 표기·바른 표기·왜·근거 조항 + 점선 따라쓰기 A4 10장',
            '맞춤법, 띄어쓰기, 헷갈리는 맞춤법, 자주 틀리는 맞춤법, 맞춤법 학습지, 띄어쓰기 학습지, 됬다 됐다, 웬지 왠지, 몇일 며칠, 안되 안돼, 맞춤법 50, 띄어쓰기 50')
    elif u == 'kids-news.html':
        add_page(u, '어린이신문', '학습지·색칠')
    elif u == 'kids-news.html?tab=quiz':
        add('문해력', '학습지·색칠', u, '배경지식 기사 8편 · 문해력 퀴즈 16문항 · A4 문제지',
            '문해력, 문해력 읽기, 문해력 퀴즈, 배경지식 기사, 어린이 뉴스 퀴즈, 독해력 문제, 초등 문해력, 어린이신문')
    elif u == 'korean-roadmap.html':
        add_page(u, '국어 로드맵 (유아~수능) — 유아·초등·중등·고등·수능 국어 학습 순서와 단계별 루틴·학습지', '학습지·색칠')
        add('수능 국어 출제 범위 · 영역별 가이드 — 화법과 언어·독서와 작문·문학 (2028학년도)', '학습지·색칠', 'korean-roadmap.html#suneung',
            '2028학년도 수능부터 국어 선택 과목 폐지 · 화법과 언어, 독서와 작문, 문학 공통 응시 · 45문항·80분 · 하루 루틴 75분',
            '수능 국어 범위, 2028 수능 국어, 화법과 언어, 독서와 작문, 문학, 수능 국어 공부법')
    elif u == 'korean-words.html':
        if os.path.exists('korean-words.html'):
            kwsrc = open('korean-words.html', encoding='utf-8').read()
            km = re.search(r'window\.KW800 = (\{.*?\});\n</script>', kwsrc, re.S)
            if km:
                kwd = json.loads(km.group(1))
                add('한글 따라쓰기 800 — 10칸 점선 따라쓰기·듣기 4지선다 퀴즈·전체 800낱말', '학습지·색칠', 'korean-words.html',
                    '8단계 80세트 × 10낱말 = 800낱말 · A4 2장 10칸 큰 네모 점선 따라쓰기 · 한국어 듣기 퀴즈 · 단계·검색·아는 낱말 체크',
                    '한글 따라쓰기 800, 한글 따라쓰기, 한글 낱말 800, 한글 낱말 쓰기, 10칸 따라쓰기, 큰 네모 칸, 받침 낱말, 유아 한글 낱말, 초등 국어 낱말, 낱말 퀴즈, 듣기 퀴즈, 4지선다')
                # 유아·초등 구조적 분리(규칙 13): 유아 항목은 ?stage=toddler, 초등 항목은 ?stage=elem
                add('한글 따라쓰기 800 유아 — 1~3단계 300낱말 (만 4~6세)', '학습지·색칠', 'korean-words.html?stage=toddler',
                    '유아 1~3단계 30세트 × 10낱말 = 300낱말 · 국어 기초 어휘 1등급(학령전기 4~6세) · 10칸 점선 따라쓰기·듣기 퀴즈',
                    '유아 한글 낱말, 한글 따라쓰기 800 유아, 1단계 유아, 2단계 유아, 3단계 유아, 유아 낱말 300, 유아 한글 학습지')
                add('한글 따라쓰기 800 초등 — 4~8단계 500낱말 (초등 1~6학년)', '학습지·색칠', 'korean-words.html?stage=elem',
                    '초등 4~8단계 50세트 × 10낱말 = 500낱말 · 국어 기초 어휘 2~4등급(초등 1~6학년) · 10칸 점선 따라쓰기·듣기 퀴즈',
                    '초등 국어 낱말, 한글 따라쓰기 800 초등, 4단계 초등 1~2학년, 5단계 초등 3학년, 6단계 초등 4학년, 7단계 초등 5학년, 8단계 초등 6학년, 초등 낱말 500')
                for st in kwd['sets']:
                    no = st['no']
                    stg = 'toddler' if st['stage'] == '유아' else 'elem'
                    wl = ', '.join(w['w'] for w in st['words'])
                    add('%02d %s — 한글 따라쓰기 800 (A4 2장)' % (no, st['title']), '학습지·색칠', 'korean-words.html?stage=%s&set=%d' % (stg, no),
                        '%s · %d단계 %s · 10낱말 %s — 10칸 점선 따라쓰기·한 번 더 쓰기' % (st['stage'], st['level'], st['title'], wl),
                        ', '.join([st['title'], '한글 낱말 800', '한글 따라쓰기', '10칸 따라쓰기', st['stage']] + [w['w'] for w in st['words']]))
                    add('%02d %s — 낱말 듣기 4지선다 퀴즈' % (no, st['title']), '학습지·색칠', 'korean-words.html?stage=%s&set=%d&tab=quiz' % (stg, no),
                        '10낱말 낱말→뜻 / 듣기→낱말 4지선다 · 한국어 TTS 1.0x/0.8x · 틀린 낱말 다시 풀기',
                        ', '.join([st['title'], '한글 낱말 퀴즈', '듣기 퀴즈', '4지선다', '한글 낱말 800'] + [w['w'] for w in st['words'][:3]]))
                    for w in st['words']:
                        add('%s — %s (한글 낱말 800)' % (w['w'], w['hint']), '학습지·색칠',
                            'korean-words.html?stage=%s&tab=all&q=' % stg + urllib.parse.quote(w['w']),
                            '%s · %d단계 %s 세트' % (w['hint'], st['level'], st['title']),
                            '%s, %s, 한글 낱말 800, %s' % (w['w'], w['hint'], st['title']))
    elif u == 'korean-sentences.html':
        if os.path.exists('korean-sentences.html'):
            kssrc = open('korean-sentences.html', encoding='utf-8').read()
            ksm = re.search(r'window\.KS200 = (\{.*?\});\n</script>', kssrc, re.S)
            if ksm:
                ksd = json.loads(ksm.group(1))
                LN = {l['no']: l['name'] for l in ksd['levels']}
                add('글씨 연습 200 — 원고지 칸 점선 따라쓰기·10문장 듣기', '학습지·색칠', 'korean-sentences.html',
                    '4단계 20세트 × 10문장 = 200문장 · A4 2장 원고지 칸 점선 따라쓰기 + 빈 칸 한 번 더 쓰기 · 한국어 10문장 전체 듣기',
                    '글씨 연습 200, 글씨 연습, 글씨연습, 초등 글씨 연습, 짧은 문장 따라쓰기, 문장 따라쓰기 200, 원고지 따라쓰기, 칸 점선 따라쓰기, 2어절 문장, 3어절 문장, 유아 문장 쓰기, 초등 문장 쓰기, 문장 듣기')
                # 유아·초등 구조적 분리(규칙 13)
                add('글씨 연습 200 유아 — 1~2단계 100문장 (2어절·3어절)', '학습지·색칠', 'korean-sentences.html?stage=toddler',
                    '유아 1~2단계 10세트 × 10문장 = 100문장 · 2어절·3어절 · 원고지 칸 점선 따라쓰기·10문장 듣기',
                    '유아 문장 따라쓰기, 짧은 문장 따라쓰기 유아, 2어절 문장, 3어절 문장, 유아 문장 쓰기')
                add('글씨 연습 200 초등 — 3~4단계 100문장 (인사·예절·감정·하루·생각)', '학습지·색칠', 'korean-sentences.html?stage=elem',
                    '초등 3~4단계 10세트 × 10문장 = 100문장 · 인사·예절·감정 / 하루·생각 · 원고지 칸 점선 따라쓰기·10문장 듣기',
                    '초등 문장 따라쓰기, 짧은 문장 따라쓰기 초등, 인사 문장, 예절 문장, 감정 문장, 하루 문장, 생각 문장')
                for st in ksd['sets']:
                    no = st['no']
                    stg = 'toddler' if st['stage'] == '유아' else 'elem'
                    add('%02d %s — 글씨 연습 200 (A4 2장)' % (no, st['title']), '학습지·색칠', 'korean-sentences.html?stage=%s&set=%d' % (stg, no),
                        '%s · %d단계 %s · 10문장 — 원고지 칸 점선 따라쓰기·한 번 더 쓰기' % (st['stage'], st['level'], LN.get(st['level'], ''), ),
                        ', '.join([st['title'], '짧은 문장 따라쓰기', '원고지 따라쓰기', '문장 듣기'] + [x.replace('.', '').strip() for x in st['sentences'][:3]]))
    elif u == 'korean-vocab.html':
        if os.path.exists('korean-vocab.html'):
            kvsrc = open('korean-vocab.html', encoding='utf-8').read()
            kvm = re.search(r'window\.KV1000 = (\{.*?\});\n</script>', kvsrc, re.S)
            if kvm:
                kvd = json.loads(kvm.group(1))
                add('어휘력 1,000 — 반대말·비슷한말·높임말·흉내내는 말·헷갈리는 말 세로선 단어장·듣기 카드', '학습지·색칠', 'korean-vocab.html',
                    '5갈래 × 200 = 1,000항목 · 국립국어원 어휘 등급 기준 초등 846·중등 106·고등 48 · 한국어 듣기 카드·예문 보기·아는 단어 체크 · A4 세로선 단어장',
                    '어휘력 1,000, 어휘력, 국어 어휘 1,000, 국어 어휘, 반대말, 비슷한말, 높임말, 낮춤말, 흉내내는 말, 의성어, 의태어, 헷갈리는 말, 헷갈리는 맞춤법, 초등 어휘, 중등 어휘, 고등 어휘, 세로선 단어장')
                for c in kvd['cats']:
                    cid = c['id']
                    cnt = '%d%s' % (len(c['items']), c['unit'])
                    add('%s 200 — 어휘력 1,000 듣기 카드·세로선 단어장' % c['name'], '학습지·색칠',
                        'korean-vocab.html?cat=' + cid,
                        '%s · 초등·중등·고등 탭 · 한국어 듣기 카드 · 예문 보기 · A4 세로선 단어장' % c['title'],
                        ', '.join([c['name'], c['title'], '어휘력 1,000', '국어 어휘', '세로선 단어장']))
                    for param, stage in (('elem', '초등'), ('mid', '중등'), ('high', '고등')):
                        n = sum(1 for it in c['items'] if it[3 if cid == 'mimetics' else 2] == stage)
                        if n == 0:
                            continue
                        add('%s · %s %d — 어휘력 1,000' % (c['name'], stage, n), '학습지·색칠',
                            'korean-vocab.html?cat=%s&stage=%s' % (cid, param),
                            '%s 중 %s %d항목 · 듣기 카드·세로선 단어장' % (c['title'], stage, n),
                            '%s, %s %s, 어휘력 1,000, %s' % (c['name'], stage, c['name'], stage))
    elif u == 'korean-high-lit.html':
        add_page(u, '고등·수능 문학 개념어 100선·고전 필수 고어 80선', '학습지·색칠')
        add('고전 시가·산문 필수 고어 80선 — 고등·수능 국어', '학습지·색칠', 'korean-high-lit.html?tab=goeo',
            '감정·태도·자연·공간·행동·상태·시간·삶 고어 80 · 뜻과 예시 · A4 인쇄·PDF·PNG',
            '고전 고어, 고전 시가 어휘, 고전 산문 어휘, 어여쁘다, 괴다, 니르다, 설워, 님, 수능 문학 어휘')
    elif u == 'korean-high-reading.html':
        add_page(u, '고등·수능 독서 어휘 120선·국어 문법 핵심 정리', '학습지·색칠')
        add('수능 국어 문법·어법 핵심 정리 — 음운 변동·품사·문장 성분·높임법·시제·피동사동', '학습지·색칠', 'korean-high-reading.html?tab=grammar',
            '음운 변동 4대 유형·품사 9분류·문장 성분·높임법 3종·시제·피동과 사동·헷갈리는 예문',
            '수능 국어 문법, 음운 변동, 품사 9분류, 문장 성분, 높임법 3종, 시제, 피동 사동, 이중 피동')
    else:
        t, d, k = KO_TABS[u]
        add(t, '학습지·색칠', u, d, k)

# ---------- 1-c) 영어 — 2026-12-30 3뎁스 분리 (로드맵·어학시험·알파벳·파닉스·기초 영단어·문장 패턴·리딩·반의어·영상·원서) ----------
EN_PAGES = [
    ('english-roadmap.html', '영어 로드맵 (유아~수능) — 유아·초등·중등·고등·수능 영어 학습 순서와 독해·어휘·듣기 전략', '학습지·색칠'),
    ('english-exam.html', '어학시험 스킬 — 토익·토플·아이엘츠·텝스 파트 구성·목표 점수대별 공략·빈출 표현', '학습지·색칠'),
    ('english-phonics.html', '알파벳·파닉스 — 유아 알파벳 A~Z 소리·기초 단어·따라쓰기 / 초등 파닉스 8단계·사중글자 Quadrigraphs 81단어', '학습지·색칠'),
    ('english-words.html', '기초 영단어 — 기초 영단어 52개·사이트 워드 50개·어원·단어짝', '학습지·색칠'),
    ('english-reading.html', '문장 패턴·리딩 — 패턴 문장·기초/중급/고급 문법·독해·성인 회화(4~8단계)', '학습지·색칠'),
]
for fn, title, cat in EN_PAGES:
    add_page(fn, title, cat)

EN_TABS = {
    'english-phonics.html?stage=toddler': ('알파벳 A~Z (유아)', 'A~Z 26글자 글자 소리·기초 단어·대문자·소문자 4선지 점선 따라쓰기',
     '유아 알파벳, 알파벳 쓰기, 알파벳 따라쓰기, 대문자 소문자, 4선지, 영어 공책, A~Z 따라쓰기, 유아 영어 학습지, 알파벳 소리'),
    'english-phonics.html?stage=elem': ('초등 파닉스 8단계', 'A~Z 음가·단모음·매직 e·이중자음·이중모음·R모음·문장 84개·심화 한 덩어리 소리·사중글자 81단어',
     '파닉스, 파닉스 학습지, A~Z 음가, 단모음, 장모음, 매직 e, 이중자음, 이중모음, R모음, 파닉스 문장, 파닉스 84문장, 심화 파닉스, 한 덩어리 소리, -ight, -eigh, -augh, -tion, -ture, 사중글자, Quadrigraphs'),
    'english-words.html?tab=words': ('기초 영단어 52개', 'A~Z 낱말 52개 점선 따라쓰기',
     '기초 영단어, 기초 영단어 52개, 알파벳 단어, A~Z 낱말, 영단어 따라쓰기, 유아 영단어'),
    'english-words.html?tab=l3': ('사이트 워드 (초등 저학년)', '사이트 워드 50개 따라쓰기·예문',
     '사이트 워드, 사이트 워드 학습지, sight words, 영어 빈출 단어, 초등 사이트 워드'),
    'english-words.html?tab=etym': ('어원·단어짝 — 접두사·어근', '핵심 접두사 10개·어근·헷갈리는 단어 짝·퀴즈',
     '영어 어원, 접두사, 어근, 헷갈리는 영단어, 어원 퀴즈'),
    'english-reading.html?tab=l4': ('패턴 문장 읽기 (초등)', '패턴 문장·리딩 지문 따라쓰기',
     '패턴 문장, 패턴 문장 읽기, 영어 패턴, 리딩 지문, 초등 영어 읽기, 영어 따라쓰기'),
    'english-reading.html?tab=l5': ('영어 5단계 · 기초 문법·독해', 'be동사·시제·조동사 기초 문법 요약·연습문제', '영어 문법, 기초 문법, be동사, 현재시제, 초등 영어 문법'),
    'english-reading.html?tab=l6': ('영어 6단계 · 중급 문법·독해', '시제·조동사·관계대명사·to부정사 + 지문 4편', '중급 영어 문법, 관계대명사, to부정사, 영어 독해'),
    'english-reading.html?tab=l7': ('영어 7단계 · 고급 문법·독해', '고급 문법 요약 + 교양·수능형 지문 3편', '고급 영어 문법, 수능형 지문, 영어 독해'),
    'english-reading.html?tab=l8': ('영어 8단계 · 성인 회화·토익/토스', '상황별 역할극 + 토익 Part 5·토스 템플릿 + 겨울 외출 생활 영어 표현', '성인 영어 회화, 육아 영어, 생활 영어, 겨울 외출 영어, 옷 입히기 영어, bundle up, dress warmly, 토익 Part 5, 토스 템플릿, 오픽 템플릿'),
}
for u, (t, d, k) in EN_TABS.items():
    add(t, '학습지·색칠', u, d, k)

# ---------- 1-c2) 초등 필수 영단어 800 (2026-12-30) ----------
if os.path.exists('english-words-800.html'):
    ewsrc = open('english-words-800.html', encoding='utf-8').read()
    em = re.search(r'window\.EW800 = (\{.*?\});\n</script>', ewsrc, re.S)
    if em:
        ewd = json.loads(em.group(1))
        EWPOS = {'N': '명사', 'V': '동사', 'Adj': '형용사', 'Adv': '부사', 'Prep': '전치사', 'Num': '수사',
                 'Pron': '대명사', 'Det': '한정사', 'Conj': '접속사', 'Aux': '조동사', 'Art': '관사', 'Interj': '감탄사'}
        add('초등 필수 영단어 800 — 네 줄 노트 쓰기·듣기 4지선다 퀴즈·전체 800단어장', '학습지·색칠', 'english-words-800.html',
            '교육부 2022 개정 교육과정 초등 필수 어휘 800개 · 80세트 × 10단어 · A4 2장 네 줄 노트 따라쓰기 · 듣기 퀴즈 · A~Z 800단어장',
            '초등 필수 영단어 800, 초등 필수 영단어, 교육부 2022 개정 교육과정, 초등 필수 어휘 800, 영단어 쓰기, 네 줄 노트, 영단어 따라쓰기, 영단어 퀴즈, 듣기 퀴즈, 4지선다 퀴즈, 초등 영어 단어, 영단어 단어장')
        for st in ewd['sets']:
            no = st['no']
            wl = ', '.join(w['w'] for w in st['words'])
            add('%02d %s — 초등 필수 영단어 800 쓰기 (A4 2장)' % (no, st['title']), '학습지·색칠', 'english-words-800.html?set=%d' % no,
                '%s · 10단어 %s — 네 줄 노트 점선 따라쓰기·한 번 더 쓰기' % (st['sub'], wl),
                ', '.join([st['title'], st['sub'], '초등 필수 영단어 800', '네 줄 노트', '영단어 따라쓰기', '영단어 쓰기'] + [w['w'] for w in st['words']]))
            add('%02d %s — 듣기 4지선다 퀴즈' % (no, st['title']), '학습지·색칠', 'english-words-800.html?set=%d&tab=quiz' % no,
                '10단어 영어→뜻 / 뜻→영어 4지선다 · 미국·영국 발음 · 1.0x/0.8x · 틀린 단어 다시 풀기',
                ', '.join([st['title'], '영단어 퀴즈', '듣기 퀴즈', '4지선다', '초등 필수 영단어 800'] + [w['w'] for w in st['words'][:3]]))
            for w in st['words']:
                add('%s — %s (초등 필수 영단어 800)' % (w['w'], w['k']), '학습지·색칠',
                    'english-words-800.html?tab=all&q=' + urllib.parse.quote(w['w']),
                    '%s · %s · %02d %s 세트' % (EWPOS.get(w['p'], w['p']), w['k'], no, st['title']),
                    '%s, %s, 초등 필수 영단어 800, 초등 영단어, %s' % (w['w'], w['k'], st['title']))

if os.path.exists('antonyms.html'):
    add_page('antonyms.html', '영단어 반의어 — 9레벨 × 200쌍', '학습지·색칠')
    for u, t, d, k in [
        ('antonyms.html?level=preschool&tab=sheet', '유아 기초 반의어 200쌍 인쇄', '쉬운 일상어 반대말 200쌍 · 세로선 단어장 8장 · 듣기 카드',
         '유아 반의어, 유아 기초 반의어, 반대말 학습지, 유아 영단어, big small, hot cold, up down'),
        ('antonyms.html?level=elementary&tab=sheet', '초등 반의어 200쌍 인쇄', '초등 필수 반의어 200쌍 · 세로선 단어장 8장 · 듣기 카드',
         '초등 반의어, 초등 반대말, 반의어 200쌍, 초등 영단어, 반의어 단어장, 반의어 학습지'),
        ('antonyms.html?level=middle&tab=sheet', '중등 반의어 200쌍 인쇄', '중등 필수 반의어 200쌍 · 세로선 단어장 8장 · 듣기 카드',
         '중등 반의어, 중등 반대말, 중학 영단어, 중등 영어 단어, 중등 어휘'),
        ('antonyms.html?level=high&tab=sheet', '고등(수능) 반의어 200쌍 인쇄', '수능 빈출 반의어 200쌍 · 세로선 단어장 8장 · 듣기 카드',
         '고등 반의어, 수능 반의어, 수능 영단어, 고등 영단어, 수능 어휘, 수능 영어 단어'),
        ('antonyms.html?level=toeic&tab=sheet', '토익(TOEIC) 반의어 200쌍 인쇄', '토익 빈출 비즈니스 반의어 200쌍 · 세로선 단어장 8장 · 듣기 카드',
         '토익 반의어, 토익 영단어, 토익 어휘, TOEIC 단어, 비즈니스 영어 단어'),
        ('antonyms.html?level=toefl&tab=sheet', '토플(TOEFL) 반의어 200쌍 인쇄', '토플 학술 어휘 반의어 200쌍 · 세로선 단어장 8장 · 듣기 카드',
         '토플 반의어, 토플 어휘, TOEFL 단어, 토플 영단어, 학술 영어'),
        ('antonyms.html?level=ielts&tab=sheet', '아이엘츠(IELTS) 반의어 200쌍 인쇄', '아이엘츠 주제별 반의어 200쌍 · 세로선 단어장 8장 · 듣기 카드',
         '아이엘츠 반의어, IELTS 단어, 아이엘츠 어휘, 아이엘츠 영단어'),
        ('antonyms.html?level=teps&tab=sheet', '텝스(TEPS) 반의어 200쌍 인쇄', '텝스 고난도 어휘 반의어 200쌍 · 세로선 단어장 8장 · 듣기 카드',
         '텝스 반의어, 텝스 어휘, TEPS 단어, 텝스 영단어'),
        ('antonyms.html?level=civil&tab=sheet', '공무원 영어 반의어 200쌍 인쇄', '공무원 시험 어휘 반의어 200쌍 · 세로선 단어장 8장 · 듣기 카드',
         '공무원 영어, 공무원 반의어, 공무원 어휘, 9급 영어 단어, 공무원 영단어'),
    ]:
        add(t, '학습지·색칠', u, d, k)
for fn, title in [('english-videos.html', '영어 영상 추천 · 워크지'), ('english-books.html', '영어 원서 추천'), ('english-reading-log.html', '원서 독서 체크리스트')]:
    if os.path.exists(fn):
        add_page(fn, title, '학습지·색칠')
if os.path.exists('english-videos.html'):
    # 통합 허브 안의 세 탭도 검색되게 별도 항목 추가
    add('알파블록스 파닉스 워크지 (Ep.1~26)', '학습지·색칠', 'english-videos.html?tab=worksheets&work=alphablocks',
        '작품별 워크지 안 알파블록스 Ep.1~26 · A~Z 음가부터 블록 합체 퍼즐·빠진 글자·따라쓰기·색칠', '알파블록스, 알파블록스 워크지, Alphablocks, 파닉스 워크지, 알파블록스 에피소드')
    add('작품별 워크지 (37작품 220장)', '학습지·색칠', 'english-videos.html?tab=worksheets',
        '슈퍼 심플 송·코코멜론·핑크퐁·리틀 베이비 붐·블루이·페파 피그·넘버블록스·알파블록스 26편 등 37작품 워크지 220장',
        '영어 영상 연계 워크지, 작품별 워크지, 영어 워크지, 슈퍼심플송 워크지, 블리피 워크지, 블루이 워크지, 페파피그 워크지, 넘버블록스 워크지, 알파블록스 워크지, 코코멜론 워크지, 핑크퐁 워크지, 리틀베이비붐 워크지, 옥토넛 워크지, PAW 패트롤 워크지, 내셔널지오그래픽 워크지')

# ---------- 1-c3) 사이트 워드 220 — Dolch Sight Words (2027-01-01) ----------
if os.path.exists('sight-words.html'):
    swsrc = open('sight-words.html', encoding='utf-8').read()
    swm = re.search(r'window\.SW220 = (\{.*?\});\n</script>', swsrc, re.S)
    if swm:
        swd = json.loads(swm.group(1))
        swlv = {l['id']: l for l in swd['levels']}
        sww = swd['words']
        swc = {}
        for w in sww:
            swc[w['lv']] = swc.get(w['lv'], 0) + 1
        add('사이트 워드 220 — Dolch Sight Words 읽기·따라쓰기·예문 워크지', '학습지·색칠', 'sight-words.html',
            'Dolch 220단어 5단계(Pre-K %d·K %d·1st %d·2nd %d·3rd %d) · A4 한 장에 4단어 · Read·Trace & Write·Make a Sentence·Check · 듣기' % (swc['pk'], swc['k'], swc['1'], swc['2'], swc['3']),
            '사이트 워드, 사이트 워드 220, Dolch 220, Dolch Sight Words, 돌치 사이트 워드, 사이트 워드 학습지, 사이트 워드 따라쓰기, 사이트 워드 워크지, 영어 빈출 단어, 유아 영어 학습지, 초등 영어 학습지, 영어 따라쓰기, 영어 예문')
        for lid in ('pk', 'k', '1', '2', '3'):
            lv = swlv[lid]
            stg = 'toddler' if lv['stage'] == 'baby' else 'elem'
            lw = [w for w in sww if w['lv'] == lid]
            add('사이트 워드 %s %d단어 — Dolch Sight Words 따라쓰기 워크지' % (lv['label'], len(lw)), '학습지·색칠',
                'sight-words.html?stage=%s&level=%s' % (stg, lid),
                '%s · %s · %d단어 · A4 %d장 · %s …' % (lv['ko'], lv['label'], len(lw), (len(lw) + 3) // 4, ', '.join(w['w'] for w in lw[:5])),
                ', '.join(['사이트 워드 ' + lv['label'], 'Dolch ' + lv['label'], lv['ko'] + ' 사이트 워드', '사이트 워드 따라쓰기', '사이트 워드 워크지'] + [w['w'] for w in lw]))
        for sid, stages, nm in (('toddler', ('pk', 'k'), '유아 Pre-K·K 92단어'), ('elem', ('1', '2', '3'), '초등 1st~3rd 128단어')):
            n = sum(swc[x] for x in stages)
            add('사이트 워드 %s — Dolch Sight Words 따라쓰기' % nm, '학습지·색칠', 'sight-words.html?stage=' + sid,
                '%s · A4 %d장 · 읽기·따라쓰기·예문·체크 · 듣기' % (nm, (n + 3) // 4),
                ', '.join([nm, '사이트 워드', 'Dolch Sight Words', '사이트 워드 따라쓰기', '유아 사이트 워드' if sid == 'toddler' else '초등 사이트 워드']))
        # 2027-01-02: 월간 사이트워드 달력 (A4 1장 / A4 2장 큰 달력) — 유아·초등 단계별 고정 링크
        for sid, nm, kornm in (('toddler', '유아 Pre-K·K', '유아'), ('elem', '초등 1st~3rd', '초등')):
            add('사이트 워드 월간 달력 (%s) — 하루 한 단어 A4 1장·2장' % nm, '학습지·색칠',
                'sight-words.html?stage=%s&view=cal' % sid,
                '%s · 달력 1~31일마다 Dolch 단어 1개 · A4 1장 / A4 2장 큰 달력 · 단어 누르면 듣기 · 읽었어요 체크' % nm,
                ', '.join([kornm + ' 사이트 워드 달력', '사이트 워드 월간 달력', '사이트 워드 달력', '월간 달력', 'Dolch 달력', '사이트 워드 캘린더', '학습 달력', '사이트 워드 220', 'Dolch Sight Words']))
        for w in sww:
            lv = swlv[w['lv']]
            stg = 'toddler' if lv['stage'] == 'baby' else 'elem'
            add('%s — %s (사이트 워드 220 · %s)' % (w['w'], w['k'], lv['label']), '학습지·색칠',
                'sight-words.html?stage=%s&q=' % stg + urllib.parse.quote(w['w']),
                '%s [%s] · %s · %s' % (w['k'], w['r'], w['s'], lv['label'] + ' 사이트 워드'),
                '%s, %s, 사이트 워드 220, Dolch Sight Words, 사이트 워드, %s' % (w['w'], w['k'], lv['label']))

# ---------- 1-c4) 초3~6 과학 교과 어휘 128 (2027-01-02: 3·4학년 64 + 5·6학년 64 확장) ----------
if os.path.exists('science-vocab.html'):
    svsrc = open('science-vocab.html', encoding='utf-8').read()
    svm = re.search(r'window\.SV36 = (\{.*?\});\n</script>', svsrc, re.S)
    if svm:
        svd = json.loads(svm.group(1))
        svu = {u['no']: u for u in svd['units']}
        svw = svd['items']
        sv_sem = {}
        for it in svw:
            k = '%d-%d' % (it['g'], it['s'])
            sv_sem.setdefault(k, []).append(it)
        add('초3~6 과학 교과 어휘 128 — 한자어 훈음·OX 퀴즈·A4 워크지', '학습지·색칠', 'science-vocab.html',
            '2022 개정 과학과 교육과정 초등 3~6학년 32단원 과학 어휘·한자어 128 · 학년별 32·학기별 16어휘 · 훈음 분해·쉬운 뜻·예문·짝 어휘·OX·한자 추리 퀴즈 · A4 한 장에 4어휘 워크지 32장 + 정답·해설',
            '초등 과학 어휘, 과학 교과 어휘, 초3 과학 어휘, 초4 과학 어휘, 초5 과학 어휘, 초6 과학 어휘, 과학 한자어, 과학 용어, 한자 훈음, 2022 개정 과학, 과학 워크지, 과학 OX 퀴즈, 한자 추리 퀴즈, 초등 과학 학습지')
        for k in ('3-1', '3-2', '4-1', '4-2', '5-1', '5-2', '6-1', '6-2'):
            lst = sv_sem.get(k, [])
            g, sm = k.split('-')
            units_k = []
            for it in lst:
                nm = '%d단원 %s' % (svu[it['u']]['un'], svu[it['u']]['name'])
                if nm not in units_k:
                    units_k.append(nm)
            add('%s학년 %s학기 과학 교과 어휘 %d — %s' % (g, sm, len(lst), '·'.join(u.split(' ', 1)[1] for u in units_k)), '학습지·색칠',
                'science-vocab.html?sem=' + k,
                '%s학년 %s학기 · %d단원 %d어휘 · A4 워크지 %d장 + 정답 · %s' % (g, sm, len(units_k), len(lst), (len(lst) + 3) // 4, ', '.join(it['word'] for it in lst)),
                ', '.join(['%s학년 %s학기 과학 어휘' % (g, sm), '과학 교과 어휘', '과학 한자어', '초등 과학 학습지'] + units_k + [it['word'] for it in lst]))
        for g in ('3', '4', '5', '6'):
            lst = [it for it in svw if str(it['g']) == g]
            add('%s학년 과학 교과 어휘 %d — 8단원 한자어 훈음·OX 퀴즈' % (g, len(lst)), '학습지·색칠', 'science-vocab.html?grade=' + g,
                '%s학년 8단원 %d어휘 · A4 워크지 %d장 + 정답·해설 · %s' % (g, len(lst), (len(lst) + 3) // 4, ', '.join(it['word'] for it in lst[:8])),
                ', '.join(['%s학년 과학 어휘' % g, '과학 교과 어휘', '과학 한자어', '초등 과학 학습지'] + ['%s학년 %s학기 과학 어휘' % (it['g'], it['s']) for it in lst[:2]]))
        for un in range(1, 33):
            u = svu.get(un)
            if not u:
                continue
            lst = [it for it in svw if it['u'] == un]
            add('%d학년 %d학기 %d단원 %s — 과학 어휘 %d' % (u['g'], u['s'], u['un'], u['name'], len(lst)), '학습지·색칠', 'science-vocab.html?unit=%d' % un,
                '%d학년 %d학기 %d단원 · %s · A4 워크지 1장' % (u['g'], u['s'], u['un'], ', '.join('%s(%s)' % (it['word'], it['hanja']) for it in lst)),
                ', '.join([u['name'], '%d학년 %d학기' % (u['g'], u['s']), '%d단원' % u['un'], '%d학년 %d학기 과학' % (u['g'], u['s']), '과학 어휘', '과학 한자어'] + [it['word'] for it in lst]))
        for it in svw:
            u = svu[it['u']]
            bd = ', '.join('%s(%s)' % (b['c'], b['l']) for b in it['bd'])
            add('%s(%s) — 초3~6 과학 교과 어휘' % (it['word'], it['hanja']), '학습지·색칠',
                'science-vocab.html?q=' + urllib.parse.quote(it['word']),
                '%s · %s · %s · %d학년 %d학기 %d단원 %s' % (it['hanja'], bd, it['def'], it['g'], it['s'], u['un'], u['name']),
                ', '.join([it['word'], it['hanja'], bd, u['name'], '%d학년 %d학기 과학' % (it['g'], it['s']), '과학 어휘', '과학 한자어', '초3~6 과학 교과 어휘']))

# ---------- 1-d) 한국어 영상 추천 · 호기심 과학 Q&A (2026-12-30) ----------
if os.path.exists('korean-videos.html'):
    kvsrc = open('korean-videos.html', encoding='utf-8').read()
    for m in re.finditer(r'<article class="kv-card"([^>]*)>(.*?)</article>', kvsrc, re.S):
        attrs, body = m.group(1), m.group(2)
        wid = re.search(r'data-kv-work="([^"]+)"', attrs)
        ttl = re.search(r'data-kv-title="([^"]+)"', attrs)
        if not (wid and ttl):
            continue
        wid, title = wid.group(1), html.unescape(ttl.group(1))
        tm = re.search(r'<p class="kv-type">(.*?)</p>', body, re.S)
        dm = re.search(r'<p class="vid-desc">(.*?)</p>', body, re.S)
        km = re.search(r'<p class="kv-kw">키워드 · (.*?)</p>', body, re.S)
        typ = strip_tags(tm.group(1)) if tm else ''
        dsc = strip_tags(dm.group(1)) if dm else ''
        kw = strip_tags(km.group(1)) if km else ''
        is_sci = wid.startswith('sci_')
        t = title + (' — EBS 무료 과학 실험 영상' if is_sci else ' — 한국어 영상 추천')
        k = ', '.join(x for x in [title, typ, kw, 'EBS 과학 실험 영상' if is_sci else '한국어 영상 추천, 유아 영상, 어린이 영상', '무료 영상'] if x)
        add(t, '학습지·색칠', 'korean-videos.html?work=' + wid, dsc, k)

if os.path.exists('science-qa.html'):
    sqsrc = open('science-qa.html', encoding='utf-8').read()
    sm = re.search(r'window\.SQ_DATA = (\[.*?\]);</script>', sqsrc, re.S)
    if sm:
        sqd = json.loads(sm.group(1).replace('<\\/', '</'))
        for t in sqd:
            q = t['question']; qid = t['id']
            first = t['three_lines'][0]
            blocks = t['worksheet']['blocks']
            k = ', '.join([q, t['category'], t['age_label'], '과학 Q&A', '호기심 과학', '과학 활동지', '왜 그럴까'] + [p[0] for p in blocks[0].get('pairs', [])])
            add(q + ' — 호기심 과학 Q&A', '학습지·색칠', 'science-qa.html?topic=' + qid, first, k)
            add('호기심 과학 1장 — ' + q + ' (A4 활동지)', '학습지·색칠', 'science-qa.html?tab=sheet&topic=' + qid,
                '선잇기·O/X 퀴즈·색칠·그리기·빈칸 채우기 4블록 · A4 1장 인쇄·PNG 저장',
                ', '.join([q, '과학 활동지', '호기심 과학 1장', '선잇기', 'O/X 퀴즈', '빈칸 채우기', '색칠', 'A4 인쇄']))
    for m in re.finditer(r'<a class="lab-card" id="([^"]+)"[^>]*>(.*?)</a>', sqsrc, re.S):
        lid, body = m.group(1), m.group(2)
        nm = re.search(r'<h3>(.*?)</h3>', body, re.S)
        op = re.search(r'<p class="lab-op">(.*?)</p>', body, re.S)
        mt = re.search(r'<span class="lab-meta">(.*?)</span>', body, re.S)
        kd = re.search(r'<span class="lab-kind">(.*?)</span>', body, re.S)
        feats = [strip_tags(x) for x in re.findall(r'<li>(.*?)</li>', body, re.S)]
        if not nm:
            continue
        name = strip_tags(nm.group(1)); kind = strip_tags(kd.group(1)) if kd else ''
        d = ' · '.join(x for x in [strip_tags(mt.group(1)) if mt else '', strip_tags(op.group(1)) if op else '', ' '.join(feats)[:70]] if x)
        k = ', '.join(x for x in [name, kind, '무료 과학 실험', '가상 실험실' if kind != '영상' else '과학 실험 영상', '무료 과학 실험 사이트'] + feats[:2] if x)
        add(name + (' — 무료 과학 실험 영상' if kind == '영상' else ' — 무료 가상 실험실'), '학습지·색칠', 'science-qa.html?tab=lab#' + lid, d, k)

# ---------- 2) 개별 색칠 도안 60 (c/*.html) ----------
for fpath in sorted(glob.glob('c/*.html')):
    src = open(fpath, encoding='utf-8').read()
    h1m = re.search(r'<h1[^>]*>(.*?)</h1>', src, re.S)
    t = strip_tags(h1m.group(1)) if h1m else strip_tags(re.search(r'<title>(.*?)</title>', src).group(1)).split('|')[0].strip()
    desc = meta_content(src, 'name', 'description')
    kw = clean_keywords(meta_content(src, 'name', 'keywords'))
    slug = os.path.basename(fpath)
    add(t, '학습지·색칠', 'c/' + slug, desc, kw)

# ---------- 3) 우리나라를 빛낸 100명의 위인들 — 위인별 도안 (heroes.html?item=key) ----------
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
    add(t, '학습지·색칠', 'heroes.html?item=' + key, d, k)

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
    add(t, '학습지·색칠', 'countries.html?c=' + id_, d, k, ch=chosung(ko + ' ' + en + ' ' + cap))

# ---------- 5) 나들이·키즈카페 77 (kids-places.html?place=place-N) ----------
ksrc = open('kids-places.html', encoding='utf-8').read()
TYPE_CAT = {'spot': '나들이·산타', 'class': '나들이·산타', 'hotel': '나들이·산타'}
for m in re.finditer(r'<article class="place-card"([^>]*)>(.*?)</article>', ksrc, re.S):
    # data-until 등 속성 순서와 무관하게 id/region/type 추출 (한시 카드도 색인에 포함)
    a_pid = re.search(r'id="(place-\d+)"', m.group(1))
    a_reg = re.search(r'data-region="([^"]+)"', m.group(1))
    a_typ = re.search(r'data-type="([^"]+)"', m.group(1))
    if not (a_pid and a_reg and a_typ):
        continue
    pid, region, typ, body = a_pid.group(1), a_reg.group(1), a_typ.group(1), m.group(2)
    h3 = re.search(r'<h3>(.*?)</h3>', body, re.S)
    sub = re.search(r'<p class="pc-sub">(.*?)</p>', body, re.S)
    title = strip_tags(h3.group(1)) if h3 else ''
    sub_s = strip_tags(sub.group(1)) if sub else ''
    meta = {strip_tags(k): strip_tags(v) for k, v in re.findall(r'<div><dt>(.*?)</dt><dd>(.*?)</dd></div>', body, re.S)}
    fee = meta.get('요금', ''); age = meta.get('연령', ''); tip = meta.get('팁', ''); chk = meta.get('확인', '')
    d = ' · '.join(x for x in [sub_s, fee[:45], age[:40]] if x)
    k = ', '.join(x for x in [title, sub_s, fee[:60], age[:50], tip[:50], chk[:40], '키즈카페', '놀이터', '나들이·산타'] if x)
    add(title, TYPE_CAT.get(typ, '나들이·산타'), 'kids-places.html?place=' + pid, d, k)

# 전국 공공 키즈카페 안내 섹션 + 수원시민 단독 이용 불가 시설(안내표에만 있음)
add('전국 공공 키즈카페 (수원시민 이용 가능) 안내', '나들이·산타', 'kids-places.html#national-kids-cafe',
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
    add(t, '나들이·산타', 'kids-places.html#national-kids-cafe', '수원시민 단독 이용 불가 — 헛걸음 방지 안내표 참고', k)

# ---------- 6) 어린이신문 — 배경지식 기사 8편 (kids-news.html#article-id) ----------
if os.path.exists('kids-news.html'):
    ksrc = open('kids-news.html', encoding='utf-8').read()
    km = re.search(r'window\.KN_ARTICLES = (\[.*\]);\n', ksrc)
    if km:
        for a in json.loads(km.group(1)):
            kw = ', '.join([a['title'], a['cat'], '어린이 기사', '배경지식', '문해력 퀴즈', '어린이 신문'] + [w[0] for w in a.get('words', [])])
            add(a['title'], '학습지·색칠', 'kids-news.html#article-' + a['id'], a['fact'], kw)

# ---------- 7) 종이접기·종이놀이 86종 (origami.html#id) ----------
if os.path.exists('origami.html'):
    osrc = open('origami.html', encoding='utf-8').read()
    om = re.search(r'window\.OG_DATA = (\[.*?\]);', osrc, re.S)
    if om:
        for d in json.loads(om.group(1)):
            kws = [d['name'], d['emoji'] + ' ' + d['name'], '학습지·색칠', '종이접기 도해', d['levelLabel'], d['papers'], '쉬운 종이접기', '색종이 접기']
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
            if d['id'] == 'princessdress':
                kws += ['공주 드레스', '종이 드레스', '드레스 접기', '색종이 드레스', '인형 옷']
            if d['id'] == 'cupballoon':
                kws += ['종이컵 열기구', '풍선 열기구', '열기구 만들기', '풍선 놀이', '종이컵 만들기']
            desc = d['summary'] + ' ' + d['papers'] + ' · ' + str(len(d['steps'])) + '단계 · ' + d['time'] + '. ' + ' '.join(d['tips'][:1])
            add(d['name'] + ' 종이접기 도해', '학습지·색칠', 'origami.html#' + d['id'], desc, ', '.join(kws))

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
        add(name + ' — ' + age_l + (' 영어 원서' if lang == 'en' else ' 그림책·전집'), '육아·건강', 'books.html#' + bid, d, k)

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
        k = ', '.join(x for x in [name, brand, cat, '나들이·산타', '산타 특집'] + tg if x)
        add(name + ' — ' + cat, '나들이·산타', 'christmas.html#' + cid, brand + ' · ' + ' / '.join(tg[:3]), k)


# ---------- 10) 새 콘텐츠 진입점 (2026-12-21d — 알레프키즈·림림월드·시지각 퍼즐) ----------
THINK_TYPES = [
 ('same', '같은 그림 찾기', '같은 그림 찾기, 관찰력, 변별, 눈 운동, 4세, 5세'),
 ('rule', '규칙 찾기', '규칙 찾기, 패턴, 반복, 수열, 빈칸, 예측'),
 ('path', '미로·색깔 길 찾기', '색깔 길 찾기, 미로찾기, 순서 기억, 길 따라가기'),
 ('shadow', '그림자·모양 맞추기', '그림자 맞추기, 모양 맞추기, 형태 항상성, 공간 지각'),
 ('spot', '틀린 그림 찾기', '틀린 그림 찾기, 다른 곳 찾기, 비교 관찰, 집중력'),
 ('count', '숨은 그림·개수 세기', '숨은 그림, 개수 세기, 수 세기, 선택적 주의'),
 ('match', '짝꿍 선 잇기', '짝꿍 잇기, 선 잇기, 짝짓기, 시각 변별'),
 ('mirror', '거울·좌우 대칭 찾기', '거울 대칭, 좌우 대칭, 대칭 찾기, 공간 회전'),
 ('piece', '빠진 조각 맞추기', '빠진 조각, 퍼즐 조각, 행렬 추론, 규칙 추론'),
 ('order', '크기·순서 배열하기', '크기 비교, 순서 배열, 크기 순서, 순서화'),
 ('combine', '도형 겹치기·조합 찾기', '도형 겹치기, 도형 조합, 모양 합치기, 시각 추론'),
 ('dots', '점 잇기·대칭 완성하기', '점 잇기, 대칭 완성, 격자 점, 시각 운동'),
]
for tid, tname, k in THINK_TYPES:
    add('시지각·사고력 퍼즐 — ' + tname + ' (A4 인쇄)', '학습지·색칠', 'thinking.html?type=' + tid,
        '누를 때마다 새로 만들어지는 12종 시지각·사고력 퍼즐. 5페이지를 아래로 모두 펼쳐 보여 주고, 페이지당 A4 1장(2문제), 5장 한 번에 인쇄, 정답·PNG 저장.',
        '시지각 퍼즐, 사고력 퍼즐, ' + k + ', 5페이지, A4 인쇄, 2컷')

for t, cat, u, d, k in [
 ('화상영어 대신 무료 영어 말하기 도구 2가지 (GPT 라이브·EBS AI 펭톡)', '학습지·색칠', 'english-videos.html#alSpeaking', 'GPT 음성 대화 모드로 영어 친구처럼, EBS AI 펭톡으로 펭수와 영어 회화', '화상영어 대신, 무료 영어 말하기, GPT 라이브, ChatGPT 음성, EBS AI 펭톡, 펭수 영어'),
 ('아이 영어 영상 티어표 (알레프키즈)', '학습지·색칠', 'english-videos.html#alTier', 'S 블루이·A 위 베어 베어스·B 포켓몬·D 스폰지밥 + 보여 주는 편·줄이는 편', '영어 영상 티어표, 블루이, 위 베어 베어스, 포켓몬, 스폰지밥, 캐치티니핑, 옥토넛'),
 ('아이 성향별 영어 유튜브 채널 6선 (알레프키즈)', '학습지·색칠', 'english-videos.html#alChannels', '가만히 못 있는 아이·왜? 많은 아이·낙서하는 아이·공 던지는 아이·동물 외우는 아이·마크 하는 아이', '알레프키즈, 영어 유튜브 채널, 대니 고, 마크 로버, 아트 포 키즈 허브, 듀드 퍼펙트, 냇지오 키즈, 스탬피, 영어 유튜브 추천'),
 ('학습 게임 앱 9선 (알레프키즈)', '학습지·색칠', 'english-videos.html#alApps', '칸아카데미 키즈·듀오링고 ABC·프로디지 매스·드래곤박스 넘버스·스크래치 주니어·라이트봇·티치 유어 몬스터·링고키즈·엔드리스 리더', '학습 게임 앱, 칸아카데미 키즈, 듀오링고 ABC, 프로디지 매스, 드래곤박스, 스크래치 주니어, 라이트봇, 링고키즈, 엔드리스 리더'),
 ('초등 로블록스 추천 게임 4가지', '학습지·색칠', 'english-videos.html#alRoblox', '멈춰라 단어 전투·하이퍼 드로우·수학 타워 레이스·아이큐 테스트 + 로블록스 키즈 설정 주의', '로블록스 추천 게임, 멈춰라 단어 전투, 하이퍼 드로우, 수학 타워 레이스, 아이큐 테스트, 로블록스 키즈'),
 ('유튜브 쇼츠 줄이는 설정 3가지 · 아이 사진 딥페이크 예방', '육아·건강', 'media-safety.html#msShorts', '시청 기록 일시중지·Shorts 동영상 적게 표시·Shorts 피드 제한 + 아이 사진 올리기 전 체크', '유튜브 쇼츠 설정, 쇼츠 중독, 시청 기록 일시중지, 유튜브 시간 관리, 딥페이크, 아이 사진, SNS 주의'),
 ('아이 사진 딥페이크 예방 — 올리기 전 체크', '육아·건강', 'media-safety.html#msDeepfake', '가족사진 10초면 딥페이크 · 이름과 얼굴이 같이 드러나는 사진 주의 · 공개 범위 친구·위치 태그 끄기', '딥페이크 예방, 아이 사진 SNS, 가족사진 딥페이크, 위치 태그, 카카오톡 프로필, 스마트폰 안전'),
 ('AI 시대 부모 체크리스트 4 — 정답 찾는 힘보다 말로 꺼내는 힘', '육아·건강', 'media-safety.html#msAi', '진짜 놀이·멍때리는 시간·넌 뭐가 좋아 왜·AI를 대화 상대로', 'AI 시대 부모 체크리스트, AI 육아, AI 교육, 말하기 교육, 자기주도, 멍때리는 시간'),
 ('로블록스 키즈 설정·안전 수칙 (미디어·AI 육아 가이드 참고)', '육아·건강', 'media-safety.html#msRoblox', '로블록스 키즈 설정으로 이상한 게임 거르기 · 채팅·결제·외부 링크 막기', '로블록스 키즈 설정, 로블록스 안전, 위험 게임 3가지, 게임 안전, 미디어 안전'),
 ('엄마표 생활 도안·대화 팁 — 아침 루틴 차트·요일표·감정 표현·하원 후 질문', '육아·건강', 'diary-dictation.html#ddAlH', '림림월드 공개 게시물 정리 — 아침 등원 루틴 차트, 요일표, 감정 포스터·감정 큐브·슬라이딩 표정, 집안일 리스트, 하원 후 질문', '아침 루틴 차트, 요일표, 감정 표현, 감정 큐브, 슬라이딩 표정, 집안일 리스트, 하원 후 질문, 림림월드'),
 ('체험학습 보고서에 쓸 활동·놀이 아이디어', '서식·계산기', 'exp.html#expAlH', '민들레 사자 갈기·색의 혼합·얼음 속 그림·바다 만들기·위치 개념·베이킹소다 거품 놀이', '교외체험학습, 현장체험학습, 체험학습 보고서, 활동 아이디어, 민들레 사자, 색의 혼합, 얼음 놀이'),
]:
    add(t, cat, u, d, k)

# ---------- 11) 팝업·전시 캘린더 (popups.html#pu-N) ----------
if os.path.exists('popups.html'):
    psrc = open('popups.html', encoding='utf-8').read()
    pm = re.search(r'window\.PU_DATA = (\[.*?\]);\n</script>', psrc, re.S)
    if pm:
        for it in json.loads(pm.group(1).replace('<\\/', '</')):
            per = (it.get('start') + '~' + it['end']) if it.get('start') and it.get('end') else ('~' + (it.get('end') or '') if it.get('end') else '')
            d = ' · '.join(x for x in [it.get('kind', ''), it.get('venue', ''), per, it.get('fee_short', '')] if x)
            k = ', '.join(x for x in [it['title'], it.get('venue', ''), it.get('kind', ''), it.get('fee_short', ''), it.get('region_label', ''), '팝업', '전시', '특별전', '겨울방학', '나들이·산타'] if x)
            add(it['title'], '나들이·산타', 'popups.html#pu-' + str(it['id']), d, k)

# ---------- 12) 중등·고등 수학 단원별 학습지 (math-mid · math-high, 2026-12-31) ----------
for fn, label in [('math-mid.html', '중등'), ('math-high.html', '고등·수능')]:
    if not os.path.exists(fn):
        continue
    src = open(fn, encoding='utf-8').read()
    mm = re.search(r'window\.MS_DATA = (\{.*?\});\n</script>', src, re.S)
    if not mm:
        continue
    md = json.loads(mm.group(1).replace('<\\/', '</'))
    units_n = sum(len(g['units']) for g in md['groups'])
    probs_n = sum(len(u['probs']) for g in md['groups'] for u in g['units'])
    add_page(fn, '%s 수학 단원별 학습지 — %d단원 핵심 개념·연습문제 %d문항' % (label, units_n, probs_n), '학습지·색칠')
    for g in md['groups']:
        gu = len(g['units']); gp = sum(len(u['probs']) for u in g['units'])
        titles = ', '.join('%s %s' % (u['no'], u['title']) for u in g['units'])
        add('%s %s 수학 단원별 학습지 — %d단원 %d문항' % (label, g['label'], gu, gp), '학습지·색칠', '%s?g=%s' % (fn, g['id']),
            '%s — %s · 핵심 개념·공식 정리 + 연습문제 %d문항 + 정답·풀이 · A4 %d장' % (g['label'], titles, gp, gu * 2),
            ', '.join([label + ' 수학', g['label'] + ' 수학', '단원별 학습지', '핵심 개념', '연습문제', '정답 풀이'] + [u['title'] for u in g['units']]))
        for u in g['units']:
            ct = ', '.join(c['t'] for c in u['concepts'])
            add('%s %s %s %s — 수학 단원별 학습지 (%d문항)' % (label, g['label'], u['no'], u['title'], len(u['probs'])), '학습지·색칠',
                '%s?g=%s#unit-%s' % (fn, g['id'], u['id']),
                '%s · %s · 연습문제 %d문항 · 정답·풀이 · A4 2장' % (u['sub'], ct, len(u['probs'])),
                ', '.join([u['title'], g['label'] + ' ' + u['title'], label + ' 수학', label + ' 수학 학습지', '단원별 학습지',
                           '핵심 개념', '연습문제', '정답과 풀이', 'A4 인쇄'] + [c['t'] for c in u['concepts']]))

# ---------- 13) 중등 국어·영어 문법 단원별 학습지 (korean-mid · english-mid-grammar, 2026-12-31) ----------
for fn, label, extra_kw in [('korean-mid.html', '국어', ['중등 국어', '국어 학습지', '문학', '독서', '문법', '화법', '작문', '매체']),
                            ('english-mid-grammar.html', '영문법', ['중등 영문법', '영어 문법', '영문법 학습지', '문법 공식', '영작'])]:
    if not os.path.exists(fn):
        continue
    src = open(fn, encoding='utf-8').read()
    mm = re.search(r'window\.MS_DATA = (\{.*?\});\n</script>', src, re.S)
    if not mm:
        continue
    md = json.loads(mm.group(1).replace('<\\/', '</'))
    units_n = sum(len(g['units']) for g in md['groups'])
    probs_n = sum(len(u['probs']) for g in md['groups'] for u in g['units'])
    add_page(fn, '중등 %s 단원별 학습지 — %d단원 핵심 개념·연습문제 %d문항' % (label, units_n, probs_n), '학습지·색칠')
    for g in md['groups']:
        gu = len(g['units']); gp = sum(len(u['probs']) for u in g['units'])
        titles = ', '.join('%s %s' % (u['no'], u['title']) for u in g['units'])
        add('중등 %s %s %s 단원별 학습지 — %d단원 %d문항' % (g['label'], label, '국어' if label == '국어' else '영문법', gu, gp), '학습지·색칠',
            '%s?g=%s' % (fn, g['id']),
            '%s — %s · 핵심 개념 정리 + 연습문제 %d문항 + 정답·해설 · A4 %d장' % (g['label'], titles, gp, gu * 2),
            ', '.join([label + ' 중등', g['label'] + ' ' + label, '단원별 학습지', '핵심 개념', '연습문제', '정답 해설'] + extra_kw + [u['title'] for u in g['units']]))
        for u in g['units']:
            ct = ', '.join(c['t'] for c in u['concepts'])
            add('중등 %s %s %s %s — %s 단원별 학습지 (%d문항)' % (g['label'], label, u['no'], u['title'], '국어' if label == '국어' else '영문법', len(u['probs'])), '학습지·색칠',
                '%s?g=%s#unit-%s' % (fn, g['id'], u['id']),
                '%s · %s · 연습문제 %d문항 · 정답·해설 · A4 2장' % (u['sub'], ct, len(u['probs'])),
                ', '.join([u['title'], g['label'] + ' ' + u['title'], label + ' 중등', label + ' 학습지', '단원별 학습지',
                           '핵심 개념', '연습문제', '정답과 해설', 'A4 인쇄'] + extra_kw + [c['t'] for c in u['concepts']]))

# ---------- 14) 고등·수능 영어 구문·어법·18유형 학습지 (english-high-exam, 2026-12-31) ----------
fn = 'english-high-exam.html'
if os.path.exists(fn):
    src = open(fn, encoding='utf-8').read()
    mm = re.search(r'window\.MS_DATA = (\{.*?\});\n</script>', src, re.S)
    if mm:
        md = json.loads(mm.group(1).replace('<\\/', '</'))
        g_syn, g_gram, g_type = md['groups'][0], md['groups'][1], md['groups'][2]
        p_syn = sum(len(u['probs']) for u in g_syn['units'])
        p_gram = sum(len(u['probs']) for u in g_gram['units'])
        add_page(fn, '고등·수능 영어 구문·어법·18유형 — 핵심 구문 8·빈출 어법 8·독해 18유형 공식', '학습지·색칠')
        for g, label, prob_txt in [(g_syn, '핵심 구문', '구문 공식·끊어 읽기·해석 %d문항' % p_syn),
                                   (g_gram, '빈출 어법', '어법 포인트·어법 고르기 %d문항' % p_gram)]:
            titles = ', '.join('%s %s' % (u['no'], u['title']) for u in g['units'])
            add('고등·수능 영어 %s — %s (%s)' % (label, g['label'], prob_txt), '학습지·색칠', '%s?g=%s' % (fn, g['id']),
                '%s — %s · 정답·해설 · A4 16장' % (g['label'], titles),
                ', '.join(['고등 영어', '수능 영어', '2028 수능 영어', label, '구문 독해', '끊어 읽기', '어법', '단원별 학습지'] + [u['title'] for u in g['units']]))
            for u in g['units']:
                ct = ', '.join(c['t'] for c in u['concepts'])
                add('고등·수능 영어 %s %s %s — %s (%d문항)' % (label, u['no'], u['title'], '구문' if g['id'] == 'syn' else '어법', len(u['probs'])), '학습지·색칠',
                    '%s?g=%s#unit-%s' % (fn, g['id'], u['id']),
                    '%s · %s · %d문항 · 정답·해설 · A4 2장' % (u['sub'], ct, len(u['probs'])),
                    ', '.join([u['title'], '고등 영어', '수능 영어', label, '단원별 학습지', '정답 해설'] + [c['t'] for c in u['concepts']]))
        titles = ', '.join('%s %s' % (u['no'], u['title']) for u in g_type['units'])
        add('고등·수능 영어 독해 18유형 공식 — 올림포스 18유형 접근 전략·시그널·실전 팁', '학습지·색칠', '%s?g=type' % fn,
            '독해 18유형 — %s · 핵심 접근 전략·시그널·실전 적용 팁 · A4 3장' % titles,
            ', '.join(['고등 영어', '수능 영어', '독해 18유형', '올림포스 18유형', '빈칸 추론', '순서 배열', '문장 삽입', '요약문 완성', '무관한 문장', '어법 정확성', '어휘 적절성'] + [u['title'] for u in g_type['units']]))
        for u in g_type['units']:
            ct = ', '.join(c['t'] for c in u['concepts'])
            add('고등·수능 영어 독해 %s유형 %s — 유형 공략' % (u['no'], u['title']), '학습지·색칠',
                '%s?g=type#unit-%s' % (fn, u['id']),
                '%s · %s' % (u['sub'], ct),
                ', '.join([u['title'], '독해 ' + u['no'] + '유형', '고등 영어', '수능 영어', '유형 공략'] + [c['t'] for c in u['concepts']]))

# ---------- 15) 선긋기 활동지 7단계 50장 (line-tracing.html?page=N, 2027-01-02) ----------
if os.path.exists('line-tracing.html'):
    ltsrc = open('line-tracing.html', encoding='utf-8').read()
    lm = re.search(r'window\.LT_DATA = (\{.*?\});\n</script>', ltsrc, re.S)
    if lm:
        ltd = json.loads(lm.group(1))
        thmap = {t['no']: t for t in ltd['themes']}
        for pg in ltd['pages']:
            th = thmap[pg['th']]
            add('%s — 선긋기 활동지 %d단계 (A4 1장)' % (pg['title'], th['no']), '학습지·색칠',
                'line-tracing.html?page=%d' % pg['no'],
                '%s · %s · %s' % (th['name'], th['age'], pg['hint']),
                ', '.join([pg['chip'], pg['title'], th['name'], '선긋기', '선긋기 활동지', '유아 선긋기', '선긋기 학습지', '점선 따라 긋기', '연필 잡기', 'A4 인쇄']))

# ---------- 16) 슈퍼심플송 전곡 워크지 405곡 (supersimple-songs.html#sss-N, 2026-12-31) ----------
ss_path = 'assets/data/supersimple-songs.json'
if os.path.exists(ss_path):
    ss = json.load(open(ss_path, encoding='utf-8'))
    for sg in ss['songs']:
        w = ', '.join('%s %s' % (x[0], x[1]) for x in sg['w'])
        add('슈퍼심플송 #%d %s — 영어 동요 워크지' % (sg['i'], sg['t']), '학습지·색칠',
            'supersimple-songs.html#sss-%d' % sg['i'],
            '%s · 권장 %s · %s' % (sg['cat'], sg['age'], w),
            ', '.join(['슈퍼심플송', 'Super Simple Songs', sg['t'], sg['cat'], sg['age']] + [x[0] for x in sg['w']]))

# ---------- 17) 고등·수능 수학 실전 모의고사 1회 (mock-exam-math.html, 2027-01-01) ----------
if os.path.exists('mock-exam-math.html'):
    msrc = open('mock-exam-math.html', encoding='utf-8').read()
    mmk = re.search(r'window\.ME_DATA = (\{.*?\});\n</script>', msrc, re.S)
    if mmk:
        md = json.loads(mmk.group(1).replace('<\\/', '</'))
        qn = len(md['questions'])
        mc = md.get('multiple_choice_count', 0); sa = md.get('short_answer_count', 0)
        add('고등·수능 수학 실전 모의고사 1회 — 수능 시험지 A4 2단 문제지·해설지·온라인 채점', '학습지·색칠', 'mock-exam-math.html',
            '2022 개정 교육과정 공통수학1·2·대수·미적분Ⅰ·확률과 통계 · %d문항(객관식 %d·단답형 %d) · 100분 · 100점 · 수능 시험지 형식 A4 인쇄' % (qn, mc, sa),
            '고등 수학 모의고사, 수능 수학 모의고사, 실전 모의고사, 30문항 100분 100점, 수능 시험지, 모의고사 문제지, 모의고사 해설지, 공통수학1, 공통수학2, 대수, 미적분Ⅰ, 확률과 통계, 고3 수학')
        add('모의고사 1회 시험지 보기 — 30문항 문제지 (A4 2단)', '학습지·색칠', 'mock-exam-math.html?tab=paper',
            '제 2 교시 수학 영역 · 성명·수험번호·수험생 유의사항 · 2단 시험지 · 넉넉한 풀이 여백 · 30문항 100점',
            '수능 시험지 양식, 모의고사 문제지, 2단 시험지, 수능 문제지, 모의고사 출력')
        add('모의고사 1회 정답·해설지 — 빠른 정답표·전 문항 해설', '학습지·색칠', 'mock-exam-math.html?tab=answer',
            '빠른 정답표 1~30번 · [정답]·핵심 개념·단계별 풀이·자주 틀리는 포인트 · 별책 A4 인쇄',
            '모의고사 정답, 모의고사 해설지, 빠른 정답표, 수학 해설, 단계별 풀이, 자주 틀리는 포인트')
        add('모의고사 1회 온라인 채점 — 점수·과목별 결과', '학습지·색칠', 'mock-exam-math.html?tab=grade',
            '객관식 ①~⑤·단답형 정수 입력 · 자동 채점 · 100점 점수·과목별 정답·틀린 번호 해설 바로가기',
            '온라인 채점, 모의고사 채점, 수학 채점, 자동 채점, 모의고사 점수')

# ---------- 18) 고등·수능 국어 실전 모의고사 1회 (mock-exam-korean.html, 2027-01-01) ----------
if os.path.exists('mock-exam-korean.html'):
    ksrc = open('mock-exam-korean.html', encoding='utf-8').read()
    kmk = re.search(r'window\.ME_DATA = (\{.*?\});\n</script>', ksrc, re.S)
    if kmk:
        kd = json.loads(kmk.group(1).replace('<\\/', '</'))
        kqn = len(kd['questions'])
        kmc = kd.get('multiple_choice_count', 0)
        add('고등·수능 국어 실전 모의고사 1회 — 수능 시험지 2단 문제지·해설지·온라인 채점', '학습지·색칠', 'mock-exam-korean.html',
            '2022 개정 교육과정 공통과목(독서·문학)+선택과목 언어와 매체 · %d문항(객관식 %d) · 80분 · 100점 · 지문 10세트 · 수능 시험지 형식 A4 인쇄' % (kqn, kmc),
            '고등 국어 모의고사, 수능 국어 모의고사, 실전 모의고사, 45문항 80분 100점, 수능 시험지, 모의고사 문제지, 모의고사 해설지, 독서, 문학, 언어와 매체, 문법, 매체, 고3 국어')
        add('국어 모의고사 1회 시험지 보기 — 45문항 문제지 (A4 2단)', '학습지·색칠', 'mock-exam-korean.html?tab=paper',
            '제 1 교시 국어 영역 · 성명·수험번호·수험생 유의사항 · 지문 10세트·보기 박스 · 2단 시험지 · 45문항 100점',
            '수능 국어 시험지, 국어 모의고사 문제지, 2단 시험지, 수능 문제지, 모의고사 출력, 지문')
        add('국어 모의고사 1회 정답·해설지 — 빠른 정답표·전 문항 해설·오답 풀이', '학습지·색칠', 'mock-exam-korean.html?tab=answer',
            '빠른 정답표 1~45번 · [정답]·핵심 개념·지문 근거 인용·정답 해설·오답 풀이(4개 선택지)·자주 틀리는 포인트 · 별책 A4 인쇄',
            '국어 모의고사 정답, 국어 해설지, 빠른 정답표, 오답 풀이, 지문 근거, 자주 틀리는 포인트')
        add('국어 모의고사 1회 온라인 채점 — 점수·영역별 결과', '학습지·색칠', 'mock-exam-korean.html?tab=grade',
            '1~45번 ①~⑤ 선택 · 자동 채점 · 100점 점수·독서/문학/문법/매체 영역별 집계·틀린 번호 해설 바로가기',
            '온라인 채점, 모의고사 채점, 국어 채점, 자동 채점, 모의고사 점수, 영역별 성적')

# ---------- 19) 고등·수능 영어 실전 모의고사 1회 (mock-exam-english.html, 2027-01-01) ----------
if os.path.exists('mock-exam-english.html'):
    esrc = open('mock-exam-english.html', encoding='utf-8').read()
    emk = re.search(r'window\.ME_DATA = (\{.*?\});\n</script>', esrc, re.S)
    if emk:
        ed = json.loads(emk.group(1).replace('<\\/', '</'))
        eqn = len(ed['questions'])
        emc = ed.get('multiple_choice_count', 0)
        add('고등·수능 영어 실전 모의고사 1회 — 수능 시험지 2단 문제지·해설지·온라인 채점', '학습지·색칠', 'mock-exam-english.html',
            '2022 개정 교육과정 공통영어1·2·영어Ⅰ·Ⅱ · %d문항(객관식 %d·듣기 17·읽기 28) · 70분 · 100점 · 지문 25개 · 수능 시험지 형식 A4 인쇄' % (eqn, emc),
            '고등 영어 모의고사, 수능 영어 모의고사, 실전 모의고사, 45문항 70분 100점, 수능 시험지, 모의고사 문제지, 모의고사 해설지, 듣기, 읽기, 빈칸추론, 글의 순서, 문장 삽입, 요약문, 고3 영어')
        add('영어 모의고사 1회 시험지 보기 — 45문항 문제지 (A4 2단)', '학습지·색칠', 'mock-exam-english.html?tab=paper',
            '제 3 교시 영어 영역 · 성명·수험번호·수험생 유의사항 · 듣기 1~17번·읽기 지문 25개·25번 도표 그래프 · 2단 시험지 · 45문항 100점',
            '수능 영어 시험지, 영어 모의고사 문제지, 2단 시험지, 수능 문제지, 모의고사 출력, 도표 그래프')
        add('영어 모의고사 1회 정답·해설지 — 빠른 정답표·전 문항 해설·오답 풀이', '학습지·색칠', 'mock-exam-english.html?tab=answer',
            '빠른 정답표 1~45번 · [정답]·듣기 대본·대본 해석·지문 해석·핵심 단어·정답 근거·오답 풀이(4개 선택지)·자주 틀리는 포인트 · 별책 A4 인쇄',
            '영어 모의고사 정답, 영어 해설지, 빠른 정답표, 듣기 대본, 지문 해석, 오답 풀이, 자주 틀리는 포인트')
        add('영어 모의고사 1회 온라인 채점 — 점수·영역별 결과', '학습지·색칠', 'mock-exam-english.html?tab=grade',
            '1~45번 ①~⑤ 선택 · 자동 채점 · 100점 점수·듣기/읽기 영역별 집계·틀린 번호 해설 바로가기',
            '온라인 채점, 모의고사 채점, 영어 채점, 자동 채점, 모의고사 점수, 영역별 성적')

# ---------- 21) 초등 국어 교과서 단원별 (korean-elem.html, 2027-01-02) ----------
fn = 'korean-elem.html'
if os.path.exists(fn):
    src = open(fn, encoding='utf-8').read()
    mm = re.search(r'window\.KE_DATA = (\{.*?\});\n</script>', src, re.S)
    if mm:
        kd = json.loads(mm.group(1).replace('<\\/', '</'))
        grades = kd['grades']
        n_units = sum(g['units'] for g in grades)
        add_page(fn, '초등 국어 교과서 단원별 — 초1~초6 %d단원 성취기준·EBS 만점왕·워크지' % n_units, '학습지·색칠')
        for g in grades:
            g_units = [u for s in g['semesters'] for u in s['units']]
            titles = ', '.join(u['title'] for u in g_units)
            gkw = (['초등 %d학년 국어' % g['g'], '%d학년 국어' % g['g'], '초%d 국어' % g['g'], '초등 국어',
                    '2022 개정 국어', '국어 성취기준', 'EBS 만점왕 국어', '국어 교과서 단원']
                   + [u['title'] for u in g_units])
            add('초등 %d학년 국어 교과서 단원별 — 16단원 성취기준·EBS 만점왕·워크지' % g['g'], '학습지·색칠',
                'korean-elem.html?grade=%d' % g['g'],
                '1학기 8단원·2학기 8단원 — %s' % titles,
                ', '.join(gkw))
            for s in g['semesters']:
                s_units = s['units']
                s_title = '초등 %d학년 %d학기 국어 — %d단원 (%s)' % (g['g'], s['sem'], len(s_units), s.get('ebsTitle') or '')
                add(s_title.strip(), '학습지·색칠',
                    'korean-elem.html?grade=%d#ke-%s' % (g['g'], s['key']),
                    ' '.join('%s %s' % (u['no'] or u['kind'], u['title']) for u in s_units),
                    ', '.join(['초등 %d학년 %d학기 국어' % (g['g'], s['sem']), 'EBS ' + (s.get('ebsTitle') or '')]
                              + [u['title'] for u in s_units]))
                for u in s_units:
                    st = u.get('std') or []
                    std_txt = ('성취기준: ' + st[0]['s']) if st else (u.get('memo') or '')
                    if u.get('ebs'):
                        std_txt += ' · %s %s' % (u['ebs']['t'], u['ebs']['l'])
                    ws_txt = ', '.join(w['n'] for w in (u.get('ws') or []))
                    add('초%d 국어 %s %s %s — 단원 성취기준·EBS 만점왕·워크지' % (
                            g['g'], s['key'], u['no'] or u['kind'], u['title']), '학습지·색칠',
                        'korean-elem.html?grade=%d#%s' % (g['g'], u['id']),
                        (std_txt + ' · 워크지: ' + ws_txt).strip(' ·'),
                        ', '.join(['초%d 국어' % g['g'], '%s %s' % (s['key'], u['title']), u['title'],
                                   '초등 국어', '국어 성취기준', 'EBS 만점왕 국어']
                                  + [x['a'] for x in st[:2]] + [w['n'] for w in (u.get('ws') or [])]))

# ---------- 저장 ----------
os.makedirs('assets/data', exist_ok=True)
out = 'assets/data/search-index.json'
with open(out, 'w', encoding='utf-8') as f:
    json.dump(items, f, ensure_ascii=False, separators=(',', ':'))
print('search index written:', out, 'items:', len(items), 'bytes:', os.path.getsize(out))
from collections import Counter
print(Counter(i['c'] for i in items))
