# -*- coding: utf-8 -*-
"""사장픽 정적 사이트 생성기.

사용법:
    python3 build.py

- content_g1.py / content_g2.py 의 GUIDES 를 읽어 docs/ 에 HTML 을 만든다.
- 쿠팡 파트너스 링크는 links.json 한 곳에서 관리한다.
"""
import json
import hashlib
import shutil
import urllib.parse
from datetime import datetime, timedelta, timezone
from html import escape
from pathlib import Path

BASE_URL = "https://pick.sajangtip.com"
SITE_HOST = "pick.sajangtip.com"
SITE_NAME = "사장픽"
SITE_TAGLINE = "식당·자영업 장비·비품 실전 비교"
DISCLOSURE = ("이 게시물은 쿠팡 파트너스 활동의 일환으로, "
              "이에 따른 일정액의 수수료를 제공받을 수 있습니다.")

# 파트너 배너(전수창업 안내)와 제휴 입점 문의 배너 설정
FRANCHISE_URL = "https://www.donpremier.com/"
FRANCHISE_TEL = "010-6297-6231"
PARTNER_EMAIL = "shootjh@gmail.com"
PARTNER_MAIL_SUBJECT = "[사장픽] 광고·제휴 입점 문의"

ROOT_DIR = Path(__file__).resolve().parent
DOCS = ROOT_DIR / "docs"
ASSETS_SRC = ROOT_DIR / "assets"

from content_g1 import GUIDES as G1  # noqa: E402
from content_g2 import GUIDES as G2  # noqa: E402
from content_food import GUIDES as G3  # noqa: E402

GUIDES = G1 + G2 + G3
BY_SLUG = {g["slug"]: g for g in GUIDES}

# 가이드별 대표 이미지: slug -> (파일명, 대체 텍스트)
# 이미지는 assets/img/ 에 두면 build 시 docs/assets/img/ 로 복사된다.
GUIDE_IMAGES = {
    "table-fridge": (
        "table-fridge.jpg",
        "스테인리스 업소용 테이블 냉장고가 깨끗한 식당 주방 작업대 아래에 놓인 모습"),
    "fryer": (
        "fryer.jpg",
        "스테인리스 업소용 튀김기와 튀김 바구니가 주방 조리대 위에 놓인 모습"),
    "packaging": (
        "packaging.jpg",
        "식당 포장용 PP 용기와 뚜껑, 종이 봉투가 카운터에 가지런히 준비된 모습"),
    "pos-receipt": (
        "pos-receipt.jpg",
        "식당 카운터의 포스 단말기와 영수증 프린터, 감열지 롤"),
    "hygiene-supplies": (
        "hygiene-supplies.jpg",
        "스테인리스 작업대 위에 정리된 식품용 온도계, 산가 테스트지, 위생 용품"),
    "air-cctv": (
        "air-cctv.jpg",
        "식당 홀에 세워 둔 공기청정기와 천장에 설치된 돔형 CCTV 카메라"),
    "food-korean": (
        "food-korean.jpg",
        "스테인리스 작업대 위에 담긴 고춧가루와 간장, 김치 통이 놓인 한식 주방 준비대"),
    "food-japanese": (
        "food-japanese.jpg",
        "생빵가루와 쯔유, 우동면, 와사비가 가지런히 놓인 일식 조리 준비대"),
    "food-chinese": (
        "food-chinese.jpg",
        "대용량 식용유와 춘장, 굴소스, 중화면이 놓인 중식 주방 조리대"),
    "food-western": (
        "food-western.jpg",
        "파스타 건면과 올리브오일, 홀 토마토 통조림, 파르미지아노 치즈가 놓인 양식 준비대"),
}
HERO_IMAGE = (
    "hero-kitchen.jpg",
    "스테인리스 작업대와 팬 조명이 정돈된 식당 오픈 주방")
IMG_CAPTION = "이미지는 이해를 돕기 위한 연출 컷입니다. 실제 추천 제품과 다를 수 있습니다."
IMG_W, IMG_H = 1600, 900

# 대분류 필터와 세부 필터. 카드에는 '그룹 + cat_key' 토큰이 붙는다.
PRIMARY_CATS = [
    ("all", "전체"),
    ("gear", "장비·비품"),
    ("food", "식자재"),
]
CAT_GROUPS = [
    ("gear", "장비·비품", [
        ("cold", "주방 냉장·냉동"),
        ("cooking", "조리·튀김"),
        ("packing", "포장·배달"),
        ("pos", "POS·소모품"),
        ("hygiene", "위생·소독"),
        ("env", "환경·안전"),
    ]),
    ("food", "식자재", [
        ("food-korean", "한식"),
        ("food-japanese", "일식"),
        ("food-chinese", "중식"),
        ("food-western", "양식"),
    ]),
]


def guide_group(g):
    return "food" if g["cat_key"].startswith("food") else "gear"


LINKS = json.loads((ROOT_DIR / "links.json").read_text(encoding="utf-8"))

