"""把每家超商挑出的商品排成「下週新品速報」圖片（HTML 排版 → Chromium 截圖）。"""

from __future__ import annotations

import datetime
import html
import os
import pathlib

from pick import Pick

WEEKDAY = "一二三四五六日"

# 只用店名文字與代表色，不使用各超商的商標圖案
THEMES = {
    "セブン-イレブン": {
        "key": "seven", "title": "日本 7-ELEVEN", "short": "7-11", "source": "日本 7-ELEVEN 官方網站",
        "main": "#0B7A3E", "accent": "#E4002B", "sub": "#F37021",
        "bg": "linear-gradient(160deg,#FFF6EC 0%,#FFFFFF 45%,#EAF6EE 100%)",
        "stripes": "linear-gradient(90deg,#F37021 0 33%,#0B7A3E 33% 66%,#E4002B 66% 100%)",
    },
    "ファミリーマート": {
        "key": "famima", "title": "日本 FamilyMart", "short": "全家", "source": "日本 FamilyMart 官方網站",
        "main": "#0067B1", "accent": "#00953A", "sub": "#00953A",
        "bg": "linear-gradient(160deg,#EAF4FF 0%,#FFFFFF 45%,#E9F7EE 100%)",
        "stripes": "linear-gradient(90deg,#00953A 0 50%,#0067B1 50% 100%)",
    },
    "ローソン": {
        "key": "lawson", "title": "日本 LAWSON", "short": "LAWSON", "source": "日本 LAWSON 官方網站",
        "main": "#0B5FB0", "accent": "#C8215D", "sub": "#3AA0E0",
        "bg": "linear-gradient(160deg,#EAF5FF 0%,#FFFFFF 45%,#FFF0F5 100%)",
        "stripes": "linear-gradient(90deg,#3AA0E0 0 50%,#0B5FB0 50% 100%)",
    },
}

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36"
BRAND = os.environ.get("BRAND_NAME", "隣旅｜日本超商新品週報")


def price_label(price: str) -> str:
    try:
        return f"¥{int(float(price) + 0.5):,}"
    except ValueError:
        return f"¥{price}"


def date_label(iso: str) -> str:
    d = datetime.date.fromisoformat(iso)
    return f"{d.month}/{d.day}"


def card_html(tag: str, image_url: str, line1: str, line2: str, desc: str, price: str, price_note: str, meta: str) -> str:
    e = html.escape
    img = (
        f'<img src="{e(image_url)}" referrerpolicy="no-referrer">'
        if image_url else '<div class="noimg">NO IMAGE</div>'
    )
    return f"""
    <div class="card">
      <div class="tag">{e(tag)}</div>
      <div class="photo">{img}</div>
      <div class="ja">{e(line1)}</div>
      <div class="zh">{e(line2)}</div>
      <div class="desc">{e(desc)}</div>
      <div class="bottom">
        <div class="price">{e(price)}<small>{e(price_note)}</small></div>
        <div class="meta">{e(meta)}</div>
      </div>
    </div>"""


def _card(p: Pick) -> str:
    return card_html(p.tag_zh, p.image_url, p.name_ja, p.name_zh, p.desc_zh, price_label(p.price_yen), "(含稅)",
                     f"{date_label(p.release_date)} 起販售｜{p.region_zh}")


