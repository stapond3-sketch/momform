# 맘폼 — 0원 생활 서식 (정적 사이트)

## 0. 디자인 시스템 — 시안 1안 「컴팩트 앱형」(2026-12-22 적용)

- 색 토큰: 순백 `#FFFFFF` 바탕 · 블랙 `#0A0A0A` 포인트 · 라인 `#E4E4E4`/`#D4D4D4` · 회색 텍스트 `#757575` · 연회색 `#F6F6F6` (브랜드 컬러 없음).
- `assets/v1.css` — 페이지 `<head>` 맨 끝(인라인 `<style>` 뒤)에 링크하는 v1 레이어. 46/52px 1줄 헤더, 컨트롤 바(`.v1bar`), 타일 2열, 페이지네이션(`.v1-pg`), 아코디언(`.v1-acc`), 컴팩트 카드.
- `assets/v1.js` — 페이지별 설정(`CFG`)으로 ① 필터 칩을 드롭다운(`select`)으로 바꾸고 ② 목록을 12개 단위 페이지네이션(`‹ 1 2 3 ›`)으로 자르고 ③ 가이드 페이지(`discipline`·`school-safety`·`media-safety`)를 아코디언으로 접습니다. 인쇄·PNG·결과 복사·초기화 버튼은 상단 컨트롤 바로 옮겨 기존 기능을 그대로 호출합니다.
- 새 페이지를 만들 때는 `assets/v1.css` 링크와 `assets/v1.js` 스크립트를 넣고, 필요하면 `v1.js`의 `CFG`에 필터·목록 선택자만 추가합니다. (자동 생성 스크립트 `tmp/build_events_page.py`·`work/build_gonggu_page.py` 등 템플릿에도 반영됨)


회원가입 없이 칸을 채워 A4로 인쇄하는 생활 서식·학습지·색칠북·계산기 도구 13종 + 애드센스 심사용 페이지로 구성된 **완전한 정적 웹사이트**입니다.
서버·데이터베이스·빌드 과정이 필요 없습니다. 폴더를 그대로 올리면 바로 서비스됩니다.

## 1. 폴더 구조

```
life-templates-site/
├── index.html            메인 (도구 13개 카드, 카테고리 탭, 사용 안내)
├── exp.html              교외·현장체험학습 신청서 & 보고서
├── sticker.html          맞춤 칭찬스티커판
├── move.html             날짜 자동 이사 체크리스트 (진행률 localStorage 저장)
├── prep.html             어린이집·유치원·초등 입학 준비물 체크리스트
├── absent.html           결석 신고서·결석계 (학교 / 어린이집)
├── coloring.html         색칠공부 도안 — 창작 4종 + 스토리텔링 색칠북 8종 32장면(아기돼지 3형제, 코가 길어지는 약속 동화, 해와 달이 된 오누이, 토끼와 거북이, 흥부와 놀부, 개미와 베짱이, 빨간 모자, 미운 오리 새끼) = 36장면
├── tax-calc.html         세금 계산기 (프리랜서 3.3% 원천징수·종합소득세·증여세·주택 취득세, 결과 A4 인쇄)
├── loan-calc.html        대출이자 계산기 (원리금균등·원금균등·만기일시, 거치기간, 회차별 상환 스케줄)
├── hangul.html           한글 가나다라 · 기초 낱말 따라쓰기 (자음·모음·낱말 + 그림 SVG)
├── alphabet.html         알파벳 A~Z · 기초 영단어 쓰기 (4선지 점선 따라쓰기)
├── countries.html        세계 국기 색칠 · 수도 학습지 (전 세계 196개국, 대륙별 탭·검색·색칠 선화 assets/flags/·따라쓰기·맞추기)
├── english-videos.html   연령별 영어 영상 추천 가이드 (2~3세 ~ 초등 저학년 15편)
├── events.html           오늘의 클린 이벤트 모음 (목록/캘린더 보기, tmp/build_events_page.py로 매일 생성)
├── about.html            사이트 소개 (애드센스 필수)
├── privacy.html          개인정보처리방침 (애드센스 필수, 쿠키·구글 광고·GA4 통계 안내 포함)
├── contact.html          문의 안내 (애드센스 필수)
├── 404.html              없는 페이지 안내
├── robots.txt            검색 로봇 안내 + sitemap 위치
├── sitemap.xml           페이지 17개 목록 (확장자 없는 클린 URL — Cloudflare Pages 308 리다이렉트에 맞춤)
├── googlefe7c8546568153fb.html / naver69e685eac009aa6848444ef883ec5f1d.html  검색 소유확인 파일
├── assets/
│   ├── style.css         공통 스타일 (캄 웜 아이보리 #FAF8F4 고정 · A4 인쇄 · 2026-12-19 야간모드 삭제)
│   ├── app.js            공통 스크립트 (메뉴·인쇄·저장소·GA4 클릭 추적)
│   ├── flags/            세계 국기 색칠 선화 196개국 SVG (assets/flags/{iso2 소문자}.svg)
│   └── favicon.svg       파비콘 (미니멀 한 장 종이 심볼)
└── README.md             이 파일
```