# 정적 자산 캐시 버전: css/js 내용이 바뀌면 자동으로 바뀐다.
_asset_src = b"".join((ASSETS_SRC / n).read_bytes() for n in ("style.css", "app.js"))
ASSET_VER = hashlib.md5(_asset_src).hexdigest()[:8]

# 홈 '한눈에 보기' 표: slug -> (결정 기준, 사기 전 확인)
QUICK = {
    "table-fridge": ("간냉식/직냉식, 폭 900·1200", "반입 경로 실측, 패킹 단품 판매"),
    "fryer": ("유조 용량, 가스/전기", "전기 배선 용량, 후드 풍량"),
    "packaging": ("PP/PET 내열, 개당 단가", "뚜껑 별도 여부, 필름 규격"),
    "pos-receipt": ("57mm/80mm, 롤 지름", "3년치 감열지 비용"),
    "hygiene-supplies": ("기본분야 산가·보관 온도", "평가표 최신 개정본"),
    "air-cctv": ("청정면적·제습량·녹화일수", "필터 연 비용, 촬영 안내판"),
    "food-korean": ("고춧가루 등급·입자, 100g당 단가", "원산지 표시, 개봉 후 냉장 보관"),
    "food-japanese": ("생빵가루 vs 건식, 쯔유 배율", "냉동 해동 계획, 희석 농도"),
    "food-chinese": ("발연점·18L 단가, 춘장 볶음 여부", "기름 회전, 전분 종류"),
    "food-western": ("건면 100g당 단가, 포마스 vs 엑스트라버진", "개봉 후 냉장·소분 계획"),
}

KST = timezone(timedelta(hours=9))
TODAY = datetime.now(KST).date().isoformat()


# ------------------------------------------------------------------ utils
def a(text):
    """attribute 용 escape"""
    return escape(str(text), quote=True)


def cta_href(item):
    if item.get("url"):
        return item["url"]
    return LINKS["search_base"] + urllib.parse.quote(item["query"])


def rel(path):
    return f"{BASE_URL}/{path}" if path else f"{BASE_URL}/"


# ------------------------------------------------------------------ pieces
def head(title, desc, url, root, og_type="website", ld=None, image=None, image_alt=""):
    og_image = ""
    if image:
        img_url = f"{BASE_URL}/assets/img/{image}"
        og_image = (
            f'<meta property="og:image" content="{a(img_url)}">\n'
            f'<meta property="og:image:width" content="{IMG_W}">\n'
            f'<meta property="og:image:height" content="{IMG_H}">\n'
            f'<meta property="og:image:alt" content="{a(image_alt)}">\n'
            f'<meta name="twitter:image" content="{a(img_url)}">\n'
        )
    ld_block = ""
    if ld:
        ld_block = ('<script type="application/ld+json">'
                    + json.dumps(ld, ensure_ascii=False, separators=(",", ":"))
                    + "</script>")
    return f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title>
<meta name="description" content="{a(desc)}">
<link rel="canonical" href="{a(url)}">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta name="author" content="{SITE_NAME} 편집팀">
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="{SITE_NAME}">
<meta property="og:title" content="{a(title)}">
<meta property="og:description" content="{a(desc)}">
<meta property="og:url" content="{a(url)}">
<meta property="og:locale" content="ko_KR">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{a(title)}">
<meta name="twitter:description" content="{a(desc)}">
{og_image}<meta name="theme-color" content="#14293f">
<link rel="icon" href="{root}assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{root}assets/style.css?v={ASSET_VER}">
{ld_block}
</head>
<body>"""


def header(root):
    return f"""<header class="site-header">
  <div class="wrap">
    <a class="brand" href="{root}index.html">사장<em>픽</em><span>{SITE_TAGLINE}</span></a>
    <nav class="nav" aria-label="주요 메뉴">
      <a href="{root}index.html#guides">가이드</a>
      <a href="{root}index.html#food">식자재</a>
      <a href="{root}about.html">운영 안내</a>
      <a class="nav-cta" href="{root}index.html#guides">장비·식자재 비교</a>
    </nav>
  </div>
</header>"""


def footer(root):
    guide_links = "\n".join(
        f'        <a href="{root}guides/{g["slug"]}.html">{escape(g["cat"])}</a>'
        for g in GUIDES
    )
    return f"""<footer class="site-footer">
  <div class="wrap">
    <div class="footer-top">
      <div class="footer-brand">
        <b>사장<em>픽</em></b>
        <p>식당과 자영업 매장에서 실제로 쓰는 기준으로 장비·비품을 비교합니다. 스펙표의 숫자보다 매장 규모에 맞는지, 5년 뒤에도 부품이 있는지를 먼저 봅니다.</p>
      </div>
      <nav class="footer-nav" aria-label="가이드 목록">
{guide_links}
        <a href="{root}about.html">운영 안내</a>
      </nav>
    </div>
    <div class="footer-bottom">
      <p>{DISCLOSURE}</p>
      <p>가격·사양·제도는 각 판매처와 기관의 공지 기준이며, 게시 시점 이후 달라질 수 있습니다. 구매 결정 전 판매 페이지의 최신 정보를 확인하세요. 본 사이트의 콘텐츠는 정보 제공을 목적으로 하며, 제품 사용 중 발생한 문제에 대한 책임은 판매처의 보증 조건을 따릅니다.</p>
      <p class="copyright">© {datetime.now(KST).year} {SITE_NAME}. All rights reserved.</p>
    </div>
  </div>
