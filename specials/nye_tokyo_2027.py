"""特輯：東京跨年＆新年參拜 2026→2027（給台灣讀者）。

出典：澀谷區公告（12/10 中止）、TOKYO NEW YEAR’S EVE ’26/27 官網、明治神宮・淺草寺相關報導
執行：python specials/nye_tokyo_2027.py → images/special/nye-tokyo-2027/1.jpg〜3.jpg
"""

from __future__ import annotations

import pathlib

from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "images" / "special" / "nye-tokyo-2027"

CSS = """
body{margin:0;width:1080px;height:1350px;font-family:"Noto Sans TC",sans-serif;color:#f5f1e8;
background:radial-gradient(circle at 80% 18%,#5a1a2a 0%,#24101a 45%,#0d0a0c 100%);position:relative;overflow:hidden}
.top{position:absolute;left:70px;top:64px;font-size:28px;font-weight:700;color:#c9c3dd;letter-spacing:.04em}
.tag{display:inline-block;background:#FFD84D;color:#1b1630;font-size:28px;font-weight:900;border-radius:40px;padding:8px 26px;margin-right:12px}
h1{margin:0;font-size:96px;line-height:1.18;font-weight:900}
h1 em{font-style:normal;color:#FFD84D}
h2{margin:0 0 22px;font-size:56px;font-weight:900}
.card{background:rgba(255,255,255,.07);border:1px solid rgba(255,255,255,.14);border-radius:28px;padding:26px 34px;margin-bottom:22px}
.card .t{font-size:36px;font-weight:900;color:#FFD84D}
.card .m{font-size:25px;line-height:1.65;margin-top:6px;color:#ece7f7}
.card b{color:#fff}
.foot{position:absolute;left:70px;right:70px;bottom:46px;display:flex;justify-content:space-between;align-items:flex-end;font-size:20px;color:#a9a3c0}
.foot b{font-size:30px;color:#fff}
.spark{position:absolute;font-size:110px}
"""


def page(body: str, no: int) -> str:
    return f"""<!DOCTYPE html><html lang="zh-Hant"><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+TC:wght@400;500;700;900&display=swap" rel="stylesheet">
<style>{CSS}</style></head><body>
<div class="top">🇯🇵 東京跨年＆新年參拜 2026→2027 ｜ {no}/3</div>
{body}
<div class="foot"><span>資料來源：澀谷區公告、TOKYO NEW YEAR’S EVE 官網、各寺社相關報導<br>※內容可能變更，出發前請確認官方最新資訊。</span><b>隣旅</b></div>
</body></html>"""


P1 = page("""
<div class="spark" style="right:80px;top:130px">⛩️</div>
<div class="spark" style="right:230px;top:300px;font-size:70px">🎍</div>
<div style="position:absolute;left:70px;top:150px">
  <span class="tag">12/31（四）〜 1/1</span>
  <h1 style="margin-top:36px">東京跨年<br><em>去哪裡？</em><br>先看這篇</h1>
</div>
<div style="position:absolute;left:70px;right:70px;top:680px">
  <div class="card" style="border-color:#FF6B6B"><div class="t" style="color:#FF8A8A">⚠️ 澀谷今年沒有跨年倒數</div><div class="m">官方已宣布中止，十字路口不會有倒數活動</div></div>
  <div class="card"><div class="t">🎆 台場：要事先抽選，已截止</div><div class="m">沒抽到的話，23:30 起可以看 YouTube 直播</div></div>
  <div class="card"><div class="t">⛩️ 最推：跨年夜直接去新年參拜</div><div class="m">明治神宮、淺草寺 12/31 晚上到元旦都能參拜</div></div>
</div>""", 1)

P2 = page("""
<div style="position:absolute;left:70px;right:70px;top:140px">
  <h2>🎆 跨年倒數：今年要注意</h2>
  <div class="card"><div class="t">澀谷｜跨年倒數「中止」</div><div class="m">
    📢 澀谷區 12/10 公告：澀谷車站前的倒數活動<b>中止</b><br>
    🚫 十字路口周邊沒有任何倒數活動，請不要特地過去人擠人</div></div>
  <div class="card"><div class="t">台場｜TOKYO NEW YEAR’S EVE ’26/27</div><div class="m">
    📍 台場海濱公園　🕙 22:15 開場、23:30 主秀<br>
    🎤 新しい学校のリーダーズ（新學校領導人）演出<br>
    🛸 Hello Kitty、初音未來的無人機秀＋煙火<br>
    🎟️ 免費但<b>需事先抽選（已截止，沒有現場票）</b><br>
    📺 23:30 起官方 YouTube 直播</div></div>
  <div class="card"><div class="t">東京鐵塔｜沒有倒數活動</div><div class="m">
    🗼 東京鐵塔官方說明不舉辦倒數活動，想看鐵塔夜景可以早點去</div></div>
</div>""", 2)

P3 = page("""
<div style="position:absolute;left:70px;right:70px;top:140px">
  <h2>⛩️ 新年參拜（初詣）推薦</h2>
  <div class="card"><div class="t">明治神宮（原宿）</div><div class="m">
    🌙 12/31 晚上到元旦<b>徹夜開放參拜</b>，日本參拜人數最多的神社之一<br>
    ⏰ 跨年前後最擠，想輕鬆一點可以元旦早上或 1/2 以後再去</div></div>
  <div class="card"><div class="t">淺草寺（淺草）</div><div class="m">
    🏮 境內 24 小時都能進入，雷門、仲見世通也很有過年氣氛<br>
    🍡 順便逛仲見世通，買人形燒、抽籤（おみくじ）</div></div>
  <div class="card" style="border-color:#FFD84D"><div class="m" style="font-size:26px">
    💡 跨年夜部分電車有<b>通宵加開</b>，路線和時刻請看各鐵路公司公告<br>
    ⚠️ 參拜時間每年可能調整，出發前請看官方網站</div></div>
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
