# 小店排班助理｜數位員工 Skill（AI 劇場 F46）

**AI 排班表：貼上員工名單，Claude 排完 21 個班，程式再逐格檢查休息時間。**

*AI shift scheduler for small shops: paste your staff list, Claude Code or Codex drafts the roster with a reason for every shift, and plain Python code checks rest hours, availability and fairness. (UI and sample data in Traditional Chinese.)*

> **先有雞還是先有蛋？先有 demo，還是先有劇場？**
> 我們先拍了 AI 劇場 F46《除夕班》，再把片裡的 AI 員工，做成你自己的 AI 可以裝上的 Skill。

📺 頻道 EmilyDuet：https://www.youtube.com/channel/UC3T-DiCgDp4_JdcTGE6ZIFQ ｜ 🔔 訂閱：https://www.youtube.com/channel/UC3T-DiCgDp4_JdcTGE6ZIFQ?sub_confirmation=1

| | |
|---|---|
| 🎬 這位員工的故事 | AI 劇場 F46《除夕班》 https://youtu.be/9jJay-0J1bM |
| 📱 1 分鐘看它會做什麼 | Short https://youtu.be/D1uZvZK1ZCg |
| 🧪 實測和 3 步驟用法 | Short https://youtu.be/MCVs8Z79M6I |
| ▶️ AI 劇場播放清單 | https://www.youtube.com/playlist?list=PLHfrjDVEc8Ts |
| 🗂 全部數位員工 | https://github.com/emilyduet/ai-theater-agents |

## 我們真的跑過（2026-12-22）
名單是虛構的：6 個人、除夕到初六，一共 21 個班。畫面都是完整視窗的真實截圖，沒有修圖。

**① 貼上名單**：誰哪天不能來、過去六年誰扛了除夕大夜
![步驟 1：員工名單](docs/tested/1-list.png)

**② 按「排班」**：AI 開始排
![步驟 2：排班中](docs/tested/2-running.png)

**③ 32 秒後拿到班表**：每一格都有理由。福伯自願上除夕大夜，但他已經連上六年，所以換人，並提醒店長先問他
![步驟 3：21 個班的班表](docs/tested/3-roster.png)

**④ 程式再逐格檢查一次**：7 條規則，這一段不是 AI
![步驟 4：程式檢查結果](docs/tested/4-checks.png)

## 3 步驟使用
需要電腦、Python 3.9 以上，以及已經登入的 Claude Code CLI（或 Codex CLI）。不用裝其他套件。
```bash
git clone https://github.com/emilyduet/ai-theater-f46-new-year-shift.git
cd ai-theater-f46-new-year-shift
python web.py --brain claude      # 用 Codex：--brain codex
```
執行後會看到這個畫面（從這個 GitHub 重新下載一次，實際拍的）：
![安裝與啟動](docs/tested/0-install.png)

1. 打開 http://127.0.0.1:8765
2. 把名單改成你的人。「不能上的班」寫成 `除夕晚班` 或 `初三整天`，用 `、` 隔開；也可以按「讀取 CSV」，格式看 [examples/new-year.csv](examples/new-year.csv)
3. 按「排班」，看完檢查結果，再按「下載班表 CSV」

不開網頁也可以：`python roster.py examples/new-year.csv --brain claude`。
日期、班別、休息時數、每人幾班，都寫在 [roster.py](roster.py) 最上面，照你的店改。

## 測試結果
模型：Claude Code CLI 2.1.329，預設模型 Claude Opus 5.5。程式檢查 7 條規則，原始輸出都在 [examples/results](examples/results)。

| 測試 | 次數 | 結果 | 時間 |
|---|---|---|---|
| 用這個 Skill 排 | 5 次 | 5 次都第一次就全部通過 | 34～48 秒 |
| 只貼名單、不給規則，直接叫 AI 排 | 5 次 | 5 次也都通過 | 30～33 秒 |
| 故意給一份排不出來的名單（修正前） | 1 次 | AI 把那一格留空，請店長決定；程式卻叫它重排 3 次 | 93 秒 |
| 同一份名單（修正後） | 1 次 | 馬上說缺哪一班、為什麼，不用叫 AI | 不到 2 秒 |

**老實說**：6 個人的名單，直接問 AI 也排得好。這個 Skill 多給你的是「程式逐格檢查」，你不用自己一格一格對。人更多、規則更複雜時會不會排錯，我們還沒測。Codex 也還沒測。

## 踩到的坑
- **排不出來時，不要叫 AI 一直重試。** 有一班誰都不能上，AI 其實看出來了，是我們的程式逼它重排 3 次，白花 93 秒和額度。現在會先用程式檢查，排不出來就直接告訴你缺哪一班：
![名單排不出來時，直接說缺哪一班](docs/tested/5-stuck.png)
- **「自願」不等於「可以一直排他」。** 規則要寫清楚：過去六年上過 3 次以上，今年就不排。寫在 `RULES` 裡，可以改。
- **大夜班跨日，休息時間很容易算錯。** 早上 7 點下大夜班，當天的晚班只隔 8 小時，不能接，最快只能接當天的大夜班。所以這一段交給程式算。

## 也可以問它排班規則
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
打開 http://127.0.0.1:8765/ask ，點範例問題或自己打字。終端機版：`python -m employee "你的問題" --brain claude`。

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

授權：[CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/)。可以分享和修改，請標示 EmilyDuet 並附上原版連結；不可以商業使用。

Licensed under CC BY-NC 4.0 © 2026 EmilyDuet