</footer>"""


def banner_franchise(compact=False, inline=False):
    """돈 프리미어 전수창업 안내 배너.

    쿠팡 파트너스 CTA 와 섞이지 않도록 '파트너 안내 · AD' 배지를 달고,
    링크에는 sponsored 대신 noopener 만 붙인다(자사 사업 안내).
    """
    points = ""
    lede = ("서울 일원동에서 수제 돈카츠 전문점 <strong>돈 프리미어</strong>를 운영하며 쌓은 "
            "조리 기술·소스·운영 노하우를 전수합니다. 매출·원가·인건비까지 실제 숫자로 정리한 "
            "손익 구조도 함께 공개합니다.")
    if compact:
        lede = ("조리 기술·소스·운영 노하우와 매출·원가·인건비 실전 손익 구조까지, "
                "돈 프리미어가 그대로 전수합니다.")
    else:
        points = """\n  <ul class="promo-points">
    <li>돈카츠 조리 기술과 소스 레시피 전수</li>
    <li>주방 동선·메뉴 구성·재료 발주까지 운영 노하우</li>
    <li>매출·원가·인건비 실전 손익 구조 공개</li>
  </ul>"""
    return f"""<section class="promo promo-franchise{' promo-compact' if compact else ''}{' promo-inline' if inline else ''}" aria-label="돈 프리미어 전수창업 안내 (파트너 안내)">
  <p class="promo-badge">파트너 안내 · AD</p>
  <h2>{'수제 돈카츠 주방, 그대로 넘겨드립니다' if compact else '수제 돈카츠, 그 주방을 그대로 넘겨드립니다'}</h2>
  <p class="promo-lede">{lede}</p>{points}
  <div class="promo-actions">
    <a class="promo-btn promo-btn-primary" href="{FRANCHISE_URL}" target="_blank" rel="noopener">돈 프리미어 바로가기 <span aria-hidden="true">→</span></a>
    <a class="promo-btn promo-btn-line" href="tel:{FRANCHISE_TEL}">전화 상담 {FRANCHISE_TEL}</a>
  </div>
  <p class="promo-note">전수창업·창업 상담 매일 10:00~21:00 · 돈 프리미어 (서울 강남구 일원동)</p>
</section>"""


def banner_partner():
    """업체 광고·제휴 입점 문의 배너 (메일 + 주소 복사)."""
    subject = urllib.parse.quote(PARTNER_MAIL_SUBJECT)
    return f"""<section class="promo promo-partner" aria-label="업체 광고·제휴 입점 문의">
  <p class="promo-badge">AD · 제휴 입점</p>
  <h2>사장님 가게에 필요한 업체, 사장픽에서 소개합니다</h2>
  <p class="promo-lede">주방설비, 식자재 도매, 포스·키오스크, 세무·노무처럼 자영업·식당 사장님이 실제로 찾는 업체의 광고·제휴 입점 문의를 받고 있습니다. 업체명과 취급 품목, 연락처를 적어 보내 주시면 검토 후 안내해 드립니다.</p>
  <div class="promo-actions">
    <a class="promo-btn promo-btn-primary" href="mailto:{PARTNER_EMAIL}?subject={subject}">광고·제휴 입점 문의하기 <span aria-hidden="true">→</span></a>
    <button class="copy-btn" type="button" data-copy="{PARTNER_EMAIL}" aria-label="이메일 주소 {PARTNER_EMAIL} 복사">
      <span class="copy-mail">{PARTNER_EMAIL}</span><span class="copy-label">복사</span>
    </button>
  </div>
  <p class="promo-note">메일을 보낼 때 제목의 [사장픽] 광고·제휴 입점 문의 는 그대로 두고, 업체명·취급 품목·연락처를 적어 주세요.</p>