## 2. 배포 전에 반드시 바꿀 것 (5분)

1. **주소(도메인)** — 지금은 `https://momform.pages.dev`이라는 임시 주소가 들어 있습니다.
   배포 후 실제 주소로 아래 파일의 `https://momform.pages.dev`을 모두 바꾸세요.
   - `sitemap.xml` (17곳, `/events`·`/countries`처럼 확장자 없는 클린 URL)
   - `robots.txt` (1곳)
   - 각 HTML의 `<link rel="canonical">`, `og:url` (확장자 없는 클린 URL)

   폴더 안에서 한 번에 바꾸려면(리눅스·맥):
   ```bash
   grep -rl "https://momform.pages.dev" . | xargs sed -i '' 's|https://momform.pages.dev|https://내주소|g'   # 맥
   grep -rl "https://momform.pages.dev" . | xargs sed -i 's|https://momform.pages.dev|https://내주소|g'      # 리눅스
   ```

2. **문의 이메일** — `contact.html`, `privacy.html`에 실제 문의 이메일(`stapond3@gmail.com`)이 들어가 있습니다. 주소를 바꿀 때는 두 파일을 함께 고치세요.

3. **애드센스 게시자 ID** — 승인 후 각 HTML `<head>`의 주석 처리된 스크립트를 풀고 `ca-pub-0000000000000000`을 본인 ID로 바꾸세요.
   ```html
   <!--
     <script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-0000000000000000" crossorigin="anonymous"></script>
   -->
   ```
   광고를 넣을 자리는 각 페이지 하단의 `<div class="ad-slot">`입니다. 승인 후 그 안에 애드센스 광고 단위 코드를 넣으면 됩니다.

## 3. 0원 호스팅에 올리기

### 방법 A — Netlify Drop (가장 빠름, 1분)
1. <https://app.netlify.com/drop> 접속
2. `life-templates-site` **폴더**를 화면에 끌어다 놓기
3. 나오는 주소(`https://이름.netlify.app`)가 바로 서비스 주소입니다. 무료 플랜으로 충분합니다.

### 방법 B — Cloudflare Pages
1. Cloudflare 가입 → Workers & Pages → Create → Pages → Upload assets
2. 폴더 업로드 → 배포. 주소는 `https://이름.pages.dev`

### 방법 C — GitHub Pages
1. GitHub에 새 저장소(repository)를 만들고 이 폴더의 파일을 업로드
2. Settings → Pages → Source: `Deploy from a branch` → Branch: `main` / root 선택
3. 잠시 뒤 `https://아이디.github.io/저장소이름/` 으로 열립니다.
   (하위 경로로 열리므로 이 사이트는 모든 링크를 상대 경로로 만들었습니다. 그대로 동작합니다.)

> 세 방법 모두 HTTPS가 자동 적용되고 비용이 없습니다. 개인 도메인을 쓰려면 도메인 구입비(연 1~2만원)만 듭니다.

## 4. 인쇄가 잘 되는지 확인하는 방법

- 크롬에서 `Ctrl/Cmd + P` → 대상: PDF로 저장 → **용지 A4, 배율 100%(기본), 여백 기본**
- 각 도구의 ‘인쇄 / PDF’ 버튼을 누르면 **오른쪽 A4 종이만** 인쇄됩니다. (메뉴·버튼·광고는 인쇄에서 자동 제외)
- 휴대폰: 공유 → 인쇄 → ‘PDF로 저장’

## 5. 애드센스 승인 체크리스트

