# ai-auto-runner：日本超商下週新品速報 → Threads 自動發文

每週日晚上自動執行：

1. **爬取官網**：7-Eleven（關東）、FamilyMart、Lawson 的「下週新商品」頁面
2. **AI 挑選**：Claude 每家各挑 8 個限定感強的商品，**甜點／包子或炸物／泡麵／御飯糰** 都要有
3. **自動檢查**：商品名稱與價格必須真的出現在官網資料中、發售日必須在下週，否則不發文
4. **自動做圖**：每家一張「下週新品速報」圖（`images/日期/`）
5. **發到 Threads**：一則輪播貼文（每家一張圖）+ 一則資料來源回覆

> ⚠️ 這個儲存庫必須是 **Public**，Threads 才讀得到圖片網址。金鑰都存在 Secrets，不會公開。

## 檔案

| 檔案 | 用途 |
|---|---|
| `prompts/selection.md` | **挑選規則與文風**（想改挑法、語氣，改這裡就好） |
| `src/scrape.py` | 爬三家官網 |
| `src/pick.py` | 透過 Claude Code 挑選 + 防止編造的檢查 |
| `src/threads_api.py` | Threads 發文 |
| `src/render.py` | 做「下週新品速報」圖片（版面、配色都在這裡） |
| `src/main.py` | 串起整個流程、組合貼文 |
| `.github/workflows/weekly-threads.yml` | 每週日 20:47（台灣時間）準時發文（18:30 開始準備） |
| `.github/workflows/weekly-threads-tw.yml` | 台灣版：每週三 20:00（日本時間）發文（18:30 開始準備） |
| `prompts/tw_selection.md` | 台灣版的挑選規則與文風 |
| `src/tw_*.py` | 台灣版的爬蟲、挑選、做圖、發文 |
| `.github/workflows/refresh-threads-token.yml` | 每月自動延長 Threads 權杖 |
| `.github/workflows/claude.yml` | （可選）在 Issue 寫 `@claude` 讓 AI 幫你改程式 |

## 設定步驟

### 1. Claude 訂閱權杖（使用你的 Claude Pro／Max 訂閱，不另外收費）
在**你自己的電腦**上執行（需要先安裝 [Claude Code](https://code.claude.com/)）：
```bash
claude setup-token
```
瀏覽器會開啟登入頁面，登入後終端機會顯示一串權杖，複製起來。

### 2. Threads 存取權杖
1. 到 [Meta for Developers](https://developers.facebook.com/apps/) 建立應用程式，使用案例選 **「存取 Threads API」**。
2. 權限勾選 `threads_basic`、`threads_content_publish`。
3. 在「角色 → Threads 測試人員」加入你自己的 Threads 帳號，並到 Threads App
   「設定 → 帳號 → 網站權限 → 邀請」接受邀請。
4. 在應用程式後台的 **User Token Generator** 產生權杖。
5. 換成 60 天的長效權杖（把 `應用程式密鑰` 和 `短效權杖` 換成你的）：
   ```bash
   curl "https://graph.threads.net/access_token?grant_type=th_exchange_token&client_secret=應用程式密鑰&access_token=短效權杖"
   ```
   回傳的 `access_token` 就是要用的權杖。

### 3. 加入 GitHub Secrets
儲存庫 → Settings → Secrets and variables → Actions → New repository secret：

| 名稱 | 內容 |
|---|---|
| `CLAUDE_CODE_OAUTH_TOKEN` | `claude setup-token` 產生的權杖 |
| `THREADS_ACCESS_TOKEN` | Threads 長效權杖 |
| `SECRETS_PAT` | （建議）GitHub fine-grained token，只給這個儲存庫的 **Secrets: Read and write** 權限，用來每月自動延長 Threads 權杖。沒設的話，每 60 天要手動更新權杖。 |

### 4. 先試跑（不會發文）
Actions → 「每週超商新品 → Threads」→ Run workflow，保持勾選 **只產生草稿**。
執行完到 `reports/` 看草稿，確認沒問題後，排程就會在每週日自動發文。

## 台灣版：台灣超商新品 → 日文貼文（給日本讀者）

每週三晚上 20:00（日本時間）發文（18:30 開始準備，等到 20:00 才發），使用同一組 Secrets（不需要額外設定）：

1. **爬取官網**：台灣 7-ELEVEN 鮮食商品、台灣全家「最夯新品」
2. **AI 挑選**：每家各挑 8 個日本人會喜歡的商品（新品優先、台灣在地味、名店／角色聯名）
3. **防止編造**：AI 只回傳商品編號，商品名、價格、圖片都由程式從官網資料複製
4. **不重複**：發過的商品會記錄在 `reports/tw/`，之後不會再介紹
5. **發到 Threads**：日文輪播貼文（每家一張圖）+ 資料來源回覆

試跑：Actions →「台灣超商新品（日文）→ Threads」→ Run workflow，保持勾選 **只產生草稿**。
結果在 `reports/tw/` 與 `images/tw/`。

## 選項

在 Settings → Secrets and variables → Actions → **Variables** 設定：

| 變數 | 說明 |
|---|---|
| `DRY_RUN=true` | 排程也只產生草稿、不發文（想每週先人工確認時使用） |
| `BRAND_NAME` | 圖片底部的名稱，預設「隣旅｜日本超商新品週報」 |
| `TW_DRY_RUN=true` | 台灣版排程只產生草稿、不發文 |
| `TW_BRAND_NAME` | 台灣版圖片底部的名稱，預設「隣旅｜台湾コンビニ新商品レポート」 |

## 注意事項

- **公開時間**：FamilyMart 每週五傍晚才公開下週新品，Lawson 的公開時間不固定。若某家還沒公開，該週就只會從其他家挑選。
- **爬蟲可能失效**：官網改版，或擋 GitHub 的伺服器（7-Eleven 有使用防護服務），都可能抓不到資料。執行紀錄會顯示每家抓到幾頁。
- **費用**：使用 Claude 訂閱額度，每週一次（約讀取 2〜3 萬 tokens），不另外收費。Claude 訂閱權杖約一年過期，到時重新執行 `claude setup-token` 更新 Secret。
- 檢查沒通過時不會發文，Actions 會顯示失敗，原因寫在紀錄和 `reports/*.md` 最後。
