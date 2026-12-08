"""特集：台湾・龜記 × ZO&FRIENDS（ジヨンの猫ZOA）— 日本の読者向け。

出典：ETtoday旅遊雲・NOWnews・媒角抵加の報道（2026/11/30〜12/1）
実行：python specials/zoa_guiji.py → images/special/zoa-guiji/1.jpg〜3.jpg
キャラクター画像は使わず、文字だけのカードにしている（権利のため）。
"""

from __future__ import annotations

import pathlib

from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "images" / "special" / "zoa-guiji"

CSS = """
body{margin:0;width:1080px;height:1350px;font-family:"Noto Sans JP",sans-serif;color:#2b2b33;
background:linear-gradient(170deg,#EEF1F8 0%,#FFFFFF 45%,#FFF8DC 100%);position:relative;overflow:hidden}
.top{position:absolute;left:70px;top:70px;font-size:30px;font-weight:700;color:#6b7280;letter-spacing:.04em}
.tag{display:inline-block;background:#2b2b33;color:#fff;font-size:28px;font-weight:700;border-radius:40px;padding:8px 26px;margin-right:12px}
.tag.y{background:#FFD84D;color:#2b2b33}
h1{margin:0;font-size:92px;line-height:1.2;font-weight:900}
h2{margin:0 0 26px;font-size:62px;font-weight:900}
.box{background:#fff;border-radius:34px;box-shadow:0 14px 36px rgba(60,70,110,.12);padding:40px 48px}
.foot{position:absolute;left:70px;right:70px;bottom:52px;display:flex;justify-content:space-between;align-items:flex-end;font-size:22px;color:#777}
.foot b{font-size:30px;color:#2b2b33}
.deco{position:absolute;font-size:120px;opacity:.9}
"""


def page(body: str, no: int) -> str:
    return f"""<!DOCTYPE html><html lang="ja"><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@400;500;700;900&family=Noto+Sans+TC:wght@700;900&display=swap" rel="stylesheet">
<style>{CSS}</style></head><body>
<div class="top">🇹🇼 台湾ドリンク店「龜記」× ZO&FRIENDS ｜ {no}/3</div>
{body}
<div class="foot"><span>出典：台湾メディア報道（ETtoday旅遊雲・NOWnews ほか）<br>※内容は変更の場合あり。最新情報は龜記の公式発表をご確認ください。</span><b>隣旅</b></div>
</body></html>"""


P1 = page("""
<div class="deco" style="right:70px;top:150px">☁️</div>
<div class="deco" style="right:200px;top:300px;font-size:80px">🌼</div>
<div style="position:absolute;left:70px;top:170px">
  <span class="tag y">台湾限定</span><span class="tag">日本未発売</span>
  <h1 style="margin-top:40px">ジヨンの猫<br><span style="color:#7A8BB8">ZOA</span>が<br>台湾のドリンク店<br>「龜記」と<br>コラボ！</h1>
</div>
<div class="box" style="position:absolute;left:70px;right:70px;top:930px;font-size:34px;line-height:1.7">
  🧋 <b>2026年12月1日〜</b> 台湾の龜記で開催中<br>
  ☁️ ZOA・🌼 A&NE・🫧 AKIZAKI がグッズに<br>
  🛍️ グッズは<b>店頭で予約</b>（くわしくは次のページ）
</div>""", 1)

P2 = page("""
<div style="position:absolute;left:70px;right:70px;top:160px">
  <h2>🛍️ 限定グッズと買い方</h2>
  <div class="box" style="font-size:36px;line-height:1.9">
    <div style="display:flex;justify-content:space-between"><span>シリコンコースター（2枚組）</span><b>250元</b></div>
    <div style="display:flex;justify-content:space-between"><span>ドリンクバッグ（3種から選択）</span><b>350元</b></div>
    <div style="display:flex;justify-content:space-between"><span>エコカップセット</span><b>950元</b></div>
  </div>
  <div class="box" style="margin-top:34px;font-size:32px;line-height:1.75">
    ① 店頭でドリンクを<b>200元以上</b>注文すると<b>1点</b>予約できる（400元以上で2点）<br>
    ② 予約は <b>2027年1月10日まで</b><br>
    ③ 受け取りは <b>1月1日以降</b>、順次<br>
    ④ <b>レシート（白い控え）</b>を持って<b>予約した同じ店舗</b>で受け取り<br>
    <span style="font-size:26px;color:#777">※デリバリー・ネット注文は対象外。同じグッズは1回の注文につき1点まで。数量限定。</span>
  </div>
</div>""", 2)

P3 = page("""
<div style="position:absolute;left:70px;right:70px;top:160px">
  <h2>📱 お店でこの画面を見せてね</h2>
  <div class="box" style="text-align:center;padding:60px 40px">
    <div style="font-family:'Noto Sans TC',sans-serif;font-size:70px;font-weight:900;line-height:1.35">我想預購<br>ZO&FRIENDS<br>的周邊</div>
    <div style="margin-top:24px;font-size:32px;color:#666">（ZO&FRIENDSのグッズを予約したいです）</div>
  </div>
  <div class="box" style="margin-top:34px;font-size:32px;line-height:1.8">
    ⚠️ <b>年末に行って、受け取りは1月</b>…という場合は、<br>　1月1日以降に同じ店舗へもう一度行く必要あり<br>
    🧾 レシートをなくすと受け取れません<br>
    ✈️ <b>年明けに台湾へ行くVIPさん</b>におすすめ🫶
  </div>
</div>""", 3)

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch()
        for i, doc in enumerate((P1, P2, P3), 1):
            pg = b.new_page(viewport={"width": 1080, "height": 1350})
            pg.set_content(doc, wait_until="networkidle")
            pg.evaluate("document.fonts.ready")
            pg.screenshot(path=str(OUT / f"{i}.jpg"), type="jpeg", quality=92)
        b.close()
