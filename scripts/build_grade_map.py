#!/usr/bin/env python3
# 맘폼 학년 뎁스(중1~중3 · 고1~고3·수능) 지도 빌더 → assets/data/grade-map.js
#   forms.html 학년 카드의 학년 배지(단원·문항 수)와 한 줄 설명을 실제 학습지 HTML 데이터에서 집계해 채운다.
#   숫자는 손으로 적지 않는다 — 각 페이지의 window.MS_DATA / HL_DATA / HR_DATA 를 읽어 합산한다.
#   사용: python3 scripts/build_grade_map.py  (저장소 루트에서 실행)
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)


def page_text(name):
    with open(name, encoding='utf-8') as f:
        return f.read()


def ms_data(name):
    src = page_text(name)
    m = re.search(r'window\.MS_DATA = (\{.*?\});\n', src, re.S)
    if not m:
        raise SystemExit('MS_DATA not found: ' + name)
    return json.loads(m.group(1))


def hl_data(name):
    src = page_text(name)
    m = re.search(r'window\.HL_DATA = (\{.*?\});\n', src, re.S)
    if not m:
        raise SystemExit('HL_DATA not found: ' + name)
    return json.loads(m.group(1))


def hr_data(name):
    src = page_text(name)
    m = re.search(r'window\.HR_DATA = (\{.*?\});\n', src, re.S)
    if not m:
        raise SystemExit('HR_DATA not found: ' + name)
    return json.loads(m.group(1))


MS = {
    'korean-mid.html': ms_data('korean-mid.html'),
    'english-mid-grammar.html': ms_data('english-mid-grammar.html'),
    'math-mid.html': ms_data('math-mid.html'),
    'math-high.html': ms_data('math-high.html'),
    'english-high-exam.html': ms_data('english-high-exam.html'),
}
HL = {'korean-high-lit.html': hl_data('korean-high-lit.html')}
HR = {'korean-high-reading.html': hr_data('korean-high-reading.html')}


def group_stats(page, gids):
    """MS_DATA 그룹들의 (단원 수, 문항 수) 합."""
    d = MS[page]
    by = {g['id']: g for g in d['groups']}
    units = probs = 0
    for gid in gids:
        g = by[gid]
        units += len(g['units'])
        probs += sum(len(u.get('probs') or []) for u in g['units'])
    return units, probs


def item_count(page, tab):
    d = HL.get(page) or HR.get(page)
    return len(d[tab]['items'])


# 학년 카드 정의 — (학년, 라벨, href, 원천, 대표 단원 한 줄)
SPEC = [
    ('ko/mid', '중등', [
        ('1', '중1', 'korean-mid.html?grade=1', ('ms', 'korean-mid.html', ['m1']),
         '운율·비유와 상징, 요약·추론 독서, 품사 9분류'),
        ('2', '중2', 'korean-mid.html?grade=2', ('ms', 'korean-mid.html', ['m2']),
         '화자와 서술자, 설명·논증 방법, 음운·문자 체계'),
        ('3', '중3', 'korean-mid.html?grade=3', ('ms', 'korean-mid.html', ['m3']),
         '심미적 체험, 음운 변동, 문장 성분, 토론·연설'),
    ]),
    ('en/mid', '중등', [
        ('1', '중1', 'english-mid-grammar.html?grade=1', ('ms', 'english-mid-grammar.html', ['m1']),
         'be동사·일반동사, 인칭대명사, 현재진행·과거·미래시제'),
        ('2', '중2', 'english-mid-grammar.html?grade=2', ('ms', 'english-mid-grammar.html', ['m2']),
         'to부정사, 동명사, 비교급·최상급, 수동태 기초'),
        ('3', '중3', 'english-mid-grammar.html?grade=3', ('ms', 'english-mid-grammar.html', ['m3']),
         '현재완료, 관계대명사, 가정법 과거, 분사·간접의문문'),
    ]),
    ('math/mid', '중등', [
        ('1', '중1', 'math-mid.html?grade=1', ('ms', 'math-mid.html', ['m1']),
         '소인수분해, 정수와 유리수, 문자와 식, 좌표평면과 그래프'),
        ('2', '중2', 'math-mid.html?grade=2', ('ms', 'math-mid.html', ['m2']),
         '유리수와 순환소수, 식의 계산, 일차부등식·연립방정식, 일차함수'),
        ('3', '중3', 'math-mid.html?grade=3', ('ms', 'math-mid.html', ['m3']),
         '제곱근과 실수, 인수분해, 이차방정식, 이차함수, 삼각비'),
    ]),
    ('ko/high', '고등·수능', [
        ('1', '고1', 'korean-high-lit.html?grade=1', ('items', 'korean-high-lit.html', 'concept'),
         '문학 개념어 100선 — 시점·표현법·갈등'),
        ('2', '고2', 'korean-high-reading.html?grade=2', ('items', 'korean-high-reading.html', 'vocab'),
         '독서 어휘 120선 — 인문·사회·과학·기술'),
        ('3', '고3·수능', 'korean-high-lit.html?grade=3', ('items', 'korean-high-lit.html', 'goeo'),
         '고전 고어 80선 — 고전 시가·산문 필수'),
    ]),
    ('en/high', '고등·수능', [
        ('1', '고1', 'english-high-exam.html?grade=1', ('ms', 'english-high-exam.html', ['syn']),
         '핵심 구문 — 분사구문·관계사·도치·가정법'),
        ('2', '고2', 'english-high-exam.html?grade=2', ('ms', 'english-high-exam.html', ['gram']),
         '빈출 어법 — 수일치·시제·능동/수동·준동사'),
        ('3', '고3·수능', 'english-high-exam.html?grade=3', ('ms', 'english-high-exam.html', ['type']),
         '독해 18유형 — 빈칸·순서·삽입·요약문 완성'),
    ]),
    ('math/high', '고등·수능', [
        ('1', '고1', 'math-high.html?grade=1', ('ms', 'math-high.html', ['h1', 'h2']),
         '공통수학1·2 — 다항식·방정식·도형의 방정식·집합과 명제'),
        ('2', '고2', 'math-high.html?grade=2', ('ms', 'math-high.html', ['al', 'ca']),
         '대수·미적분Ⅰ — 지수·로그·삼각함수·수열·미분·적분'),
        ('3', '고3·수능', 'math-high.html?grade=3', ('ms', 'math-high.html', ['pr']),
         '확률과 통계 — 경우의 수·확률·통계'),
    ]),
]


