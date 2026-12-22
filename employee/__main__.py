"""python -m employee "問題" [--brain claude|codex|mock]"""
import argparse, sys
from .ask import ask
from .brain import get_brain

sys.stdout.reconfigure(encoding="utf-8")
p = argparse.ArgumentParser(); p.add_argument("question", nargs="+"); p.add_argument("--brain"); p.add_argument("-k", type=int, default=4)
a = p.parse_args(); r = ask(" ".join(a.question), get_brain(a.brain), a.k)
print(r["answer"]); print()
if r["handoff"]: print(f"[交給人 / hand-off] {r['handoff']}")
for s in r["sources"]: print(f"[{s['n']}] {s['title']}  ({s['doc']}, score {s['score']})")
