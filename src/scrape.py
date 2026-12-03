"""從三大超商官網抓取「下週新商品」頁面，轉成給 AI 閱讀的純文字。"""

from __future__ import annotations

import html
import re
import time
from dataclasses import dataclass
from urllib.parse import urljoin

import requests

UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/130.0 Safari/537.36"
)
SESSION = requests.Session()
SESSION.headers.update({"User-Agent": UA, "Accept-Language": "ja,en;q=0.8"})

# 7-Eleven 以關東地區頁面為準（品項最齊全）
SEJ_PAGES = "https://www.sej.co.jp/products/a/nextweek/area/kanto/{page}/l100/"
# FamilyMart 每週五傍晚公開下週新品
FAMIMA_NEXTWEEK = "https://www.family.co.jp/goods/newgoods/nextweek.html"
# Lawson 依發售日分頁，從新品首頁找出所有一覽頁
LAWSON_NEW = "https://www.lawson.co.jp/recommend/new/"

SKIP_IMG = re.compile(r"(\.svg|\.gif|icon|logo|btn_|img_thumb_|/common/|banner)", re.I)


@dataclass
class Page:
    store: str
    url: str
    text: str
    image_urls: set[str]


def _get(url: str) -> str:
    time.sleep(1.5)  # 對官網溫和一點
    r = SESSION.get(url, timeout=30)
    r.raise_for_status()
    r.encoding = r.apparent_encoding or "utf-8"
    return r.text


def html_to_text(raw: str, base_url: str) -> tuple[str, set[str]]:
    """去掉標籤，把圖片位置保留成 [IMG:網址]，讓 AI 能把圖片和商品對應起來。"""
    raw = re.sub(r"<(script|style|noscript|header|footer|nav)\b.*?</\1>", " ", raw, flags=re.S | re.I)
    images: set[str] = set()

    def img(m: re.Match) -> str:
        src = re.search(r'(?:data-original|data-src|src)="([^"]+)"', m.group(0))
        if not src or SKIP_IMG.search(src.group(1)):
            return " "
        url = urljoin(base_url, html.unescape(src.group(1)))
        images.add(url)
        return f" [IMG:{url}] "

    raw = re.sub(r"<img\b[^>]*>", img, raw, flags=re.I)
    text = html.unescape(re.sub(r"<[^>]+>", " ", raw))
    return re.sub(r"\s+", " ", text).strip(), images


def _page(store: str, url: str) -> Page:
    text, images = html_to_text(_get(url), url)
    return Page(store, url, text, images)


def scrape_seven() -> list[Page]:
    pages = []
    for n in range(1, 6):
        p = _page("セブン-イレブン", SEJ_PAGES.format(page=n))
        if "円" not in p.text:
            break
        pages.append(p)
        m = re.search(r"(\d+)件中 \d+-(\d+)件表示", p.text)
        if m and int(m.group(2)) >= int(m.group(1)):
            break
    return pages


def scrape_famima() -> list[Page]:
    return [_page("ファミリーマート", FAMIMA_NEXTWEEK)]


def scrape_lawson() -> list[Page]:
    top = _get(LAWSON_NEW)
    refresh = re.search(r'URL=([^"]+)"', top)
    first = urljoin(LAWSON_NEW, refresh.group(1)) if refresh else LAWSON_NEW
    first_html = _get(first)
    links = {first}
    for href in re.findall(r'href="(/recommend/new/list/[^"]+\.html)"', first_html):
        links.add(urljoin(LAWSON_NEW, href))
    return [_page("ローソン", u) for u in sorted(links)]


def scrape_all() -> list[Page]:
    pages: list[Page] = []
    for name, fn in [("7-Eleven", scrape_seven), ("FamilyMart", scrape_famima), ("Lawson", scrape_lawson)]:
        try:
            got = fn()
            print(f"[scrape] {name}: {len(got)} 頁, {sum(len(p.text) for p in got)} 字")
            pages.extend(got)
        except requests.RequestException as e:
            print(f"[scrape] {name} 取得失敗：{e}")
    return pages