def build():
    out = {}
    for key, hub_label, grades in SPEC:
        rows = []
        for grade, label, href, src, desc in grades:
            units = probs = items = 0
            if src[0] == 'ms':
                units, probs = group_stats(src[1], src[2])
                if probs > 0:
                    pill = '%d단원 · %d문항' % (units, probs)
                elif units > 0:
                    pill = '%d유형 공식' % units
                else:
                    pill = ''
            else:
                items = item_count(src[1], src[2])
                pill = '%d개' % items
            rows.append({
                'grade': grade, 'label': label, 'href': href,
                'units': units, 'probs': probs, 'items': items,
                'pill': pill, 'desc': desc,
            })
        out[key] = {'label': hub_label, 'grades': rows}
    return out


def main():
    data = build()
    # ---- 검증: 학년 합계가 각 페이지 전체 문항 수와 같은지 ----
    checks = [
        ('korean-mid.html', 85), ('english-mid-grammar.html', 84), ('math-mid.html', 145),
        ('english-high-exam.html', 72), ('math-high.html', 96),
    ]
    for page, total in checks:
        got = 0
        for key in ('ko/mid', 'en/mid', 'math/mid', 'en/high', 'math/high'):
            for g in data[key]['grades']:
                if g['href'].split('?')[0] == page:
                    got += g['probs']
        if got != total:
            raise SystemExit('문항 합계 불일치: %s %d != %d' % (page, got, total))
    # 단원 합계
    uni = {}
    for key, hub in data.items():
        for g in hub['grades']:
            p = g['href'].split('?')[0]
            uni[p] = uni.get(p, 0) + g['units']
    for page, total in [('korean-mid.html', 12), ('english-mid-grammar.html', 12), ('math-mid.html', 18),
                        ('math-high.html', 16), ('english-high-exam.html', 34)]:
        if uni.get(page, 0) != total:
            raise SystemExit('단원 합계 불일치: %s %s != %d' % (page, uni.get(page), total))

    js = ['/* 맘폼 학년 뎁스 지도 — scripts/build_grade_map.py 가 실제 학습지 HTML 데이터에서 자동 집계. 직접 고치지 말 것. */',
          'window.MOMFORM_GRADE_MAP = ' + json.dumps(data, ensure_ascii=False, indent=1) + ';']
    os.makedirs('assets/data', exist_ok=True)
    with open('assets/data/grade-map.js', 'w', encoding='utf-8') as f:
        f.write('\n'.join(js) + '\n')

    for key, hub in data.items():
        print('[%s] %s' % (key, hub['label']))
        for g in hub['grades']:
            print('  %-5s %-34s %-16s %s' % (g['label'], g['href'], g['pill'], g['desc']))
    print('written: assets/data/grade-map.js')


if __name__ == '__main__':
    main()
