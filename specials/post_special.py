"""發一篇特輯貼文：python specials/post_special.py <名稱>

讀取 specials/<名稱>.md（貼文）與 images/special/<名稱>/*.jpg（輪播圖，依檔名排序），
發文後留下 specials/<名稱>.posted，避免重複發文。
"""

from __future__ import annotations

import os
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from main import _wait_public  # noqa: E402
from threads_api import ThreadsClient  # noqa: E402

SOURCE_REPLY = {
    "chiikawa_2612": "※ 資料來源：日本 7-ELEVEN 官方網站（ちいかわコラボ商品）©nagano。"
                     "價格為含稅價格，數量有限、售完為止，部分店舖沒有販售，發售時間可能因店舖而異。",
}


def main(name: str) -> int:
    done = ROOT / "specials" / f"{name}.posted"
    if done.exists():
        print(f"{name} 已經發過了，略過。")
        return 0
    text = (ROOT / "specials" / f"{name}.md").read_text(encoding="utf-8").strip()
    folder = name.replace("_", "-")
    images = sorted((ROOT / "images" / "special" / folder).glob("*.jpg"))
    repo = os.environ.get("GITHUB_REPOSITORY", "maimai0521/ai-auto-runner")
    urls = [f"https://raw.githubusercontent.com/{repo}/main/images/special/{folder}/{p.name}" for p in images]
    for u in urls:
        _wait_public(u)

    client = ThreadsClient()
    parent = client.post_carousel(text, urls) if len(urls) >= 2 else client.post_image(text, urls[0])
    print(f"已發佈特輯 {parent}（{len(urls)} 張圖）")
    if name in SOURCE_REPLY:
        client.post_text(SOURCE_REPLY[name], reply_to=parent)
        print("已發佈資料來源回覆。")
    done.write_text(parent, encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
