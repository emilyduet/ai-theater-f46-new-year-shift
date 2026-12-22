# EmilyDuet｜https://github.com/emilyduet/ai-theater-f46-new-year-shift｜CC BY-NC 4.0，分享請標示出處、不可商用
"""排班：AI 排、程式檢查、有錯就把錯誤丟回去重排。 / AI drafts the roster, plain code checks it, errors go back for a retry.

    python roster.py examples/new-year.csv --brain claude      # 在終端機排一次
    python web.py --brain claude                               # 用網頁排
換成你的店：改下面的 DAYS、SHIFTS、RULES，再換一份 CSV。
"""
import argparse, csv, io, json, random, sys, time
from pathlib import Path

DAYS = ["除夕", "初一", "初二", "初三", "初四", "初五", "初六"]
SHIFTS = {"早班": (7, 15), "晚班": (15, 23), "大夜班": (23, 31)}          # 開始、結束（31＝隔天 7 點）
RULES = {"rest_hours": 11, "min_shifts": 3, "max_shifts": 4, "max_nights": 2, "hard_shift": ["除夕", "大夜班"], "hard_repeat": 3}


def read_staff(text):
    """CSV：姓名,不能上的班,過去六年除夕大夜次數,備註。「初三整天」＝那天三班都不行。"""
    staff = []
    for r in csv.DictReader(io.StringIO(text.strip())):
        off = set()
        for w in filter(None, (x.strip() for x in (r.get("不能上的班") or "").replace("，", "、").split("、"))):
            day = next((d for d in DAYS if w.startswith(d)), None); rest = w[len(day):] if day else ""
            if not day or rest not in (*SHIFTS, "整天"): raise ValueError(f"看不懂「{w}」，請寫成「除夕晚班」或「初三整天」")
            off |= {(day, s) for s in (SHIFTS if rest == "整天" else [rest])}
        staff.append({"name": r["姓名"].strip(), "off": off, "hard": int(r.get("過去六年除夕大夜次數") or 0), "note": (r.get("備註") or "").strip()})
    if not staff: raise ValueError("名單是空的")
    return staff


def check(shifts, staff):
    """逐格檢查。回傳 [{rule, ok, errors}]。這一段是程式，不是 AI。"""
    by = {p["name"]: p for p in staff}; cell = {}; e = {k: [] for k in ("每一班都有人", "沒排到不能來的時間", "一個人一天只上一班", f"兩班之間休息滿 {RULES['rest_hours']} 小時", f"每人 {RULES['min_shifts']}～{RULES['max_shifts']} 班", f"大夜班每人最多 {RULES['max_nights']} 班", "除夕大夜沒有連年排同一個人")}
    k = list(e)
    for x in shifts:
        key = (x.get("day"), x.get("shift"))
        if key[0] not in DAYS or key[1] not in SHIFTS or x.get("who") not in by: e[k[0]].append(f"看不懂這一格：{x}"); continue
        if key in cell: e[k[0]].append(f"{key[0]}{key[1]}排了兩次")
        cell[key] = x["who"]
    e[k[0]] += [f"{d}{s}沒有人" for d in DAYS for s in SHIFTS if (d, s) not in cell]
    for p in staff:
        n = p["name"]; mine = [(DAYS.index(d), s) for (d, s), w in cell.items() if w == n]; mine.sort(key=lambda m: m[0] * 24 + SHIFTS[m[1]][0])
        e[k[1]] += [f"{n}：{DAYS[d]}{s}不能上" for d, s in mine if (DAYS[d], s) in p["off"]]
        for (d1, s1), (d2, s2) in zip(mine, mine[1:]):
            if d1 == d2: e[k[2]].append(f"{n}：{DAYS[d1]}上了兩班"); continue
            gap = d2 * 24 + SHIFTS[s2][0] - d1 * 24 - SHIFTS[s1][1]
            if gap < RULES["rest_hours"]: e[k[3]].append(f"{n}：{DAYS[d1]}{s1}接{DAYS[d2]}{s2}，只休息 {gap} 小時")
        if not RULES["min_shifts"] <= len(mine) <= RULES["max_shifts"]: e[k[4]].append(f"{n}排了 {len(mine)} 班")
        nights = sum(s == "大夜班" for _, s in mine)
        if nights > RULES["max_nights"]: e[k[5]].append(f"{n}排了 {nights} 個大夜班")
    w = cell.get(tuple(RULES["hard_shift"]))
    if w in by and by[w]["hard"] >= RULES["hard_repeat"]: e[k[6]].append(f"{w}過去六年已經上了 {by[w]['hard']} 次，今年又排他")
    return [{"rule": r, "ok": not v, "errors": v} for r, v in e.items()]