- [ ] 실제 도메인 또는 호스팅 주소로 접속되는가
- [ ] 소개(about)·개인정보처리방침(privacy)·문의(contact) 페이지가 열리는가
- [ ] 문의 이메일이 실제로 받을 수 있는 주소인가
- [ ] 각 도구 페이지에 안내 본문(작성 예시·주의사항·FAQ)이 충분히 있는가 — 이 사이트는 페이지마다 1,500자 이상의 원문 안내를 넣었습니다
- [ ] 광고 코드를 넣은 뒤 광고가 콘텐츠를 가리지 않는가
- [ ] `sitemap.xml`의 주소가 실제 주소와 같은가 → Search Console·네이버 서치어드바이저에 제출

## 6. 수정할 때 알아 둘 점

- 모든 페이지는 **상대 경로**(`exp.html`, `assets/style.css`)를 씁니다. 파일을 다른 폴더로 옮기지 마세요.
- `move.html`, `prep.html`의 체크 상태는 `localStorage`(키 접두사 `hj.`)에 저장됩니다. 서버 저장은 없습니다.
- 색칠 도안은 `tmp/build_coloring.py`(+ `tmp/gen_story.py`, `tmp/gen_story2.py`)로 `coloring.html`을 다시 만듭니다. 계산기 페이지는 `tmp/build_calc_pages.py`로 생성하고, 상단 내비게이션은 `tmp/learn_common.py`·`tmp/build_events_page.py`와 각 HTML을 같이 맞춥니다.
- 서식 문구를 고칠 때는 화면 입력 폼과 `<div id="printArea">` 안의 값을 **함께** 고쳐야 합니다(미리보기는 JS가 입력값으로 덮어씁니다).
- 안내 문구의 근거: 학교생활기록 작성 및 관리지침 별표 8(출결), 주민등록법 제16·37조, 자동차관리법 제11조, 정부24 전입신고 안내. 제도가 바뀌면 해당 문단을 갱신하세요.

## 7. 개인정보 관련

- 서식에 입력한 값은 브라우저에서만 처리되고 서버로 전송되지 않습니다.
- 기본 예시 값은 모두 가상의 이름(`김하늘`, `김보람`, `OO초등학교`)입니다. 실제 개인정보는 넣지 마세요.
- 사이트 운영자의 실명·주소·전화번호는 넣지 않았습니다. 애드센스 계정 정보와 사이트 표기는 별도로 본인 판단에 맞게 추가하세요.

## 8. 2026-12-19 개편 메모

- **공통 헤더**: 데스크톱은 상단 중앙 `MOMFORM` 미니멀 SVG 로고 + 1px 헤어라인 + 중앙 정렬 메뉴, 모바일(≤768px)은 왼쪽 `☰` · 정중앙 로고 · 오른쪽 균형 여백의 3열 그리드. 야간모드(🌙) 버튼과 다크 테마 CSS·JS는 삭제(웜 아이보리 고정).
- **홈 히어로**: “회원가입 없음·결제 없음·설치 없음” 배지와 긴 설명 문단을 삭제하고 한 줄 부제만 남김.
- **세계 국기 학습지**: 17개국 → 전 세계 196개국(유엔 193 + 바티칸 + 팔레스타인 + 대만). 대륙 탭 7종(전체 196 · 아시아 48 · 유럽 45 · 북아메리카 23 · 남아메리카 12 · 오세아니아 14 · 아프리카 54), 한글/영문 검색창, 60개국씩 “더 보기” 렌더링 + `loading="lazy"`, 선택 1장 인쇄 / 현재 목록 전체 인쇄.
- 국기 선화 출처: 기존 직접 그린 17개국은 유지, 나머지 179개국은 MIT 라이선스 `flag-icons` 4x3 SVG를 흰 바탕·검은 선 색칠 도안으로 변환(복잡한 국장·두꺼운 획·마커가 있는 32개국은 색 영역 경계를 벡터선으로 추출). 빌드 스크립트: `tmp/build_flags196.py`, `tmp/build_countries196.py`.

## 9. 만든 뒤 확인한 것 (2026-12-18)

