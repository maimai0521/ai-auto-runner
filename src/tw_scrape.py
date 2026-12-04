"""抓台灣 7-ELEVEN、全家官網的鮮食／新品資料，整理成結構化商品清單。

和日本版不同，台灣官網有固定格式（7-11 是 XML、全家是商品卡片），
所以直接抽出「商品名、價格、圖片、說明」，AI 只需要用編號挑選，不可能編造商品。
"""

from __future__ import annotations

import datetime
import html
import re
import time
from dataclasses import asdict, dataclass
from urllib.parse import urljoin
from xml.etree import ElementTree

import requests

UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/130.0 Safari/537.36"
)
SESSION = requests.Session()
SESSION.headers.update({"User-Agent": UA, "Accept-Language": "zh-TW,zh;q=0.9"})

SEVEN_BASE = "https://www.7-11.com.tw/freshfoods/"
SEVEN_XML = SEVEN_BASE + "read_food_xml.aspx?={n}"
# 7-11 的分類編號 n 對應資料夾「n+1_名稱」，圖片放在該資料夾的 images/ 底下
# （19 帕尼尼的圖片位置找不到，先不納入）
SEVEN_CATEGORIES = {
    0: "御飯糰", 1: "光合蔬果沙拉", 2: "料理", 3: "風味小食", 4: "異國料理", 5: "麵食",
    6: "關東煮", 7: "大亨堡", 10: "麵包甜品", 12: "滷味", 13: "現蒸地瓜", 14: "健康餐",
    15: "原賞", 16: "Ohlala", 17: "天素地蔬", 18: "星級饗宴", 21: "霜淇淋",
    22: "米食", 23: "自助熱食與冰品",
}
SEVEN_FOLDERS = [
    "1_Ricerolls", "2_Light", "4_Snacks", "6_Noodles", "11_bread", "13_luwei", "14_potato",
    "16_sandwich", "17_ohlala", "18_veg", "19_star", "23_rice", "24_dessert",
]

FAMIMA_URL = "https://www.family.com.tw/Marketing/FreshFood/Product"
# 全家「最夯新品」頁的分頁：0 美味鮮食、1 FamiCollection（自有品牌飲料等）、2 發燒新品（零食飲料）
FAMIMA_TABS = {"0": "美味鮮食", "1": "FamiCollection", "2": "發燒新品"}


@dataclass
class Item:
    id: str
    store: str          # "7-ELEVEN" 或 "全家"
    category: str       # 官網分類
    name: str           # 官網商品名（原文）
    price: int          # 新台幣
    is_new: bool        # 官網標示為新品
    release: str        # 上市日 YYYY-MM-DD（官網有標才有）
    desc: str           # 官網說明
    image_url: str
    src_no: int = -1    # 7-11 的分類編號（找圖片用）

    def for_ai(self) -> dict:
        d = asdict(self)
        d.pop("image_url")
        d.pop("src_no")
        d["desc"] = d["desc"][:80]
        return d


def _get(url: str, tries: int = 3) -> requests.Response:
    for i in range(tries):
        time.sleep(1.5)  # 對官網溫和一點
        r = SESSION.get(url, timeout=30)
        # 全家的網站忙碌時會回「Busy」頁面，稍等再試
        if r.ok and "<title>Busy" not in r.text[:500]:
            return r
        time.sleep(10 * (i + 1))
    r.raise_for_status()
    raise requests.RequestException(f"網站忙碌，無法取得：{url}")


def _clean(s: str | None) -> str:
    return re.sub(r"\s+", " ", html.unescape(s or "")).strip()


# ---------- 7-ELEVEN ----------

_folder_cache: dict[str, str] = {}


def _seven_image(n: int, rel: str) -> str:
    """找出圖片的實際網址：先試「n+1_檔名前綴」資料夾，再試已知資料夾。"""
    if not rel:
        return ""
    prefix = rel.split("/")[-1].rsplit("_", 1)[0]
    key = f"{n}:{prefix}"
    candidates = [_folder_cache[key]] if key in _folder_cache else []
    candidates += [f"{n + 1}_{prefix}"] + [f for f in SEVEN_FOLDERS if f.startswith(f"{n + 1}_")] + SEVEN_FOLDERS
    for folder in dict.fromkeys(candidates):
        url = f"{SEVEN_BASE}{folder}/{rel}"
        try:
            r = SESSION.head(url, timeout=15)
        except requests.RequestException:
            continue
        if r.ok and r.headers.get("content-type", "").startswith("image/"):
            _folder_cache[key] = folder
            return url
    return ""