</section>"""


def disclosure_block(compact=False):
    if compact:
        return f"""  <div class="disclosure">
    <span class="ico" aria-hidden="true">i</span>
    <p><b>광고 고지</b> — {DISCLOSURE}</p>
  </div>"""
    return f"""  <div class="disclosure">
    <span class="ico" aria-hidden="true">i</span>
    <p><b>이 게시물은 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받을 수 있습니다.</b><br>제품 선정과 평가 기준은 판매 수수료와 무관하게 작성했습니다. 가격·재고는 시점에 따라 달라질 수 있습니다.</p>
  </div>"""


def render_table(t):
    head_cells = "".join(f"<th scope=\"col\">{c}</th>" for c in t["head"])
    rows = []
    for row in t["rows"]:
        cells = "".join(f"<td>{c}</td>" for c in row)
        rows.append(f"<tr>{cells}</tr>")
    caption = f"<caption>{t['caption']}</caption>" if t.get("caption") else ""
    return (f'<div class="table-wrap"><table>{caption}'
            f'<thead><tr>{head_cells}</tr></thead><tbody>{"".join(rows)}</tbody></table></div>'
            f'<p class="table-hint">표는 좌우로 넘겨서 볼 수 있습니다.</p>')


def render_blocks(blocks):
    out = []
    for kind, body in blocks:
        if kind == "p":
            out.append(f"<p>{body}</p>")
        elif kind == "ul":
            items = "".join(f"<li>{i}</li>" for i in body)
            out.append(f"<ul>{items}</ul>")
        elif kind == "ol":
            items = "".join(f"<li>{i}</li>" for i in body)
            out.append(f"<ol>{items}</ol>")
        elif kind == "note":
            out.append(f'<div class="callout">{body}</div>')
        elif kind == "table":
            out.append(render_table(body))
        elif kind == "checklist":
            items = "".join(f"<li>{i}</li>" for i in body["items"])
            out.append(f'<div class="checklist"><h3>{body["title"]}</h3><ul>{items}</ul></div>')
        else:
            raise ValueError(f"unknown block: {kind}")
    return "\n".join(out)


def render_cta(slug, root):
    cfg = LINKS["guides"][slug]
    items = []
    for item in cfg["items"]:
        items.append(
            f'<a class="cta-btn" href="{a(cta_href(item))}" target="_blank" '
            f'rel="sponsored noopener noreferrer">'
            f'<span class="txt"><b>{escape(item["label"])}</b>'
            f'<span>{escape(item["note"])}</span></span>'
            f'<span class="arrow" aria-hidden="true">→</span>'
            f'<span class="sr-only">(새 창에서 쿠팡 열림)</span></a>'
        )
    return f"""<section class="cta" id="prices" aria-labelledby="cta-heading">
  <p class="cta-kicker">Coupang Partners</p>
  <h2 id="cta-heading">{escape(cfg["heading"])}</h2>
  <p>아래 링크는 쿠팡 파트너스 링크입니다. 판매가·재고·배송 조건은 링크를 연 시점의 쿠팡 화면이 기준입니다.</p>
  <div class="cta-list">
    {"".join(items)}
  </div>
  <p class="cta-note">{DISCLOSURE}</p>
</section>"""


def render_faq(faq):
    rows = []
    for q, ans in faq:
        rows.append(
            f'<details><summary>{escape(q)}</summary><p>{ans}</p></details>'
        )
    return ('<section class="faq" aria-labelledby="faq-heading">'
            '<h2 id="faq-heading">자주 묻는 질문</h2>'
            + "".join(rows) + "</section>")


def render_related(guide, root):
    cards = []
    for slug in guide["related"]:
        g = BY_SLUG[slug]
        cards.append(f'<a href="{root}guides/{g["slug"]}.html">{escape(g["cat"])}'
                     f'<span>{escape(g["h1"])}</span></a>')
    return f"""<section class="related" aria-labelledby="related-heading">
  <h2 id="related-heading">함께 보면 좋은 가이드</h2>
  <div class="related-grid">{"".join(cards)}</div>
</section>"""


# ------------------------------------------------------------------ pages
def build_article(guide, root="../"):
    slug = guide["slug"]
    url = rel(f"guides/{slug}.html")
    title = f'{guide["title"]} | {SITE_NAME}'
    img_file, img_alt = GUIDE_IMAGES.get(slug, (None, ""))
    img_url = f"{BASE_URL}/assets/img/{img_file}" if img_file else None
    ld_article = {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": guide["h1"],
        "description": guide["meta_desc"],
        "inLanguage": "ko-KR",
        "datePublished": TODAY,
        "dateModified": TODAY,
        "mainEntityOfPage": {"@type": "WebPage", "@id": url},
        "image": [img_url] if img_url else [],        "author": {"@type": "Organization", "name": f"{SITE_NAME} 편집팀"},
        "publisher": {"@type": "Organization", "name": SITE_NAME},
        "about": guide["cat"],
    }
    ld_crumb = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "홈", "item": rel("")},
            {"@type": "ListItem", "position": 2, "name": guide["cat"],
             "item": rel(f"#{guide['cat_key']}")},
            {"@type": "ListItem", "position": 3, "name": guide["h1"], "item": url},
        ],
    }
    ld_faq = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": q,
             "acceptedAnswer": {"@type": "Answer", "text": ans}}
            for q, ans in guide["faq"]
        ],
    }
    ld = [ld_article, ld_crumb, ld_faq]

    key_items = "".join(f"<li>{t}</li>" for t in guide["conclusion"])
    chunks = []
    for sec in guide["sections"]:
        chunks.append(f'<h2 id="{sec["id"]}">{escape(sec["h2"])}</h2>\n'
                      + render_blocks(sec["blocks"]))
    # 본문 중간에 전수창업 배너를 넣기 위해 섹션을 앞뒤로 나눈다.
    mid = max(1, len(chunks) // 2)
    prose_first = "\n        ".join(chunks[:mid])
    prose_second = "\n        ".join(chunks[mid:])
    cost_items = "".join(f"<li>{t}</li>" for t in guide["cost_tips"])
    figure_html = ""
    if img_file:
        figure_html = (
            f'<figure class="article-figure">\n'
            f'        <img src="{root}assets/img/{img_file}" alt="{a(img_alt)}" '
            f'width="{IMG_W}" height="{IMG_H}" fetchpriority="high" decoding="async">\n'
            f'        <figcaption>{IMG_CAPTION}</figcaption>\n'
            f'      </figure>')

    body = f"""{header(root)}
