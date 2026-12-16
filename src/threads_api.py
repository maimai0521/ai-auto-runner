"""Threads API（graph.threads.net）發文用的小工具。"""

from __future__ import annotations

import os
import re
import time

import requests

API = "https://graph.threads.net/v1.0"
MAX_CHARS = 500


def text_length(s: str) -> int:
    """保守估計字數（emoji 等以 UTF-16 計算），確保不超過 Threads 500 字上限。"""
    return len(s.encode("utf-16-le")) // 2


class ThreadsClient:
    def __init__(self, token: str | None = None):
        self.token = re.sub(r"\s+", "", token or os.environ["THREADS_ACCESS_TOKEN"])

    def whoami(self) -> str:
        """確認權杖有效，回傳 Threads 帳號名稱（不會發文）。"""
        r = requests.get(f"{API}/me", params={"fields": "username", "access_token": self.token}, timeout=30)
        if not r.ok:
            raise RuntimeError(f"Threads 權杖無效或過期：{r.status_code} {r.text}")
        return r.json().get("username", "?")

    def _post(self, path: str, **params) -> dict:
        r = requests.post(f"{API}/{path}", data={**params, "access_token": self.token}, timeout=60)
        if not r.ok:
            raise RuntimeError(f"Threads API 錯誤 {r.status_code}：{r.text}")
        return r.json()

    def _wait_ready(self, container_id: str, timeout: int = 180) -> None:
        deadline = time.time() + timeout
        while time.time() < deadline:
            r = requests.get(
                f"{API}/{container_id}",
                params={"fields": "status,error_message", "access_token": self.token},
                timeout=30,
            )
            r.raise_for_status()
            info = r.json()
            if info.get("status") == "FINISHED":
                return
            if info.get("status") in ("ERROR", "EXPIRED"):
                raise RuntimeError(f"Threads 容器處理失敗：{info}")
            time.sleep(5)
        raise TimeoutError("Threads 容器處理逾時")

    def find_recent(self, text: str, limit: int = 10) -> str | None:
        """最近的貼文裡有相同內文就回傳 id（避免重複發文）。"""
        r = requests.get(f"{API}/me/threads", params={"fields": "id,text", "limit": limit,
                                                       "access_token": self.token}, timeout=30)
        if not r.ok:
            return None
        key = re.sub(r"\s+", "", text)
        for t in r.json().get("data", []):
            if re.sub(r"\s+", "", t.get("text") or "") == key:
                return t["id"]
        return None

    def _publish(self, container_id: str, text: str | None = None) -> str:
        self._wait_ready(container_id)
        for attempt in range(3):
            try:
                return self._post("me/threads_publish", creation_id=container_id)["id"]
            except RuntimeError as e:
                # Threads 偶爾回「Media Not Found」，但其實已經發出去了：先確認再決定要不要重試
                if "4279009" not in str(e) and "Media Not Found" not in str(e):
                    raise
                time.sleep(15)
                if text and (found := self.find_recent(text)):
                    print(f"[threads] 發文 API 回錯誤，但貼文其實已發出：{found}")
                    return found
                if attempt == 2:
                    raise

    def post_text(self, text: str, reply_to: str | None = None) -> str:
        assert text_length(text) <= MAX_CHARS, f"超過 {MAX_CHARS} 字：{text_length(text)}"
        params = {"media_type": "TEXT", "text": text}
        if reply_to:
            params["reply_to_id"] = reply_to
        return self._publish(self._post("me/threads", **params)["id"], None if reply_to else text)

    def post_image(self, text: str, image_url: str) -> str:
        assert text_length(text) <= MAX_CHARS
        container = self._post("me/threads", media_type="IMAGE", image_url=image_url, text=text)
        return self._publish(container["id"], text)

    def post_carousel(self, text: str, image_urls: list[str]) -> str:
        assert text_length(text) <= MAX_CHARS
        assert 2 <= len(image_urls) <= 20
        children = [
            self._post("me/threads", media_type="IMAGE", image_url=u, is_carousel_item="true")["id"]
            for u in image_urls
        ]
        for c in children:
            self._wait_ready(c)
        container = self._post("me/threads", media_type="CAROUSEL", children=",".join(children), text=text)
        return self._publish(container["id"], text)
