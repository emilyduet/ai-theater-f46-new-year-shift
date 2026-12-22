"""極簡 RAG：把 knowledge/*.md 依「## 標題」切段，用中文二字詞＋英文單字的 BM25 找相關段落。純標準函式庫。
Minimal RAG: split knowledge/*.md by '## ' headings, rank with BM25 over CJK bigrams + words. Stdlib only."""
import math, re
from collections import Counter
from . import ROOT


def tokens(text):
    text = text.lower()
    out = re.findall(r"[a-z0-9]+", text)
    for run in re.findall(r"[\u4e00-\u9fff]+", text):
        out += [run[i:i+2] for i in range(len(run)-1)] or [run]
    return out


def load(folder=None):
    folder = folder or ROOT / "knowledge"; chunks = []
    for f in sorted(folder.glob("*.md")):
        doc = f.read_text(encoding="utf-8"); title_doc = (re.search(r"^# (.+)$", doc, re.M) or [None, f.stem])[1]
        for part in re.split(r"\n(?=## )", doc):
            m = re.match(r"## (.+)\n", part)
            if not m: continue
            body = part[m.end():].strip()
            if body:
                chunks.append({"doc": f.name, "title": f"{title_doc}｜{m[1].strip()}", "text": body})
    return chunks


class Index:
    def __init__(self, chunks=None, k1=1.4, b=0.75):
        self.chunks = chunks if chunks is not None else load()
        self.toks = [tokens(c["title"] + " " + c["text"]) for c in self.chunks]
        self.avg = sum(map(len, self.toks)) / max(1, len(self.toks)); self.k1, self.b = k1, b
        df = Counter(t for ts in self.toks for t in set(ts)); n = len(self.toks)
        self.idf = {t: math.log(1 + (n - d + .5) / (d + .5)) for t, d in df.items()}

    def search(self, q, k=4, min_score=1.0):
        qt = tokens(q); res = []
        for c, ts in zip(self.chunks, self.toks):
            tf = Counter(ts); s = 0.0
            for t in qt:
                if t in tf:
                    s += self.idf[t] * tf[t] * (self.k1 + 1) / (tf[t] + self.k1 * (1 - self.b + self.b * len(ts) / self.avg))
            if s >= min_score: res.append({**c, "score": round(s, 2)})
        return sorted(res, key=lambda r: -r["score"])[:k]
