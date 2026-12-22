import json, unittest
from pathlib import Path
import roster as R

CSV = (Path(R.__file__).parent / "examples" / "new-year.csv").read_text(encoding="utf-8-sig")
bad = lambda s, st: [e for c in R.check(s, st) for e in c["errors"]]


class Fake:
    """先交一份錯的，再交一份對的，測「退回重排」。"""
    name = "fake"
    def __init__(self, answers): self.a, self.prompts = list(answers), []
    def answer(self, prompt, hits, handoff): self.prompts.append(prompt); return self.a.pop(0)


class T(unittest.TestCase):
    def setUp(self): self.st = R.read_staff(CSV); self.good = R.solve(self.st)

    def put(self, day, shift, who): return [{**x, "who": who} if (x["day"], x["shift"]) == (day, shift) else x for x in self.good]

    def test_example_is_solvable_and_clean(self): self.assertEqual(bad(self.good, self.st), [])

    def test_whole_day_off(self): self.assertEqual(len(next(p for p in self.st if p["name"] == "小芳")["off"]), 6)

    def test_bad_csv_is_explained(self):
        with self.assertRaises(ValueError): R.read_staff("姓名,不能上的班\n小明,星期三")

    def test_catches_unavailable(self): self.assertTrue(any("不能上" in e for e in bad(self.put("除夕", "早班", "小芳"), self.st)))

    def test_catches_hard_shift_repeat(self): self.assertTrue(any("今年又排他" in e for e in bad(self.put("除夕", "大夜班", "福伯"), self.st)))

    def test_catches_missing(self): self.assertTrue(any("沒有人" in e for e in bad(self.good[1:], self.st)))

    def test_catches_short_rest(self):
        s = [{"day": "初一", "shift": "晚班", "who": "店長"}, {"day": "初二", "shift": "早班", "who": "店長"}]
        self.assertTrue(any("只休息 8 小時" in e for e in bad(s, self.st)))

    def test_night_then_next_night_is_fine(self):
        s = [{"day": "初一", "shift": "大夜班", "who": "店長"}, {"day": "初二", "shift": "大夜班", "who": "店長"}]
        self.assertFalse(any("只休息" in e for e in bad(s, self.st)))

    def test_retry_gets_the_errors(self):
        f = Fake([json.dumps({"shifts": self.put("除夕", "大夜班", "福伯")}), json.dumps({"shifts": self.good})]); r = R.make(CSV, f)
        self.assertTrue(r["ok"]); self.assertEqual(len(r["attempts"]), 2); self.assertIn("今年又排他", f.prompts[1])

    def test_impossible_list_stops_before_calling_ai(self):
        f = Fake([])
        with self.assertRaises(ValueError) as c: R.make(CSV.replace("店長,,0,都可以", "店長,除夕大夜班,0,除夕晚上要陪家人"), f)
        self.assertIn("除夕大夜班沒有人能排", str(c.exception)); self.assertEqual(f.prompts, [])

    def test_ask_first(self): self.assertIn("福伯上了 6 次", R.ask_first(self.st)[0])


if __name__ == "__main__": unittest.main()
