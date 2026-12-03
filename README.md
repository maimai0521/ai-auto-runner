# ai-auto-runner

用 GitHub Actions 讓 Claude AI 自動運行的專案，包含兩種自動化：

| 功能 | 檔案 | 觸發方式 |
|---|---|---|
| **Claude 助理** | `.github/workflows/claude.yml` | 在 Issue / PR 留言寫 `@claude 幫我…` |
| **每日 AI 任務** | `.github/workflows/daily-agent.yml` | 每天台灣時間 08:17 自動執行（也可手動） |

## 設定步驟（只需做一次）

1. **取得 API 金鑰**：到 [Claude Console](https://platform.claude.com/) 建立 API key。
2. **加入 GitHub Secret**：儲存庫 → Settings → Secrets and variables → Actions →
   New repository secret，名稱填 `ANTHROPIC_API_KEY`，值貼上金鑰。
3. **安裝 Claude GitHub App**（`@claude` 功能需要）：<https://github.com/apps/claude>，
   選擇這個儲存庫。

## 使用方式

- **讓 AI 處理 Issue**：開一個 Issue，內容寫 `@claude 請幫我新增一個 hello.py`，
  Claude 會自動建立分支並修改程式碼。
- **改變每日任務**：編輯 `prompts/daily.md`，AI 每天會依照新內容執行，結果存在 `reports/`。
- **立即測試每日任務**：Actions 頁面 → 「每日 AI 任務」→ Run workflow。

## 本機執行

```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY=你的金鑰
python src/daily_task.py
```

## 注意

- API 使用會產生費用，預設模型為 `claude-opus-5-5`，可在 `src/daily_task.py` 修改 `MODEL`。
- 若要更改執行時間，修改 `daily-agent.yml` 的 `cron`（使用 UTC 時間）。