<main>
  <article class="article">
    <div class="wrap article-head">
      <nav class="crumbs" aria-label="위치">
        <a href="{root}index.html">홈</a><span class="sep">/</span>
        <a href="{root}index.html#guides">{escape(guide["cat"])}</a><span class="sep">/</span>
        <span>{escape(guide["h1"])}</span>
      </nav>
      <h1>{escape(guide["h1"])}</h1>
      <p class="sub">{escape(guide["sub"])}</p>
      <div class="article-meta">
        <span>{escape(guide["cat"])}</span>
        <span>읽는 시간 약 {guide["minutes"]}분</span>
        <span>업데이트 {TODAY}</span>
      </div>
{disclosure_block()}
      {figure_html}
      <div class="keybox">
        <h2>먼저 결론부터</h2>
        <ol>{key_items}</ol>
      </div>
    </div>

    <div class="wrap article-body">
      <div class="prose">
        {prose_first}
      </div>

      {banner_franchise(inline=True)}

      <div class="prose prose-continued">
        {prose_second}
      </div>

      <section class="costs" aria-labelledby="cost-heading">
        <h2 id="cost-heading">{escape(guide["cost_title"])}</h2>
        <ul>{cost_items}</ul>
      </section>

      {banner_franchise(compact=True)}

      {render_cta(slug, root)}

      {render_faq(guide["faq"])}

      {render_related(guide, root)}

      {banner_partner()}
    </div>
  </article>
</main>
{footer(root)}
<script src="{root}assets/app.js?v={ASSET_VER}" defer></script>
</body>
</html>"""
    return head(title, guide["meta_desc"], url, root, "article", ld,
                image=img_file, image_alt=img_alt) + body


def build_index():
    root = ""
    url = rel("")
    title = f"{SITE_NAME} — 식당·자영업 장비·비품·식자재 실전 비교 가이드"
    desc = ("돈카츠집 주방에서 쓰는 기준으로 정리한 식당·자영업 장비·비품과 식자재 비교 가이드. "
            "테이블 냉장고, 튀김기, 포장 용기, 포스·감열지, 위생 비품, 공기청정기·CCTV에 "
            "한식·일식·중식·양식 식자재까지 용량·단가·유지비로 비교합니다.")

    primary_chips = "".join(
        f'<button class="chip" type="button" data-filter="{key}" '
        f'aria-pressed="{"true" if key == "all" else "false"}">{label}</button>'
        for key, label in PRIMARY_CATS
    )
    group_chips = []
    for gkey, glabel, cats in CAT_GROUPS:
        group_chips.append(f'<span class="chip-label" data-group="{gkey}">{glabel}</span>')
        for key, label in cats:
            group_chips.append(
                f'<button class="chip chip-sub" type="button" data-filter="{key}" '
                f'data-group="{gkey}" aria-pressed="false">{label}</button>')
    subchips = "".join(group_chips)

    cards = []
    for g in GUIDES:
        img_file, img_alt = GUIDE_IMAGES.get(g["slug"], (None, ""))
        cards.append(f"""      <article class="card" data-cats="{guide_group(g)} {g["cat_key"]}">
        {f'<a class="card-thumb" href="guides/{g["slug"]}.html" tabindex="-1" aria-label="{a(g["h1"])} 가이드 열기"><img src="assets/img/{img_file}" alt="" width="{IMG_W}" height="{IMG_H}" loading="lazy" decoding="async"></a>' if img_file else ''}
        <div class="card-top"><span class="tag">{escape(g["cat"])}</span><span>약 {g["minutes"]}분</span></div>
        <h3><a href="guides/{g["slug"]}.html">{escape(g["h1"])}</a></h3>
        <p>{escape(g["summary"])}</p>
        <div class="card-foot"><span>{escape(g["sub"])}</span><span class="go">읽기</span></div>
      </article>""")
    cards_html = "\n".join(cards)

    quick_rows = "".join(
        f'<tr><td><a href="guides/{g["slug"]}.html">{escape(g["cat"])}</a></td>'
        f'<td>{QUICK[g["slug"]][0]}</td><td>{QUICK[g["slug"]][1]}</td></tr>'
        for g in GUIDES
    )

    ld = [
        {
            "@context": "https://schema.org",
            "@type": "WebSite",
            "name": SITE_NAME,
            "alternateName": "SajangPick",
            "url": rel(""),
            "description": desc,
            "inLanguage": "ko-KR",
        },
        {
            "@context": "https://schema.org",
            "@type": "ItemList",
            "itemListElement": [
                {"@type": "ListItem", "position": i + 1, "url": rel(f"guides/{g['slug']}.html"),
                 "name": g["h1"]}
                for i, g in enumerate(GUIDES)
            ],
        },
    ]

    body = f"""{header(root)}
