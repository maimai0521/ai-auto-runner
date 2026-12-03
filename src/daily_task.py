"""每天由 GitHub Actions 自動執行：讀取 prompts/daily.md，請 Claude 完成任務，結果存到 reports/。"""

import datetime
import pathlib
import sys

import anthropic

ROOT = pathlib.Path(__file__).resolve().parent.parent
PROMPT_FILE = ROOT / "prompts" / "daily.md"
REPORTS_DIR = ROOT / "reports"
MODEL = "claude-opus-5-5"


def main() -> int:
    prompt = PROMPT_FILE.read_text(encoding="utf-8")
    client = anthropic.Anthropic()  # 從環境變數 ANTHROPIC_API_KEY 讀取金鑰

    try:
        with client.beta.messages.stream(
            model=MODEL,
            max_tokens=64000,
            thinking={"type": "adaptive"},
            output_config={"effort": "medium"},
            # 若主模型拒絕回答，自動改用備援模型
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
            messages=[{"role": "user", "content": prompt}],
        ) as stream:
            response = stream.get_final_message()
    except anthropic.AuthenticationError:
        print("API 金鑰無效：請確認 GitHub Secrets 中的 ANTHROPIC_API_KEY。", file=sys.stderr)
        return 1
    except anthropic.RateLimitError as e:
        print(f"超過速率限制：{e}", file=sys.stderr)
        return 1
    except anthropic.APIStatusError as e:
        print(f"API 錯誤 {e.status_code}：{e.message}", file=sys.stderr)
        return 1
    except anthropic.APIConnectionError as e:
        print(f"連線失敗：{e}", file=sys.stderr)
        return 1

    if response.stop_reason == "refusal":
        print("模型拒絕了這個請求，請調整 prompts/daily.md。", file=sys.stderr)
        return 1

    text = "".join(block.text for block in response.content if block.type == "text")
    today = datetime.date.today().isoformat()
    REPORTS_DIR.mkdir(exist_ok=True)
    out = REPORTS_DIR / f"{today}.md"
    out.write_text(f"# {today} 自動報告\n\n{text}\n", encoding="utf-8")
    print(f"已寫入 {out.relative_to(ROOT)}（模型：{response.model}）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