def ask_first(staff):
    """同一個人扛太多次辛苦的班：停下來，請店長去問。只列數字，不猜原因。"""
    d, s = RULES["hard_shift"]
    return [f"過去六年，{p['name']}上了 {p['hard']} 次{d}{s}，其他人最多 {max((q['hard'] for q in staff if q is not p), default=0)} 次。請店長先問本人。" for p in staff if p["hard"] >= RULES["hard_repeat"]]


def nobody_can(staff):
    """先看有沒有「誰都不能上」的班。有的話不用叫 AI，直接告訴店長缺哪一班、為什麼。"""
    out = []
    for d in DAYS:
        for s in SHIFTS:
            tired = [f"{p['name']}已經上過 {p['hard']} 次" for p in staff if [d, s] == RULES["hard_shift"] and p["hard"] >= RULES["hard_repeat"] and (d, s) not in p["off"]]
            if sum((d, s) in p["off"] for p in staff) + len(tired) == len(staff):
                out.append(f"{d}{s}沒有人能排" + (f"（{'、'.join(tired)}。要不要再請本人，由店長當面問）" if tired else "") + "。請問問誰能調整，或找人支援。")
    return out


def prompt(staff, last=None, errors=None):
    root = Path(__file__).parent; book = "\n\n".join(f.read_text(encoding="utf-8") for f in sorted((root / "knowledge").glob("*.md")))
    people = "\n".join(f"- {p['name']}：不能上＝{'、'.join(d + s for d in DAYS for s in SHIFTS if (d, s) in p['off']) or '沒有'}；過去六年除夕大夜 {p['hard']} 次；備註：{p['note'] or '無'}" for p in staff)
    d, s = RULES["hard_shift"]
    fix = f"\n\n你上一次排的班表：\n{json.dumps(last, ensure_ascii=False)}\n\n程式檢查出這些錯，請修正後輸出完整的新班表：\n" + "\n".join("- " + x for x in errors) if errors else ""
    return f"""{(root / 'SKILL.md').read_text(encoding='utf-8')}

{book}

請排 {DAYS[0]}到{DAYS[-1]}的班表，每一班剛好一個人，共 {len(DAYS) * len(SHIFTS)} 班。不要使用工具，不要寫檔案。
日期：{'、'.join(DAYS)}。班別：早班 7–15 點、晚班 15–23 點、大夜班 23 點–隔天 7 點。
這次的規則（和手冊不同時，以這裡為準）：
- 一個人一天最多一班，兩班之間至少休息 {RULES['rest_hours']} 小時。
- 每個人 {RULES['min_shifts']} 到 {RULES['max_shifts']} 班，大夜班每人最多 {RULES['max_nights']} 班。
- {d}{s}：過去六年上過 {RULES['hard_repeat']} 次以上的人，今年不能再排。
員工：
{people}{fix}

只輸出 JSON，不要其他文字：
{{"shifts":[{{"day":"{DAYS[0]}","shift":"早班","who":"姓名","why":"理由，12 字以內"}}]}}"""