def scrape_seven() -> list[Item]:
    items: list[Item] = []
    seen: set[str] = set()
    for n, cat in SEVEN_CATEGORIES.items():
        try:
            root = ElementTree.fromstring(_get(SEVEN_XML.format(n=n)).content)
        except (requests.RequestException, ElementTree.ParseError) as e:
            print(f"[tw_scrape] 7-11 分類 {n} 取得失敗：{e}")
            continue
        for el in root.iter("Item"):
            name = _clean(el.findtext("name"))
            price = re.sub(r"\D", "", el.findtext("price") or "")
            if not name or not price or name in seen:
                continue
            seen.add(name)
            items.append(Item(
                id=f"S{len(items) + 1:03d}", store="7-ELEVEN", category=cat, name=name,
                price=int(price), is_new=(el.findtext("new") or "").strip().lower() == "true",
                release="", desc=_clean(el.findtext("content")),
                image_url=(el.findtext("image") or "").strip(),  # 先放相對路徑，挑選後才找實際網址
                src_no=n,
            ))
    return items


def resolve_seven_image(item: Item) -> str:
    if item.image_url.startswith("http"):
        return item.image_url
    return _seven_image(item.src_no, item.image_url)


def is_tea(name: str) -> bool:
    """茶飲／茶口味商品（排除「沙茶」「茶碗蒸」這類不是茶的）。"""
    name = name.replace("沙茶", "").replace("茶碗蒸", "")
    return bool(re.search(r"茶|烏龍|鐵觀音|觀音|碧螺春|金萱|四季春|東方美人|抹茶|焙茶", name))


# ---------- 全家 ----------

def _famima_date(filename: str, today: datetime.date) -> str:
    """圖片檔名 food_1125_01.jpg → 上市日（推算年份）。"""
    m = re.search(r"_(\d{2})(\d{2})_\d+\.", filename)
    if not m:
        return ""
    mo, d = int(m.group(1)), int(m.group(2))
    for year in (today.year, today.year - 1):
        try:
            day = datetime.date(year, mo, d)
        except ValueError:
            return ""
        if day <= today + datetime.timedelta(days=31):
            return day.isoformat()
    return ""


def scrape_famima(today: datetime.date) -> list[Item]:
    raw = _get(FAMIMA_URL).text
    parts = re.split(r'<div id="classList(\d+)"', raw)
    items: list[Item] = []
    for i in range(1, len(parts), 2):
        tab = FAMIMA_TABS.get(parts[i])
        if not tab:
            continue
        for src, name, price, desc in re.findall(
            r'card__photo" src="([^"]*)".*?food__name">([^<]*)<.*?food__price">([^<]*)<.*?line-clamp">([^<]*)<',
            parts[i + 1], re.S,
        ):
            price_n = re.sub(r"\D", "", price)
            release = _famima_date(src, today)
            recent = bool(release) and datetime.date.fromisoformat(release) >= today - datetime.timedelta(days=45)
            # 「發燒新品」分頁會留著很舊的商品，只取最近 45 天的
            if tab == "發燒新品" and not recent:
                continue
            # FamiCollection（自有品牌）只取茶飲：台灣茶是日本人喜歡的伴手禮，舊品也收
            if tab == "FamiCollection" and not is_tea(name):
                continue
            if not name.strip() or not price_n:
                continue
            items.append(Item(
                id=f"F{len(items) + 1:03d}", store="全家", category=tab, name=_clean(name),
                price=int(price_n), is_new=recent or tab == "美味鮮食", release=release, desc=_clean(desc),
                image_url=urljoin(FAMIMA_URL, html.unescape(src)),
            ))
    return items


def scrape_all(today: datetime.date) -> list[Item]:
    items: list[Item] = []
    for name, fn in [("7-ELEVEN", scrape_seven), ("全家", lambda: scrape_famima(today))]:
        try:
            got = fn()
            print(f"[tw_scrape] {name}: {len(got)} 個商品（新品 {sum(i.is_new for i in got)} 個）")
            items.extend(got)
        except requests.RequestException as e:
            print(f"[tw_scrape] {name} 取得失敗：{e}")
    return items
