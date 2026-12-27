"""特集：台湾の年越し 2026→2027（日本の読者向け）。

出典：台北旅遊網（臺北市政府觀光傳播局）、新北市政府発表の報道（TVBS・遠見ほか）、桃園市の報道（民報・Yahoo ほか）
実行：python specials/nye_2027.py → images/special/nye-2027/1.jpg〜3.jpg
"""

from __future__ import annotations

import pathlib

from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "images" / "special" / "nye-2027"

CSS = """
body{margin:0;width:1080px;height:1350px;font-family:"Noto Sans JP",sans-serif;color:#f5f1e8;
background:radial-gradient(circle at 80% 18%,#3a2a6b 0%,#161230 45%,#0b0a18 100%);position:relative;overflow:hidden}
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
    return f"""<!DOCTYPE html><html lang="ja"><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@400;500;700;900&display=swap" rel="stylesheet">
<style>{CSS}</style></head><body>
<div class="top">🇹🇼 台湾の年越し 2026→2027 ｜ {no}/3</div>
{body}
<div class="foot"><span>出典：台北旅遊網、新北市・桃園市の発表（報道）<br>※内容は変更の場合あり。お出かけ前に公式情報をご確認ください。</span><b>隣旅</b></div>
</body></html>"""


P1 = page("""
<div class="spark" style="right:80px;top:130px">🎆</div>
<div class="spark" style="right:230px;top:300px;font-size:70px">✨</div>
<div style="position:absolute;left:70px;top:150px">
  <span class="tag">12/31（木）</span>
  <h1 style="margin-top:36px">台湾で<br><em>年越し</em>するなら<br>ここ！3選</h1>
</div>
<div style="position:absolute;left:70px;right:70px;top:680px">
  <div class="card"><div class="t">① はじめての台湾なら → 台北101</div><div class="m">無料の年越しライブ＋午前0時の101花火</div></div>
  <div class="card"><div class="t">② 人混みが苦手なら → 淡水 20:27</div><div class="m">夜更かし不要！13分14秒の川辺の花火</div></div>
  <div class="card"><div class="t">③ 食べ歩きしたいなら → 桃園</div><div class="m">屋台60店以上＋ライブ＋花火、空港の近く</div></div>
</div>""", 1)

P2 = page("""
<div style="position:absolute;left:70px;right:70px;top:140px">
  <h2>🎆 3つのイベントの基本情報</h2>
  <div class="card"><div class="t">台北｜臺北最HIGH新年城</div><div class="m">
    🕖 <b>12/31 19:00〜1/1 1:00</b>　📍 台北市政府前の市民広場（無料）<br>
    🎤 A-Lin、<b>YENA</b>、盧廣仲、5566、八三夭 ほか<br>
    🎇 午前0時に台北101の花火（約6分）<br>
    🚇 市政府駅・台北101駅は帰りが大混雑。国父紀念館駅や象山駅も検討を</div></div>
  <div class="card"><div class="t">新北・淡水｜1314 跨河煙火</div><div class="m">
    🎇 <b>20:27</b>から<b>13分14秒</b>（「一生一世」の語呂合わせ）<br>
    📍 淡水の金色水岸（16:00ごろからマーケットやステージも）<br>
    🌉 開通したばかりの淡江大橋をイメージした花火<br>
    💡 見たあとは淡水老街を散歩、ホテルにも早めに戻れる</div></div>
  <div class="card"><div class="t">桃園｜桃園跨年晩会</div><div class="m">
    🕖 <b>12/31 19:00〜</b>　📍 空港MRT <b>A16 横山駅</b>そばの広場<br>
    🍢 屋台<b>60店以上</b>で夜市気分、ライブとカウントダウン花火も<br>
    🚇 空港MRTは年越しに合わせて長時間運行の予定</div></div>
</div>""", 2)

P3 = page("""
<div style="position:absolute;left:70px;right:70px;top:140px">
  <h2>🧳 年末旅行のついでに</h2>
  <div class="card"><div class="t">九份の夜景＋十分のランタン上げ</div><div class="m">日本人に大人気の定番コース。夕方の九份はとくに混むので早めに</div></div>
  <div class="card"><div class="t">北投温泉・地熱谷</div><div class="m">台北市内からMRTで行ける温泉街。冬の台湾で温泉もアリ</div></div>
  <div class="card"><div class="t">士林夜市・迪化街</div><div class="m">夜市で小吃、迪化街でからすみやお茶などのおみやげ探し</div></div>
  <div class="card"><div class="t">信義エリアのクリスマスイルミネーション</div><div class="m">101の花火の前に、散歩しながら写真を撮るのがおすすめ</div></div>
  <div class="card" style="border-color:#FFD84D"><div class="m" style="font-size:27px">⚠️ 年越しはどこも大混雑。<b>帰りの交通・集合場所</b>を決めておくと安心です</div></div>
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