- 크로미움(헤드리스)으로 11개 페이지를 열어 **자바스크립트 오류 0건** 확인
- 6개 도구 모두 실제 입력 → 미리보기 반영 → 인쇄(PDF)까지 동작 확인
  - 신청서·보고서·칭찬스티커·이사 요약·준비물·결석계: **각각 A4 1장**으로 출력됨
  - 색칠공부: 도안 1장 인쇄 = 1장, ‘4장 모두 인쇄’ = 4장
  - 이사 체크리스트: 새로 고침 후에도 체크 상태(3%) 유지
- 모바일(390px)에서 카드·폼·미리보기 세로 배치 확인
- 개인정보(실명·전화번호·주소) 하드코딩 없음 — 모든 예시는 가상 값(`김하늘`, `OO초등학교`)

## 10. 2026-12-21 맘폼(MOMFORM) 리브랜딩 · 통합검색 · 개별 SEO 페이지

- **브랜드 통일**: 로고 부제·타이틀·og·푸터·본문의 `한장서식`을 `맘폼`/`MOMFORM`으로 통일. `한장서식`은 검색 유입용으로 각 페이지 `<meta name="keywords">`에만 남김. 기본 공유 이미지 `assets/og-default.png`(1200×630) 추가, 전 페이지 `og:image`·`twitter:card` 반영.
- **meta description**: 160자 넘던 설명을 150자 이내로 압축(english-books·english-videos·heroes·english-course 외 alphabet·index·kids-places·math-print·maze·school-safety·salary-calc 포함).
- **홈 통합검색**: `index.html` 히어로 아래 검색창. 정적 인덱스 `assets/data/search-index.json`(441항목 — 도구·서식·학습지 페이지 29, 개별 도안 60, 위인 74, 세계 국기 196, 나들이·키즈카페 77, 계산기 10). 한글 초성 검색(`ㅅㅂㅊ`→소방차, `ㅇㅅ`→의사) 지원, 결과 클릭 시 개별 페이지 또는 딥링크(`heroes.html?item=`, `countries.html?c=`, `kids-places.html?place=`, `tax-calc.html?calc=`)로 이동.
- **개별 도안 SEO 페이지 60개**: `c/{slug}.html` — 테마 색칠 33(`c/firetruck` 등)·직업 15(`c/job-doctor` 등)·문화유산 12(`c/heritage-geobukseon` 등). 각 페이지에 고유 title·description, `WebPage`+`ImageObject`+`BreadcrumbList` JSON-LD, A4 미리보기·인쇄·PNG 저장, 같은 카테고리 관련 도안 4개. 허브 카드(`coloring`·`jobs`·`heritage`)와 미리보기 바에서 개별 페이지로 연결. `sitemap.xml` 93 URL(루트 33 + c/ 60).
- **계산기 6종**: 입력값을 URL 쿼리 파라미터로 유지(`salary-calc?sal=…&nt=…&fam=…&child=…&inc=1`, `loan-calc?p=…&r=…&t=…&u=…&g=…&m=…`, `tax-calc?calc=…&wh=…`, `unemployment-calc?wage=…&period=…&age=…&hours=…`, `severance-calc?start=…&end=…&days=…&wage=…&bonus=…`, `savings-calc?mode=…&amount=…&months=…&rate=…&tax=…`)하고 `📋 결과 복사`·`🔗 공유 링크` 버튼 추가.
- **육아 한 바퀴 내부 링크**: `kids-places` ↔ `exp` ↔ `diary-dictation` ↔ `sticker` 페이지에 다음 행동 링크 모듈(`.care-cycle`) 배치. `색칠공부 36종` 옛 라벨을 `테마 색칠 33종`으로 정리.
- **전국 공공 키즈카페**: `kids-places.html`에 수원시민 이용 가능 시설 18곳(인천 아이사랑꿈터·연수 꿈빛나래·강화행복키즈카페·김포·고양어린이박물관·대구 4곳·대전 4곳·부산 들락날락·부산형 키즈카페·세종 3종) 카드 추가(전체 77곳) + 확인일 2026-12-21·출처·주의사항·단독 이용 불가 표를 안내 아코디언에 정리.
- **빌드 스크립트**(저장소 루트에서 실행):
  - `python3 scripts/build_item_pages.py` → `c/*.html` 60개 생성
  - `python3 scripts/build_search_index.py` → `assets/data/search-index.json` 생성
  - `python3 scripts/build_sitemap.py` → `sitemap.xml` 생성