def solve(staff, seed=0):
    """不用 AI 的硬算法（mock 模式和測試用）：只求合規，不會寫理由。"""
    rnd = random.Random(seed); cells = [(d, s) for d in DAYS for s in SHIFTS]; out = {}; steps = [0]
    abs_h = lambda c: DAYS.index(c[0]) * 24 + SHIFTS[c[1]][0]
    def ok(p, c):
        mine = [k for k, w in out.items() if w == p["name"]]
        if c in p["off"] or len(mine) >= RULES["max_shifts"] or (list(c) == RULES["hard_shift"] and p["hard"] >= RULES["hard_repeat"]): return False
        if c[1] == "大夜班" and sum(k[1] == "大夜班" for k in mine) >= RULES["max_nights"]: return False
        return all(k[0] != c[0] and abs(abs_h(c) - abs_h(k)) - 8 >= RULES["rest_hours"] for k in mine)
    def go(i):
        steps[0] += 1
        if steps[0] > 200000: return False
        if i == len(cells): return all(sum(w == p["name"] for w in out.values()) >= RULES["min_shifts"] for p in staff)
        ps = [p for p in staff if ok(p, cells[i])]; rnd.shuffle(ps); ps.sort(key=lambda p: sum(w == p["name"] for w in out.values()))
        for p in ps:
            out[cells[i]] = p["name"]
            if go(i + 1): return True
            del out[cells[i]]
        return False
    return [{"day": d, "shift": s, "who": out[(d, s)], "why": "程式硬算，沒有理由"} for d, s in cells] if go(0) else None


def make(text, brain, tries=3):
    """排班主流程：AI 排 → 程式檢查 → 有錯就退回重排，最多 tries 次。"""
    staff = read_staff(text); t0 = time.time(); log, last, errs = [], None, None
    stuck = nobody_can(staff)
    if stuck: raise ValueError("".join(stuck))
    for _ in range(tries):
        if brain.name == "mock":
            last = solve(staff)
            if last is None: raise ValueError("這份名單排不出合規的班表：請放寬「不能上的班」或增加人手")
        else:
            raw = brain.answer(prompt(staff, last, errs), [], None)
            try: last = json.loads(raw[raw.index("{"): raw.rindex("}") + 1])["shifts"]
            except (ValueError, KeyError, TypeError): errs = ["輸出不是正確的 JSON"]; log.append({"errors": errs}); last = []; continue
        checks = check(last, staff); errs = [x for c in checks for x in c["errors"]]; log.append({"errors": errs})
        if not errs: break
    checks = check(last, staff)
    count = [{"name": p["name"], "total": sum(x.get("who") == p["name"] for x in last), "nights": sum(x.get("who") == p["name"] and x.get("shift") == "大夜班" for x in last)} for p in staff]
    return {"days": DAYS, "shift_names": list(SHIFTS), "shifts": last, "checks": checks, "ok": all(c["ok"] for c in checks), "attempts": log, "count": count, "ask_first": ask_first(staff), "seconds": round(time.time() - t0, 1), "brain": brain.name}


if __name__ == "__main__":
    from employee.brain import get_brain
    p = argparse.ArgumentParser(); p.add_argument("csv"); p.add_argument("--brain", default="mock"); p.add_argument("--json", help="把完整結果存成 JSON"); a = p.parse_args(); sys.stdout.reconfigure(encoding="utf-8")
    r = make(Path(a.csv).read_text(encoding="utf-8-sig"), get_brain(a.brain))
    who = {(x["day"], x["shift"]): x["who"] for x in r["shifts"]}
    print("\t" + "\t".join(DAYS)); [print(s + "\t" + "\t".join(who.get((d, s), "－") for d in DAYS)) for s in SHIFTS]; print()
    for c in r["checks"]: print("✅" if c["ok"] else "❌", c["rule"], "；".join(c["errors"]))
    for x in r["ask_first"]: print("✋", x)
    print(f"\n排了 {len(r['attempts'])} 次，花 {r['seconds']} 秒（{r['brain']}）")
    if a.json: Path(a.json).write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