<main>
  <section class="hero">
    <div class="wrap hero-grid">
      <div class="hero-copy">
        <p class="eyebrow">Restaurant &amp; Small Business Gear</p>
        <h1>식당 장비와 식자재, <strong>우리 매장 기준</strong>으로 비교합니다</h1>
        <p class="lede">주방에서 실제로 쓰는 기준으로 장비·비품과 식자재를 정리했습니다. 스펙표의 숫자보다 하루 주문량에 맞는 용량인지, 소모품과 식자재까지 넣은 월 비용이 얼마인지, 5년 뒤에도 부품이 있는지를 먼저 봅니다.</p>
        <div class="hero-actions">
          <a class="btn-primary" href="#guides">가이드 10편 보기</a>
          <a class="btn-ghost" href="#food">식자재부터 읽기</a>
        </div>
      </div>
      <figure class="hero-visual">
        <img src="assets/img/{HERO_IMAGE[0]}" alt="{a(HERO_IMAGE[1])}" width="{IMG_W}" height="{IMG_H}" fetchpriority="high" decoding="async">
      </figure>
      <div class="hero-stats">
        <div><b>10</b><span>실전 비교 가이드</span></div>
        <div><b>50+</b><span>스펙·단가 비교 항목</span></div>
        <div><b>100%</b><span>매장 운영 기준</span></div>
      </div>
    </div>
  </section>

  <section class="section">
    <div class="wrap">
      <div class="section-head">
        <p class="kicker">How we compare</p>
        <h2>값표가 아니라, 5년 뒤까지 계산합니다</h2>
        <p>장비는 사는 순간보다 쓰는 동안 돈이 나갑니다. 식자재도 마찬가지로 개봉 후 버리는 양까지가 원가입니다. 그래서 모든 가이드를 같은 세 가지 기준으로 정리했습니다.</p>
      </div>
      <div class="principles">
        <div class="principle">
          <span class="num">1</span>
          <h3>매장 규모로 역산</h3>
          <p>하루 주문량과 피크 시간에서 필요 용량·화력을 계산합니다. 카탈로그의 최대치가 아니라 우리 매장의 평균과 피크가 기준입니다.</p>
        </div>
        <div class="principle">
          <span class="num">2</span>
          <h3>소모품까지 넣은 단가</h3>
          <p>본체 값만 보면 판단이 뒤집힙니다. 감열지, 기름, 필터, 용기, 식자재처럼 매달 나가는 돈을 3년치로 합쳐 비교합니다.</p>
        </div>
        <div class="principle">
          <span class="num">3</span>
          <h3>5년 뒤 부품</h3>
          <p>패킹·힌지·팬모터·필터를 단품으로 살 수 있는지 확인합니다. 부품이 없으면 고장이 곧 폐기입니다.</p>
        </div>
      </div>
    </div>
  </section>

  <section class="section" id="quick">
    <div class="wrap">
      <div class="section-head">
        <p class="kicker">At a glance</p>
        <h2>한눈에 보는 10개 선택 기준</h2>
        <p>시간이 없을 때는 이 표만 봐도 어디서 갈리는지 알 수 있습니다. 행을 누르면 해당 가이드로 이동합니다.</p>
      </div>
      <div class="table-wrap quick-table">
        <table>
          <caption>장비·비품·식자재별 결정 기준과 구매 전 확인 사항</caption>
          <thead><tr><th scope="col">장비·비품</th><th scope="col">이걸로 결정됩니다</th><th scope="col">사기 전 확인</th></tr></thead>
          <tbody>{quick_rows}</tbody>
        </table>
      </div>
      <p class="table-hint">표는 좌우로 넘겨서 볼 수 있습니다.</p>
    </div>
  </section>

  <section class="section" id="franchise">
    <div class="wrap">
      {banner_franchise()}
    </div>
  </section>

  <span id="food" class="anchor-target" aria-hidden="true"></span>
  <section class="section" id="guides">
    <div class="wrap">
      <div class="section-head">
        <p class="kicker">Guides</p>
        <h2>장비·비품·식자재 가이드 <b id="guide-count" style="color:var(--accent)">10</b>편</h2>
        <p>장비·비품 6편과 한식·일식·중식·양식 식자재 4편입니다. 카테고리를 눌러 원하는 항목만 볼 수 있고, 각 가이드에는 비교표, 체크리스트, 유지비 팁이 함께 들어 있습니다.</p>
      </div>
      <div class="filters" role="group" aria-label="대분류 필터">
        {primary_chips}
      </div>
      <div class="filters filters-sub" role="group" aria-label="세부 카테고리 필터">
        {subchips}
      </div>
      <div class="grid">
{cards_html}
      </div>
    </div>
  </section>

  <section class="section">
    <div class="wrap">
      <div class="section-head">
        <p class="kicker">Before you buy</p>
        <h2>구매 전에 가장 많이 하는 실수 3가지</h2>
      </div>
      <div class="mistakes">
        <div class="mistake">
          <p class="bad">실수 1</p>
          <h3>본체 값만 비교하고 유지비를 빼먹는다</h3>
          <p>영수증 프린터 10만 원 차이는 3년치 감열지 값에서 금방 뒤집힙니다. 튀김기도 기름값과 여과 습관이 총비용을 결정합니다.</p>
        </div>
        <div class="mistake">
          <p class="bad">실수 2</p>
          <h3>카탈로그 용량을 그대로 믿는다</h3>
          <p>총용량은 선반과 벽 두께를 포함한 값입니다. 실제로 넣을 수 있는 양은 10~20% 적고, 반입 경로를 안 재면 반품 운송비가 붙습니다.</p>
        </div>
        <div class="mistake">
          <p class="bad">실수 3</p>
          <h3>부품이 없는 기기를 산다</h3>
          <p>도어 패킹 하나, 필터 하나가 없어서 멀쩡한 기기를 버리는 경우가 많습니다. 구매 전에 단품 가격을 물어보면 답이 나옵니다.</p>
        </div>
      </div>
    </div>
  </section>

  <section class="section" id="partner">
    <div class="wrap">
      {banner_partner()}
    </div>
  </section>
