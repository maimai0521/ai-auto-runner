"""每週執行，分成兩個階段：

  python src/main.py prepare   爬官網 → AI 每家挑 8 個 → 檢查 → 做圖 → 存到 images/ 與 reports/
  python src/main.py post      用已上傳到 GitHub 的圖片，在 Threads 發一則輪播貼文

（中間由 GitHub Actions 把圖片推上公開儲存庫，Threads 才讀得到圖片網址）

環境變數：
  CLAUDE_CODE_OAUTH_TOKEN  Claude 訂閱權杖（`claude setup-token` 產生）
  THREADS_ACCESS_TOKEN     Threads 長效存取權杖
  GITHUB_REPOSITORY        例如 maimai0521/ai-auto-runner（GitHub Actions 會自動提供）
"""

from __future__ import annotations

import datetime
import json
import os
import pathlib
import re
import sys
import time

import requests

from pick import HASHTAG_ZH, Selection, pick_products, validate
from render import THEMES, render_images
from scrape import scrape_all
from threads_api import MAX_CHARS, ThreadsClient, text_length

ROOT = pathlib.Path(__file__).resolve().parent.parent
REPORTS = ROOT / "reports"
IMAGES = ROOT / "images"
JST = datetime.timezone(datetime.timedelta(hours=9))
STORE_ORDER = ["セブン-イレブン", "ファミリーマート", "ローソン"]
STORE_LINE = {"セブン-イレブン": "🟢 7-11", "ファミリーマート": "🔵 全家", "ローソン": "🔴 LAWSON"}


def target_week(today: datetime.date) -> tuple[datetime.date, datetime.date]:
    """下週一 〜 下下週一（多留一天，涵蓋 FamilyMart「週二〜下週一」的區間）。"""
    start = today + datetime.timedelta(days=7 - today.weekday())
    return start, start + datetime.timedelta(days=7)


def ordered_groups(sel: Selection) -> dict:
    groups = sel.by_store()
    return {s: groups[s] for s in STORE_ORDER if s in groups}


def build_post_text(sel: Selection, start: datetime.date, end: datetime.date) -> str:
    groups = ordered_groups(sel)
    # 第一句放 AI 寫的鉤子（系統會預測讀者會不會停下來看），標題放第二行
    head = (
        f"{sel.intro_zh}\n\n"
        f"🇯🇵 日本超商 下週新品速報（{start:%m/%d}〜{end - datetime.timedelta(days=1):%m/%d}）\n"
    )
    see = "👉 往左滑看各家精選新品圖" if len(groups) > 1 else "👉 看圖了解精選新品"
    ask = f"\n\n💬 {sel.question_zh.strip()}" if sel.question_zh.strip() else ""
    tail = f"\n\n{see}{ask}\n#{HASHTAG_ZH}"
    for n in (3, 2, 1):
        lines = [f"{STORE_LINE[s]}：{'、'.join(p.name_zh for p in ps[:n])}…" for s, ps in groups.items()]
        text = head + "\n".join(lines) + tail
        if text_length(text) <= MAX_CHARS:
            return text
    return (head + tail)[:MAX_CHARS]


def build_reply(sel: Selection, source: str) -> str:
    """第一則回覆當成「迷你主文」：編輯推薦（有具體資訊、可被單獨推薦）＋資料來源。
    推薦文裡必須寫到某個入選商品名，否則只發資料來源（避免 AI 寫到沒入選或不存在的商品）。"""
    pick = sel.reply_pick_zh.strip()
    names = {n for p in sel.picks for n in (p.name_zh, re.sub(r"[（(][^）)]*[）)]", "", p.name_zh).strip()) if n}
    if pick and any(n in pick for n in names):
        text = f"⭐ 本週編輯推薦\n{pick}\n\n{source}"
        if text_length(text) <= MAX_CHARS:
            return text
    return source


def prepare() -> int:
    today = datetime.datetime.now(JST).date()
    start, end = target_week(today)
    print(f"目標週：{start} 〜 {end}")

    # 先確認 Threads 權杖可用，避免跑完 AI 才發現無法發文
    if os.environ.get("THREADS_ACCESS_TOKEN"):
        print(f"Threads 帳號：@{ThreadsClient().whoami()}")
    else:
        print("⚠️ 沒有設定 THREADS_ACCESS_TOKEN（GitHub Secret 名稱是否正確？）", file=sys.stderr)

    pages = scrape_all()
    if not pages:
        print("三家官網都抓不到資料，停止。", file=sys.stderr)
        return 1

    sel = pick_products(pages, start, end)
    problems = validate(sel, pages, start, end)

    REPORTS.mkdir(exist_ok=True)
    stem = REPORTS / start.isoformat()
    stem.with_suffix(".json").write_text(json.dumps(sel.model_dump(), ensure_ascii=False, indent=2), encoding="utf-8")
    text = build_post_text(sel, start, end) if sel.picks else ""
    stem.with_suffix(".md").write_text(
        text + ("\n\n## 檢查問題\n- " + "\n- ".join(problems) if problems else ""), encoding="utf-8"
    )
    print("\n----- 貼文草稿 -----\n" + text)

    if problems:
        print("\n檢查未通過，不做圖也不發文：\n- " + "\n- ".join(problems), file=sys.stderr)
        return 1

    render_images(ordered_groups(sel), IMAGES / start.isoformat())
    return 0


def _wait_public(url: str, timeout: int = 180) -> None:
    deadline = time.time() + timeout
    while time.time() < deadline:
        r = requests.head(url, timeout=30, allow_redirects=True)
        if r.status_code == 200:
            return
        time.sleep(10)
    raise RuntimeError(f"圖片網址無法公開讀取（儲存庫是否已設為 Public？）：{url}")


def post() -> int:
    today = datetime.datetime.now(JST).date()
    start, end = target_week(today)
    done = REPORTS / f"{start.isoformat()}.posted"
    if done.exists():
        print(f"{start} 這週已經發過了，略過（避免重複發文）。")
        return 0
    sel = Selection.model_validate_json((REPORTS / f"{start.isoformat()}.json").read_text(encoding="utf-8"))
    groups = ordered_groups(sel)
    repo = os.environ.get("GITHUB_REPOSITORY", "maimai0521/ai-auto-runner")
    urls = [
        f"https://raw.githubusercontent.com/{repo}/main/images/{start.isoformat()}/{THEMES[s]['key']}.jpg"
        for s in groups
    ]
    for u in urls:
        _wait_public(u)

    client = ThreadsClient()
    text = build_post_text(sel, start, end)
    parent = client.post_carousel(text, urls) if len(urls) >= 2 else client.post_image(text, urls[0])
    print(f"已發佈主貼文 {parent}（{len(urls)} 張圖）")
    source = "※ 資料來源：各超商日本官方網站。價格為含稅價格，實際販售商品、價格及上市時間可能因地區與店舖而異。"
    client.post_text(build_reply(sel, source), reply_to=parent)
    print("已發佈回覆（編輯推薦＋資料來源）。")
    done.write_text(parent, encoding="utf-8")
    return 0


if __name__ == "__main__":
    step = sys.argv[1] if len(sys.argv) > 1 else "prepare"
    sys.exit({"prepare": prepare, "post": post}[step]())