def page_html(t: dict, cards: str, *, lang: str, h2: str, h1: str, ribbon: str, badge_top: str, badge: str,
              brand: str, note: str, line1_font: str = "JP", line2_font: str = "TC") -> str:
    """共用版面。ribbon、badge、note 為已處理好的 HTML。"""
    e = html.escape
    f1 = f'"Noto Sans {line1_font}","Noto Sans CJK {line1_font}",sans-serif'
    f2 = f'"Noto Sans {line2_font}","Noto Sans CJK {line2_font}",sans-serif'
    base = "TC" if lang == "zh-Hant" else "JP"
    cols = 4
    return f"""<!DOCTYPE html><html lang="{lang}"><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+TC:wght@400;500;700;900&family=Noto+Sans+JP:wght@400;500;700;900&display=swap" rel="stylesheet">
<style>
*{{box-sizing:border-box;margin:0;padding:0}}
body{{width:1200px;font-family:"Noto Sans {base}","Noto Sans CJK {base}","Noto Sans TC","Noto Sans JP",sans-serif;
  background:{t['bg']};color:#222}}
.stripes{{height:14px;background:{t['stripes']}}}
header{{position:relative;padding:34px 48px 26px;display:flex;align-items:center;gap:28px}}
.store{{flex:none;width:150px;height:150px;border-radius:28px;background:#fff;border:6px solid {t['main']};
  display:flex;flex-direction:column;align-items:center;justify-content:center;box-shadow:0 6px 18px rgba(0,0,0,.12)}}
.store b{{font-size:{38 if len(t['short']) <= 4 else 30}px;font-weight:900;color:{t['main']};letter-spacing:1px}}
.store span{{margin-top:6px;font-size:18px;font-weight:700;color:{t['accent']}}}
.titles h2{{font-size:40px;font-weight:900;color:{t['main']}}}
.titles h1{{font-size:78px;font-weight:900;line-height:1.05;color:{t['accent']};
  text-shadow:3px 3px 0 #fff,5px 5px 0 rgba(0,0,0,.08)}}
.ribbon{{display:inline-block;margin-top:14px;padding:8px 28px;border-radius:40px;background:{t['main']};
  color:#fff;font-size:30px;font-weight:900}}
.ribbon em{{font-style:normal;color:#FFE45C}}
.badge{{position:absolute;right:44px;top:44px;width:200px;height:200px;border-radius:50%;
  background:{t['accent']};color:#fff;display:flex;flex-direction:column;align-items:center;justify-content:center;
  transform:rotate(-8deg);box-shadow:0 8px 20px rgba(0,0,0,.18);border:6px solid #fff}}
.badge div{{font-size:24px;font-weight:900}}
.badge strong{{font-size:{46 if lang == "zh-Hant" else 40}px;font-weight:900;line-height:1.1;white-space:nowrap}}
.badge strong i{{font-style:normal;font-size:{64 if lang == "zh-Hant" else 58}px;color:#FFE45C}}
.grid{{display:grid;grid-template-columns:repeat({cols},1fr);gap:18px;padding:6px 32px 28px}}
.card{{position:relative;background:#fff;border-radius:22px;padding:14px 14px 16px;
  box-shadow:0 4px 14px rgba(0,0,0,.09);display:flex;flex-direction:column}}
.tag{{position:absolute;top:-6px;left:-6px;z-index:2;background:{t['accent']};color:#fff;font-weight:900;
  font-size:19px;padding:6px 14px;border-radius:18px 18px 18px 4px;transform:rotate(-6deg);
  box-shadow:0 3px 8px rgba(0,0,0,.2)}}
.card:nth-child(even) .tag{{background:{t['main']}}}
.photo{{height:220px;border-radius:14px;background:#fff;display:flex;align-items:center;justify-content:center;overflow:hidden}}
.photo img{{max-width:100%;max-height:100%;object-fit:contain}}
.noimg{{color:#bbb;font-weight:700}}
.ja{{margin-top:12px;font-family:{f1};font-size:15px;font-weight:700;color:{t['accent']};
  line-height:1.3;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}}
.zh{{margin-top:6px;font-family:{f2};font-size:23px;font-weight:900;line-height:1.25;display:-webkit-box;-webkit-line-clamp:2;
  -webkit-box-orient:vertical;overflow:hidden}}
.desc{{margin-top:6px;font-size:16px;color:#555;line-height:1.45;flex:1;display:-webkit-box;-webkit-line-clamp:3;
  -webkit-box-orient:vertical;overflow:hidden}}
.bottom{{margin-top:10px;text-align:center}}
.price{{display:inline-block;background:{t['accent']};color:#fff;font-size:30px;font-weight:900;
  padding:2px 22px 4px;border-radius:30px}}
.price small{{font-size:16px;margin-left:4px}}
.meta{{margin-top:8px;font-size:16px;color:#444;font-weight:500}}
footer{{background:{t['main']};color:#fff;padding:20px 40px;display:flex;align-items:center;justify-content:space-between}}
footer .brand{{font-size:30px;font-weight:900}}
footer .note{{font-size:16px;text-align:right;line-height:1.6;opacity:.95}}
</style></head><body>
<div class="stripes"></div>
<header>
  <div class="store"><b>{e(t['short'])}</b><span>CONVENIENCE</span></div>
  <div class="titles">
    <h2>{e(h2)}</h2>
    <h1>{e(h1)}</h1>
    <div class="ribbon">{ribbon}</div>
  </div>
  <div class="badge"><div>{e(badge_top)}</div><strong>{badge}</strong></div>
</header>
<main class="grid">{cards}</main>
<footer>
  <div class="brand">📍 {e(brand)}</div>
  <div class="note">{note}</div>
</footer>
</body></html>"""


