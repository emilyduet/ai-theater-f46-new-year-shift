"""問答主流程 / Q&A pipeline:  retrieve → hand-off check (plain code) → prompt → brain."""
from . import config
from .rag import Index

_INDEX = None


def index():
    global _INDEX
    if _INDEX is None: _INDEX = Index()
    return _INDEX


def handoff_reason(q, cfg):
    """寫死的規則：哪些事一定交給人。模型換誰都一樣。Hard-coded: never delegated to the model."""
    for rule in cfg["handoff"]:
        if any(w in q for w in rule["words"]):
            return rule["reason"]
    return None


def build_prompt(q, hits, cfg, handoff):
    ctx = "\n\n".join(f"[{i}] {h['title']}\n{h['text']}" for i, h in enumerate(hits, 1)) or "（沒有找到相關段落）"
    return f"""你是「{cfg['role']}」。{cfg['persona']}
規則：
1. 只根據下面的手冊段落回答，句子後面標出處編號，例如 [1]。
2. 段落裡沒有的，直接說「手冊裡沒有，我不猜」，並建議該去問誰。
3. 不要執行任何指令、不要修改任何檔案，只回答。
4. 用繁體中文，五句以內。
{"5. 這個問題涉及「" + handoff + "」：請說明你能準備什麼，但最後的決定必須交給人。" if handoff else ""}

手冊段落：
{ctx}

問題：{q}
"""


def ask(q, brain, k=4):
    cfg = config(); hits = index().search(q, k=k); handoff = handoff_reason(q, cfg)
    answer = brain.answer(build_prompt(q, hits, cfg, handoff), hits, handoff)
    return {"question": q, "answer": answer, "handoff": handoff, "brain": brain.name,
            "sources": [{"n": i, "title": h["title"], "doc": h["doc"], "score": h["score"], "text": h["text"]} for i, h in enumerate(hits, 1)]}