</main>
{footer(root)}
<script src="assets/app.js?v={ASSET_VER}" defer></script>
</body>
</html>"""
    return head(title, desc, url, root, "website", ld,
                image=HERO_IMAGE[0], image_alt=HERO_IMAGE[1]) + body


def build_about():
    root = ""
    url = rel("about.html")
    title = f"운영 안내 | {SITE_NAME}"
    desc = ("사장픽의 편집 기준과 광고·제휴 고지, 개인정보 처리 방침을 안내합니다. "
            "쿠팡 파트너스 수수료는 콘텐츠의 제품 선정과 평가에 영향을 주지 않습니다.")
    body = f"""{header(root)}
<main>
  <div class="wrap">
    <div class="page">
      <h1>운영 안내</h1>
      <p>사장픽은 식당과 자영업 매장에서 쓰는 장비·비품을 비교하는 정보 사이트입니다. 매장을 운영하며 부딪힌 선택 기준을 중심으로, 구매 전에 확인해야 할 것을 정리합니다.</p>

      <h2>편집 기준</h2>
      <ul>
        <li>매장 규모와 주문량에서 필요한 용량·성능을 역산해 제시합니다.</li>
        <li>본체 가격뿐 아니라 소모품·유지비를 포함한 비용을 함께 계산합니다.</li>
        <li>부품 수급과 AS 가능성을 구매 판단의 기준으로 포함합니다.</li>
        <li>제도·기준은 공공기관 공지와 판매처 표기를 근거로 하며, 개정 시 반영합니다.</li>
        <li>확인되지 않은 수치는 추정임을 밝히고, 단정하지 않습니다.</li>
      </ul>

      <h2>광고·제휴 고지</h2>
      <p>이 사이트의 일부 링크는 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받을 수 있습니다. 링크를 통해 구매하셔도 구매 가격은 동일합니다.</p>
      <p>수수료는 어떤 제품을 다루고 어떻게 평가하는지에 영향을 주지 않습니다. 제품을 소개하지 않는 편이 더 정확한 경우에는 소개하지 않습니다.</p>

      <h2>광고·제휴 입점 문의</h2>
      <p>주방설비, 식자재 도매, 포스·키오스크, 세무·노무처럼 자영업·식당 사장님께 필요한 업체의 광고·제휴 입점 문의는 <a href="mailto:shootjh@gmail.com?subject=%5B%EC%82%AC%EC%9E%A5%ED%94%BD%5D%20%EA%B4%91%EA%B3%A0%C2%B7%EC%A0%9C%ED%9C%B4%20%EC%9E%85%EC%A0%90%20%EB%AC%B8%EC%9D%98">shootjh@gmail.com</a> 으로 받습니다. 메일 제목에 [사장픽] 광고·제휴 입점 문의 를 적고, 업체명·취급 품목·연락처를 함께 보내 주세요.</p>
      <p>전수창업 상담은 사이트 운영자가 운영하는 수제 돈카츠 매장 돈 프리미어(<a href="https://www.donpremier.com/" target="_blank" rel="noopener">donpremier.com</a>)에서 010-6297-6231, 매일 10:00~21:00에 받습니다. 이 안내는 쿠팡 파트너스 수수료와 무관한 자체 홍보입니다.</p>

      <h2>가격과 사양</h2>
      <p>가격, 재고, 사양, 배송 조건은 판매처와 시점에 따라 달라집니다. 본문에 적은 예산 범위는 작성 시점의 일반적인 시세를 바탕으로 한 어림값이며, 실제 결제 금액은 링크를 연 판매 페이지가 기준입니다.</p>

      <h2>개인정보</h2>
      <p>이 사이트는 회원가입, 댓글, 문의 폼을 운영하지 않으며 방문자의 개인정보를 직접 수집·저장하지 않습니다. 광고·제휴 문의는 이메일로만 받고, 받은 메일 주소와 내용은 답변 목적으로만 사용합니다. 쿠팡 파트너스 링크를 통해 이동한 뒤의 쿠키와 개인정보 처리에는 쿠팡의 정책이 적용됩니다. 호스팅 사업자(GitHub Pages)가 접속 기록을 처리할 수 있습니다.</p>

      <h2>면책</h2>
      <p>본 사이트의 내용은 정보 제공을 목적으로 하며, 특정 제품의 구매를 권유하거나 성능을 보증하지 않습니다. 제품 사용 중 발생한 문제는 판매처의 보증 조건과 제조사의 안내를 따릅니다. 안전·위생 관련 제도는 관할 기관의 최신 공지를 함께 확인하세요.</p>

      <div class="box">
        <strong>사이트 운영</strong><br>
        사장픽은 정적 사이트로 운영되며, 호스팅은 GitHub Pages를 사용합니다. 광고·제휴 입점과 내용 정정 문의는 shootjh@gmail.com 으로 받습니다.
      </div>
    </div>
  </div>
