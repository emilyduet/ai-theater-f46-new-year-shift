# 小店排班助理｜數位員工 Skill（AI 劇場 F46）

> **先有雞還是先有蛋？先有 demo，還是先有劇場？**
> 我們先拍了 AI 劇場 F46《除夕班》，再把片裡的 AI 員工，做成你自己的 AI 可以裝上的 Skill。

📺 頻道 EmilyDuet：https://www.youtube.com/channel/UC3T-DiCgDp4_JdcTGE6ZIFQ ｜ 🔔 訂閱：https://www.youtube.com/channel/UC3T-DiCgDp4_JdcTGE6ZIFQ?sub_confirmation=1

| | |
|---|---|
| 🎬 這位員工的故事 | AI 劇場 F46《除夕班》 https://youtu.be/9jJay-0J1bM |
| 📱 1 分鐘看它會做什麼 | Short https://youtu.be/D1uZvZK1ZCg |
| ▶️ AI 劇場播放清單 | https://www.youtube.com/playlist?list=PLHfrjDVEc8Ts |
| 🗂 全部數位員工 | https://github.com/emilyduet/ai-theater-agents |

## 實際畫面（示範）
![問答網頁示範：需要人判斷的問題會交給人](docs/demo-screenshot.png)

![問答網頁示範：依手冊回答並標出處](docs/demo-screenshot-2.png)

> ⚠ **這只是 demo。** 畫面中的回答由 Claude Code CLI 實際產生，但依據的是我們寫的「範例手冊」，不是任何店家、機關或公司的正式規定。要正式使用，請換成你自己的手冊並自行驗證。

## 這是什麼
**照可上班時間、休息時數和公平性排出班表，每一格都附理由；發現不對勁就停下來，請店長去問。**

這個 repo 是一個「數位員工 Skill」，裡面有三樣東西：
1. `SKILL.md`：員工的工作守則（給 Claude Code、Codex 或任何 AI agent 讀）。
2. `knowledge/`：員工的工作手冊，是 RAG 問答的知識庫。改這裡，就是改它會的事。
3. `web.py`：一個 RAG 問答網頁 demo。先從手冊找出相關段落，再交給你的 Claude 或 Codex 回答，並標出處。

「哪些事一定交給人」寫在程式裡（`employee.json` 的 `handoff`），不是交給模型決定。換哪個模型，這條線都不會動。

## 三種用法

### 1. 裝進 Claude Code
```bash
git clone https://github.com/emilyduet/ai-theater-f46-new-year-shift.git ~/.claude/skills/shift-scheduling-assistant
```
重開 Claude Code，直接問工作上的事，它會照 `SKILL.md` 讀手冊回答。

### 2. 裝進 Codex
```bash
git clone https://github.com/emilyduet/ai-theater-f46-new-year-shift.git ~/.codex/skills/shift-scheduling-assistant
```

### 3. 把連結交給你的 AI agent
對你的 agent 說：
> 請讀 https://github.com/emilyduet/ai-theater-f46-new-year-shift 的 SKILL.md 和 knowledge/，照裡面的規則當我的小店排班助理。

## RAG 問答網頁 demo
需要 Python 3.9 以上，不用裝任何套件。
```bash
git clone https://github.com/emilyduet/ai-theater-f46-new-year-shift.git
cd ai-theater-f46-new-year-shift
python web.py --brain claude      # 用 Claude Code CLI 當大腦
python web.py --brain codex       # 用 Codex CLI 當大腦
python web.py                     # 沒有 CLI：mock 模式，只摘錄手冊原文
```
打開 http://127.0.0.1:8765 ，點範例問題或自己打字。終端機版：`python -m employee "你的問題" --brain claude`。

### ⚠ 大腦要你自己訂閱、自己登入
- `--brain claude` 用的是 **Claude Code CLI**（`claude -p`），需要你自己的 Claude 訂閱（或 Anthropic 帳號），先安裝並執行 `claude` 登入。
- `--brain codex` 用的是 **OpenAI Codex CLI**（`codex exec`，唯讀沙箱），需要你自己的 ChatGPT 訂閱（或 OpenAI 帳號），先安裝並執行 `codex` 登入。
- 每一次提問都會用掉你帳號的額度。本專案**不讀取、不儲存任何金鑰或密碼**。

## 限制（請先讀）
- **這是示範，不是產品。** 手冊內容是我們寫的範例，不是任何店家、機關或公司的正式規定。正式使用前請換成你自己的手冊。
- **檢索很簡單**：中文二字詞＋BM25，沒有向量模型。換個說法問，可能找不到；找不到時它會說「手冊裡沒有，我不猜」。
- **交給人的判斷是關鍵字規則**：只抓 `employee.json` 列出的詞，沒列到的說法抓不到。請依你的情境補。
- **它只回答，不行動**：不會打電話、不會發訊息、不會幫你取消或下單，也不接任何外部系統。
- 回答由你選的模型產生，仍可能出錯；有標出處的，請點出處核對原文。
- 網頁只開在本機（127.0.0.1），沒有登入機制，不要直接架到公開網路上。
- mock 模式只做摘錄，不會「理解」問題，只適合試介面和跑測試。

## 檔案
```
SKILL.md          員工守則（Skill 入口）
employee.json     角色、範例問題、交給人的規則
knowledge/*.md    工作手冊（RAG 知識庫，用「## 標題」分段）
employee/         RAG 檢索、大腦（Claude CLI / Codex CLI / mock）、問答流程
web.py, web/      問答網頁
tests/            python -m unittest -v
docs/             README 截圖
```

## 目前是概念性 Skill｜需要客製化？
這個 repo 是**概念性的示範 Skill**，讓你看到「一位數位員工」可以長什麼樣子，不是可以直接上線的產品。

如果你想把它做成你自己的版本（換成貴公司的手冊、接上你們的系統、加上你們的規則），歡迎來信討論客製化開發：

📮 **iii.emily.duet@gmail.com**

---

## English
**小店排班助理 — a "digital employee" Skill from EmilyDuet's AI Theater film F46.**
- Install as a Claude Code skill (`~/.claude/skills/shift-scheduling-assistant`), a Codex skill (`~/.codex/skills/shift-scheduling-assistant`), or point any agent at this repo's `SKILL.md`.
- Demo: a local RAG Q&A web app (`python web.py --brain claude|codex`). It retrieves from `knowledge/*.md` (BM25), then your **Claude Code CLI** or **Codex CLI** writes a cited answer.
- **You need your own subscription and must be logged in to the CLI you choose.** Each question uses your quota. No API keys are read or stored.
- Hand-off-to-human rules are plain code in `employee.json`, not left to the model.
- **Concept Skill only.** For custom development (your own handbook, systems and rules), email **iii.emily.duet@gmail.com**.
- Limitations: sample handbook (not an official procedure), simple keyword retrieval, keyword-based hand-off, answers only (no actions), localhost only, no auth.

MIT License © 2026 EmilyDuet
