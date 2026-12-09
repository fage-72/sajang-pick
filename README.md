# 사장픽 (sajang-pick)

식당·자영업 매장의 장비와 비품을 비교하는 정보 사이트입니다.
정적 HTML로 만들고 GitHub Pages로 배포합니다.

- 공개 주소: https://pick.sajangtip.com/ (GitHub Pages 커스텀 도메인, docs/CNAME 자동 생성)
- 콘텐츠: 비교 가이드 10편
  - 장비·비품 6편 (냉장·냉동 / 튀김기 / 포장·배달 / POS·소모품 / 위생·소독 / 환경·안전)
  - 식자재 4편 (한식 / 일식 / 중식 / 양식)

## 구조

```
build.py            정적 사이트 생성기
content_g1.py        가이드 1~3 (데이터)
content_g2.py        가이드 4~6 (데이터)
content_food.py      가이드 7~10 식자재 (데이터)
links.json          쿠팡 파트너스 링크 설정 (여기만 고치면 됨)
assets/             style.css, app.js, img/ (가이드 대표 이미지·홈 히어로)
docs/               빌드 결과물 (GitHub Pages 배포 경로)
```

## 빌드

```bash
python3 build.py
```

`docs/` 가 통째로 다시 생성됩니다. 커밋 후 push 하면 GitHub Pages에 반영됩니다(보통 1~2분).

## 쿠팡 파트너스 링크 교체 방법

1. `links.json` 을 연다.
2. 각 가이드의 `items` 배열에서 바꾸려는 항목을 찾는다.
3. `"url"` 이 `""` 이면 `search_base` + 검색어로 만든 **쿠팡 검색 링크**가 자동으로 들어갑니다.
4. 파트너스 승인 후에는 해당 항목의 `"url"` 에 추적 링크를 넣는다.
   ```json
   {"label": "900폭 테이블냉장고", "note": "1~2인 매장", "query": "업소용 테이블냉장고 900",
    "url": "https://link.coupang.com/a/XXXXXXXX"}
   ```
5. `python3 build.py` → 커밋 → push.

모든 CTA 버튼에는 `rel="sponsored noopener noreferrer"` 와 `target="_blank"` 가 붙고,
글 상단·CTA 하단·푸터에 대가성 문구가 들어갑니다. 문구는 `build.py` 의 `DISCLOSURE` 상수 한 곳에서 관리합니다.

## 파트너·제휴 배너

쿠팡 파트너스 CTA와 구분되는 두 가지 자체 배너가 `build.py`에 있습니다.

- `banner_franchise(compact=False, inline=False)` — 돈 프리미어 전수창업 안내. '파트너 안내 · AD' 배지.
  홈 중간(선택 기준 표 아래)에는 기본형, 가이드 본문 중간에는 `inline=True`(본문 칼럼 폭),
  가이드 본문 하단(유지비 박스 아래)에는 `compact=True`로 들어갑니다.
- `banner_partner()` — 업체 광고·제휴 입점 문의. 'AD · 제휴 입점' 배지, mailto 버튼과
  이메일 복사 버튼(`data-copy`, 동작은 `assets/app.js`). 홈 하단과 가이드 하단에 들어갑니다.

연결 주소·전화·메일은 `build.py` 상단의 `FRANCHISE_URL` / `FRANCHISE_TEL` /
`PARTNER_EMAIL` / `PARTNER_MAIL_SUBJECT` 에서 바꿉니다. 스타일은 `assets/style.css`의
`/* partner promo */` 블록(`.promo`, `.promo-franchise`, `.promo-partner`, `.copy-btn`)입니다.
쿠팡 추적 링크 30개와 대가성 문구(`DISCLOSURE`)는 이 배너들과 별개로 유지됩니다.

## 가이드 추가하기

`content_g1.py` / `content_g2.py` / `content_food.py` 의 `GUIDES` 리스트에 항목을 추가하고,
`links.json` 의 `guides` 에 같은 `slug` 를 넣은 뒤 `python3 build.py` 를 실행합니다.
홈 카드, sitemap, 관련 가이드 링크가 자동으로 갱신됩니다.
`build.py` 의 `PRIMARY_CATS`·`CAT_GROUPS` 에 카테고리를 등록하면 홈 필터에도 나타납니다.

대표 이미지를 넣으려면 `assets/img/` 에 16:9 JPG(1600×900 권장)를 넣고
`build.py` 의 `GUIDE_IMAGES` 에 `slug: (파일명, 대체 텍스트)` 를 추가합니다.
등록하지 않은 가이드는 이미지 없이 빌드됩니다.

## 배포 설정

GitHub Pages 소스: `main` 브랜치 / `docs` 폴더.
`docs/.nojekyll` 이 있어 Jekyll 처리를 건너뜁니다.