def build_html(store: str, picks: list[Pick]) -> str:
    t = THEMES[store]
    first = min(datetime.date.fromisoformat(p.release_date) for p in picks)
    return page_html(
        t, "".join(_card(p) for p in picks), lang="zh-Hant", h2=t["title"], h1="下週新品速報",
        ribbon=f"📅 {first.month}月{first.day}日(週{WEEKDAY[first.weekday()]}) 起 <em>陸續上市</em>",
        badge_top="必吃話題新品", badge=f"精選<i>{len(picks)}</i>款", brand=BRAND,
        note=f"資料來源：{html.escape(t['source'])}<br>※價格為含稅價格。※實際販售商品、價格及上市時間可能因地區而異。",
    )


def _inline_images(doc: str) -> str:
    """先用 Python 下載商品圖、直接嵌入 HTML（有些官網會擋瀏覽器直接讀取圖片）。失敗就維持原網址。"""
    import base64
    import re

    import requests

    def repl(m: re.Match) -> str:
        url = html.unescape(m.group(1))
        try:
            r = requests.get(url, headers={"User-Agent": UA, "Referer": url}, timeout=30)
            ctype = r.headers.get("content-type", "")
            if r.ok and ctype.startswith("image/"):
                return f'<img src="data:{ctype.split(";")[0]};base64,{base64.b64encode(r.content).decode()}"'
            print(f"[render] 圖片下載失敗 {r.status_code} {ctype}：{url}")
        except requests.RequestException as e:
            print(f"[render] 圖片下載失敗：{url} {e}")
        return m.group(0)

    return re.sub(r'<img src="(https?://[^"]+)"', repl, doc)


def render_html(pages: dict[str, str], out_dir: pathlib.Path) -> dict[str, pathlib.Path]:
    """{檔名(不含副檔名): HTML} → 每個輸出一張 JPEG。"""
    from playwright.sync_api import sync_playwright

    out_dir.mkdir(parents=True, exist_ok=True)
    results: dict[str, pathlib.Path] = {}
    launch = {"executable_path": os.environ["CHROMIUM_PATH"]} if os.environ.get("CHROMIUM_PATH") else {}
    with sync_playwright() as pw:
        browser = pw.chromium.launch(**launch)
        # 有些官網會擋「HeadlessChrome」，改用一般瀏覽器的 User-Agent 讀取商品圖
        page = browser.new_page(viewport={"width": 1200, "height": 800}, device_scale_factor=1, user_agent=UA)
        for key, doc in pages.items():
            page.set_content(_inline_images(doc), wait_until="networkidle", timeout=60000)
            page.evaluate("document.fonts.ready")
            path = out_dir / f"{key}.jpg"
            page.screenshot(path=str(path), full_page=True, type="jpeg", quality=90)
            results[key] = path
            print(f"[render] {key} → {path}")
        browser.close()
    return results


def render_images(groups: dict[str, list[Pick]], out_dir: pathlib.Path) -> dict[str, pathlib.Path]:
    """每家超商輸出一張 JPEG，回傳 {檔名: 檔案路徑}。"""
    return render_html({THEMES[s]["key"]: build_html(s, picks) for s, picks in groups.items()}, out_dir)
