"""每週執行：爬官網 → AI 挑 8 個新品 → 檢查 → 發到 Threads。

環境變數：
  CLAUDE_CODE_OAUTH_TOKEN  Claude 訂閱權杖（`claude setup-token` 產生）
  THREADS_ACCESS_TOKEN   Threads 長效存取權杖
  DRY_RUN=true           只產生草稿、不發文（預設 false）
  USE_IMAGES=true        主貼文附上官網商品圖（輪播），預設 false
"""

from __future__ import annotations

import datetime
import json
import os
import pathlib
import sys

from pick import Selection, pick_products, validate
from scrape import scrape_all
from threads_api import MAX_CHARS, ThreadsClient, text_length

ROOT = pathlib.Path(__file__).resolve().parent.parent
REPORTS = ROOT / "reports"
NUM = ["1️⃣", "2️⃣", "3️⃣", "4️⃣", "5️⃣", "6️⃣", "7️⃣", "8️⃣"]
STORE_SHORT = {"セブン-イレブン": "7-11", "ファミリーマート": "全家", "ローソン": "LAWSON"}
JST = datetime.timezone(datetime.timedelta(hours=9))


def target_week(today: datetime.date) -> tuple[datetime.date, datetime.date]:
    """下週一 〜 下下週一（多留一天，涵蓋 FamilyMart「週二〜下週一」的區間）。"""
    start = today + datetime.timedelta(days=7 - today.weekday())
    return start, start + datetime.timedelta(days=7)


def _date_zh(iso: str) -> str:
    try:
        d = datetime.date.fromisoformat(iso)
    except ValueError:
        return iso
    return f"{d.month}/{d.day}（週{'一二三四五六日'[d.weekday()]}）"


def _clip(s: str, n: int) -> str:
    return s if len(s) <= n else s[: n - 1] + "…"


def build_posts(sel: Selection, start: datetime.date, end: datetime.date) -> list[str]:
    """第 1 則是總覽，接著每個商品一則回覆，最後一則註明資料來源。"""
    head = f"🇯🇵 日本三大超商 下週新品精選 8 選（{start:%m/%d}〜{end - datetime.timedelta(days=1):%m/%d}）\n\n{sel.intro_zh}\n\n"
    tail = f"\n\n👇 詳細介紹在下方串文\n#{sel.hashtag}"
    lines = [f"{NUM[i]}【{STORE_SHORT[p.store]}】{p.name_zh}" for i, p in enumerate(sel.picks)]
    main = head + "\n".join(lines) + tail
    limit = 40
    while text_length(main) > MAX_CHARS and limit > 10:
        limit -= 4
        main = head + "\n".join(_clip(l, limit) for l in lines) + tail

    posts = [main]
    for i, p in enumerate(sel.picks):
        posts.append(
            f"{NUM[i]} {p.store}｜{p.category}\n"
            f"{p.name_zh}\n（{p.name_ja}）\n\n"
            f"💴 {p.price_yen} 日圓（含稅）\n"
            f"📅 {_date_zh(p.release_date)} 起陸續開賣\n"
            f"📍 {_clip(p.regions, 80)}\n\n"
            f"{p.comment_zh}"
        )
    posts.append("※ 資料來源：各超商官網。實際販售依地區與店舖而異，可能提早售完，請以店舖為準。")
    for t in posts:
        assert text_length(t) <= MAX_CHARS, t
    return posts


def main() -> int:
    today = datetime.datetime.now(JST).date()
    start, end = target_week(today)
    dry_run = os.environ.get("DRY_RUN", "false").lower() == "true"
    use_images = os.environ.get("USE_IMAGES", "false").lower() == "true"
    print(f"目標週：{start} 〜 {end}（DRY_RUN={dry_run}, USE_IMAGES={use_images}）")

    # 先確認 Threads 權杖可用，避免跑完 AI 才發現無法發文
    if os.environ.get("THREADS_ACCESS_TOKEN"):
        print(f"Threads 帳號：@{ThreadsClient().whoami()}")
    else:
        print("⚠️ 沒有設定 THREADS_ACCESS_TOKEN（GitHub Secret 名稱是否正確？）", file=sys.stderr)
        if not dry_run:
            return 1

    pages = scrape_all()
    if not pages:
        print("三家官網都抓不到資料，停止。", file=sys.stderr)
        return 1

    sel = pick_products(pages, start, end)
    problems = validate(sel, pages, start, end)
    posts = build_posts(sel, start, end) if len(sel.picks) == 8 else []

    REPORTS.mkdir(exist_ok=True)
    stem = REPORTS / f"{start.isoformat()}"
    stem.with_suffix(".json").write_text(
        json.dumps(sel.model_dump(), ensure_ascii=False, indent=2), encoding="utf-8"
    )
    stem.with_suffix(".md").write_text(
        "\n\n---\n\n".join(posts) + ("\n\n## 檢查問題\n- " + "\n- ".join(problems) if problems else ""),
        encoding="utf-8",
    )
    print("\n\n----- 貼文草稿 -----\n\n" + "\n\n-----\n\n".join(posts))

    if problems:
        print("\n檢查未通過，不發文：\n- " + "\n- ".join(problems), file=sys.stderr)
        return 1
    if dry_run:
        print("\nDRY_RUN：只產生草稿，未發文。")
        return 0

    client = ThreadsClient()
    images = [p.image_url for p in sel.picks if p.image_url]
    if use_images and len(images) >= 2:
        parent = client.post_carousel(posts[0], images)
    else:
        parent = client.post_text(posts[0])
    print(f"已發佈主貼文 {parent}")
    prev = parent
    for t in posts[1:]:
        prev = client.post_text(t, reply_to=prev)
    print(f"已發佈 {len(posts) - 1} 則串文回覆。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