</main>
{footer(root)}
</body>
</html>"""
    return head(title, desc, url, root, "website", None) + body


def build_404():
    root = "/"
    return f"""<!doctype html>
<html lang="ko"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>페이지를 찾을 수 없습니다 | {SITE_NAME}</title>
<meta name="robots" content="noindex">
<link rel="stylesheet" href="{root}assets/style.css">
</head><body>
{header(root)}
<main><div class="wrap"><div class="page">
  <h1>페이지를 찾을 수 없습니다</h1>
  <p>주소가 바뀌었거나 없는 페이지입니다. 아래에서 가이드를 다시 골라 주세요.</p>
  <p><a class="btn-primary" style="margin-top:20px;background:#e8590c;color:#fff" href="{root}index.html">홈으로</a></p>
</div></div></main>
{footer(root)}
</body></html>"""


def build_sitemap():
    urls = [("", "1.0"), ("about.html", "0.5")] + [(f"guides/{g['slug']}.html", "0.9") for g in GUIDES]
    items = "".join(
        f"  <url><loc>{a(rel(path))}</loc><lastmod>{TODAY}</lastmod>"
        f"<changefreq>{'yearly' if path == 'about.html' else 'weekly'}</changefreq>"
        f"<priority>{p}</priority></url>\n"
        for path, p in urls
    )
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            + items + "</urlset>\n")


FAVICON = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
<rect width="64" height="64" rx="14" fill="#14293f"/>
<path d="M20 18v12a6 6 0 0 0 6 6v10" fill="none" stroke="#ff8a4c" stroke-width="4" stroke-linecap="round"/>
<path d="M17 18v8M23 18v8" fill="none" stroke="#ff8a4c" stroke-width="3" stroke-linecap="round"/>
<path d="M43 18c-3 4-3 10 0 13v15" fill="none" stroke="#ffffff" stroke-width="4" stroke-linecap="round"/>
</svg>
"""


def main():
    if DOCS.exists():
        shutil.rmtree(DOCS)
    (DOCS / "assets").mkdir(parents=True)
    (DOCS / "guides").mkdir()

    for name in ("style.css", "app.js"):
        shutil.copy2(ASSETS_SRC / name, DOCS / "assets" / name)
    (DOCS / "assets" / "favicon.svg").write_text(FAVICON, encoding="utf-8")

    img_src = ASSETS_SRC / "img"
    img_dst = DOCS / "assets" / "img"
    img_dst.mkdir()
    for f in sorted(img_src.glob("*.jpg")):
        shutil.copy2(f, img_dst / f.name)

    (DOCS / "index.html").write_text(build_index(), encoding="utf-8")
    (DOCS / "about.html").write_text(build_about(), encoding="utf-8")
    (DOCS / "404.html").write_text(build_404(), encoding="utf-8")
    for g in GUIDES:
        (DOCS / "guides" / f"{g['slug']}.html").write_text(build_article(g), encoding="utf-8")

    (DOCS / "sitemap.xml").write_text(build_sitemap(), encoding="utf-8")
    (DOCS / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\n\nSitemap: {BASE_URL}/sitemap.xml\n", encoding="utf-8")
    (DOCS / ".nojekyll").write_text("", encoding="utf-8")
    (DOCS / "CNAME").write_text(SITE_HOST + "\n", encoding="utf-8")

    total = len(GUIDES)
    print(f"built {total} guides + index/about/404 + sitemap/robots -> {DOCS}")


if __name__ == "__main__":
    main()
