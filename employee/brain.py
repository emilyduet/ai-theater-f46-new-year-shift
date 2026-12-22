"""大腦 / Brain.  The answer is written by a CLI you are already subscribed to and logged in to:

  claude  - Claude Code CLI  (`claude -p`)   需要 Claude 訂閱並已登入 / needs a Claude plan, logged in
  codex   - OpenAI Codex CLI (`codex exec`)  需要 ChatGPT 訂閱並已登入 / needs a ChatGPT plan, logged in
  mock    - 離線測試用：只摘錄手冊原文，不生成 / offline, extractive only (for tests and trying the UI)

No API keys are read or stored by this project. 本專案不讀取、不儲存任何金鑰。
"""
import os, shutil, subprocess


class MockBrain:
    name = "mock"

    def answer(self, prompt, hits, handoff):
        if not hits:
            return "手冊裡沒有這件事，我不猜。請直接問負責的人。"
        top = hits[0]
        sents = [s for s in top["text"].replace("\n", " ").split("。") if s.strip()][:2]
        out = f"依手冊〈{top['title']}〉[1]：" + "。".join(sents) + "。"
        if handoff:
            out += f"\n\n⚠ 這件事涉及「{handoff}」，我不自己決定，請交給人處理。"
        return out


class _CLI:
    exe_name = ""; args = []

    def __init__(self):
        self.exe = shutil.which(self.exe_name)
        if not self.exe:
            raise RuntimeError(f"找不到 {self.exe_name} CLI。請先安裝並登入（見 README）。/ {self.exe_name} CLI not found; install and log in first.")

    def answer(self, prompt, hits, handoff):
        r = subprocess.run([self.exe, *self.args], input=prompt, capture_output=True, text=True,
                           encoding="utf-8", timeout=int(os.environ.get("EMPLOYEE_TIMEOUT", "300")))
        if r.returncode != 0:
            raise RuntimeError(f"{self.exe_name} 執行失敗（是否已登入？）/ failed (logged in?): {r.stderr.strip()[-400:]}")
        return r.stdout.strip()


class ClaudeCLI(_CLI):
    name = "claude"; exe_name = "claude"; args = ["-p", "--output-format", "text"]


class CodexCLI(_CLI):
    name = "codex"; exe_name = "codex"; args = ["exec", "--skip-git-repo-check", "-s", "read-only", "-"]


BRAINS = {"claude": ClaudeCLI, "codex": CodexCLI, "mock": MockBrain}


def get_brain(name=None):
    name = (name or os.environ.get("EMPLOYEE_BRAIN") or "mock").lower()
    if name not in BRAINS:
        raise ValueError(f"brain must be one of {sorted(BRAINS)}")
    return BRAINS[name]()
