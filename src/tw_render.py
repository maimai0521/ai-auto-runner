"""台灣版介紹圖（日文）：沿用日本版的版面，換成台灣超商的配色與日文文字。"""

from __future__ import annotations

import datetime
import html
import os
import pathlib

from render import THEMES, card_html, page_html, render_html
from tw_pick import TwCard

TW_THEMES = {
    "7-ELEVEN": {**THEMES["セブン-イレブン"], "key": "seven", "title": "台湾 7-ELEVEN",
                 "source": "台湾セブン-イレブン公式サイト"},
    "全家": {**THEMES["ファミリーマート"], "key": "famima", "title": "台湾 FamilyMart（全家）",
             "short": "全家", "source": "台湾ファミリーマート（全家）公式サイト"},
}

BRAND = os.environ.get("TW_BRAND_NAME", "隣旅｜台湾コンビニ新商品レポート")
WEEKDAY_JA = "月火水木金土日"


def _meta(c: TwCard) -> str:
    if c.release and c.is_new:  # 舊商品（例如常駐的茶飲）不顯示很久以前的上市日
        d = datetime.date.fromisoformat(c.release)
        return f"{d.month}/{d.day} 発売"
    return "新商品" if c.is_new else "定番商品"


def _card(c: TwCard) -> str:
    return card_html(c.tag_ja, c.image_url, c.name_zh, c.name_ja, c.desc_ja,
                     f"NT${c.price_twd:,}", "(税込)", _meta(c))


def build_html(store: str, cards: list[TwCard], today: datetime.date) -> str:
    t = TW_THEMES[store]
    return page_html(
        t, "".join(_card(c) for c in cards), lang="ja", h2=t["title"], h1="今週の注目グルメ",
        ribbon=f"📅 {today.month}月{today.day}日({WEEKDAY_JA[today.weekday()]}) 時点 <em>台湾で発売中</em>",
        badge_top="日本人向け", badge=f"厳選<i>{len(cards)}</i>品", brand=BRAND,
        line1_font="TC", line2_font="JP",
        note=f"出典：{html.escape(t['source'])}<br>※価格は台湾ドル（税込）。※店舗により取り扱いがない場合があります。",
    )


def render_images(groups: dict[str, list[TwCard]], today: datetime.date, out_dir: pathlib.Path):
    return render_html({TW_THEMES[s]["key"]: build_html(s, cs, today) for s, cs in groups.items()}, out_dir)
