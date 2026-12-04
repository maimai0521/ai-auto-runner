"""台灣超商新品 → 日文 Threads 貼文（每週執行，分兩階段，和日本版相同）：

  python src/tw_main.py prepare   爬台灣 7-11／全家 → AI 挑出日本人會喜歡的商品 → 檢查 → 做圖
  python src/tw_main.py post      用已上傳到 GitHub 的圖片，在 Threads 發一則日文輪播貼文

紀錄存在 reports/tw/日期.json，圖片在 images/tw/日期/。
實際發文後會留下 reports/tw/日期.posted，這些商品之後不會重複介紹（試跑不算）。
"""

from __future__ import annotations

import datetime
import json
import os
import pathlib
import sys

from main import _wait_public
from threads_api import MAX_CHARS, ThreadsClient, text_length
from tw_pick import TwCard, TwReport, pick_products, validate
from tw_render import TW_THEMES, render_images
from tw_scrape import resolve_seven_image, scrape_all

ROOT = pathlib.Path(__file__).resolve().parent.parent
REPORTS = ROOT / "reports" / "tw"
IMAGES = ROOT / "images" / "tw"
JST = datetime.timezone(datetime.timedelta(hours=9))
STORE_LINE = {"7-ELEVEN": "🟢 セブン", "全家": "🔵 ファミマ"}


def today_jst() -> datetime.date:
    return datetime.datetime.now(JST).date()


def posted_before(exclude: str = "") -> set[str]:
    """之前實際發文過的商品（store|官網名稱），避免重複介紹。只算有 .posted 紀錄的（試跑不算）。"""
    done: set[str] = set()
    for f in REPORTS.glob("*.json"):
        if f.stem == exclude or not f.with_suffix(".posted").exists():
            continue
        rep = TwReport.model_validate_json(f.read_text(encoding="utf-8"))
        done |= {f"{c.store}|{c.name_zh}" for c in rep.cards}
    return done


def build_post_text(rep: TwReport) -> str:
    groups = rep.by_store()
    d = datetime.date.fromisoformat(rep.date)
    head = f"🇹🇼 台湾コンビニ 今週の注目グルメ（{d.month}/{d.day}）\n\n{rep.intro_ja}\n\n"
    see = "👉 スワイプして各コンビニのおすすめをチェック" if len(groups) > 1 else "👉 画像でおすすめをチェック"
    tail = f"\n\n{see}\n#{rep.hashtag}"
    for n in (3, 2, 1):
        lines = [f"{STORE_LINE[s]}：{'、'.join(c.name_ja for c in cs[:n])}…" for s, cs in groups.items()]
        text = head + "\n".join(lines) + tail
        if text_length(text) <= MAX_CHARS:
            return text
    return (head + tail)[:MAX_CHARS]


def prepare() -> int:
    today = today_jst()
    print(f"日期：{today}")
    if os.environ.get("THREADS_ACCESS_TOKEN"):
        print(f"Threads 帳號：@{ThreadsClient().whoami()}")
    else:
        print("⚠️ 沒有設定 THREADS_ACCESS_TOKEN（GitHub Secret 名稱是否正確？）", file=sys.stderr)

    items = scrape_all(today)
    if not items:
        print("兩家官網都抓不到資料，停止。", file=sys.stderr)
        return 1

    posted = posted_before(exclude=today.isoformat())
    sel = pick_products(items, today.isoformat(), posted)
    problems, matched = validate(sel, items, posted)

    cards = []
    for p, item in matched:
        image = resolve_seven_image(item) if item.store == "7-ELEVEN" else item.image_url
        if not image:
            print(f"[prepare] 找不到「{item.name}」的官網圖片，改用空白")
        cards.append(TwCard(
            store=item.store, category=p.category, tag_ja=p.tag_ja, name_ja=p.name_ja, desc_ja=p.desc_ja,
            name_zh=item.name, price_twd=item.price, is_new=item.is_new, release=item.release, image_url=image,
        ))
    rep = TwReport(date=today.isoformat(), intro_ja=sel.intro_ja, hashtag=sel.hashtag.lstrip("#"), cards=cards)

    REPORTS.mkdir(parents=True, exist_ok=True)
    stem = REPORTS / today.isoformat()
    text = build_post_text(rep) if cards else ""
    stem.with_suffix(".md").write_text(
        text + ("\n\n## 檢查問題\n- " + "\n- ".join(problems) if problems else ""), encoding="utf-8"
    )
    print("\n----- 貼文草稿 -----\n" + text)
    if problems:
        # 檢查沒過就不存 json，避免這些商品被當成「已介紹過」
        print("\n檢查未通過，不做圖也不發文：\n- " + "\n- ".join(problems), file=sys.stderr)
        return 1
    stem.with_suffix(".json").write_text(json.dumps(rep.model_dump(), ensure_ascii=False, indent=2), encoding="utf-8")
    render_images(rep.by_store(), today, IMAGES / today.isoformat())
    return 0


def post() -> int:
    today = today_jst()
    rep = TwReport.model_validate_json((REPORTS / f"{today.isoformat()}.json").read_text(encoding="utf-8"))
    groups = rep.by_store()
    repo = os.environ.get("GITHUB_REPOSITORY", "maimai0521/ai-auto-runner")
    urls = [
        f"https://raw.githubusercontent.com/{repo}/main/images/tw/{today.isoformat()}/{TW_THEMES[s]['key']}.jpg"
        for s in groups
    ]
    for u in urls:
        _wait_public(u)

    client = ThreadsClient()
    text = build_post_text(rep)
    parent = client.post_carousel(text, urls) if len(urls) >= 2 else client.post_image(text, urls[0])
    print(f"已發佈主貼文 {parent}（{len(urls)} 張圖）")
    client.post_text(
        "※出典：台湾セブン-イレブン、台湾ファミリーマート（全家）公式サイト。"
        "価格は台湾ドル（税込）です。店舗や時期により取り扱いがない場合があります。",
        reply_to=parent,
    )
    print("已發佈資料來源回覆。")
    # 記錄「已發文」，之後挑選時會排除這些商品
    (REPORTS / f"{today.isoformat()}.posted").write_text(parent, encoding="utf-8")
    return 0


if __name__ == "__main__":
    step = sys.argv[1] if len(sys.argv) > 1 else "prepare"
    sys.exit({"prepare": prepare, "post": post}[step]())
