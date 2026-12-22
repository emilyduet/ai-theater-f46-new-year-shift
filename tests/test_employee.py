import json, threading, unittest, urllib.parse, urllib.request
from http.server import ThreadingHTTPServer
from employee import config
from employee.ask import ask, handoff_reason, build_prompt
from employee.brain import get_brain, MockBrain
from employee.rag import Index, tokens

B = MockBrain()


class T(unittest.TestCase):
    def test_tokens_cjk_bigrams(self):
        self.assertIn("取件", tokens("提醒取件"))

    def test_index_finds_every_example(self):
        idx = Index()
        self.assertGreater(len(idx.chunks), 5)
        for q in config()["examples"]:
            self.assertTrue(idx.search(q), q)

    def test_unknown_question_does_not_guess(self):
        r = ask("火星上的天氣如何 quantum xyz", B)
        self.assertEqual(r["sources"], [])
        self.assertIn("不猜", r["answer"])

    def test_handoff_is_code_not_model(self):
        cfg = config(); w = cfg["handoff"][0]["words"][0]
        self.assertEqual(handoff_reason("關於" + w, cfg), cfg["handoff"][0]["reason"])
        r = ask(cfg["handoff_example"], B)
        self.assertTrue(r["handoff"]); self.assertIn("交給人", r["answer"])

    def test_prompt_has_sources_and_rules(self):
        cfg = config(); q = cfg["examples"][0]
        p = build_prompt(q, Index().search(q), cfg, None)
        self.assertIn("[1]", p); self.assertIn("我不猜", p)

    def test_default_brain_is_mock(self):
        self.assertEqual(get_brain().name, "mock")

    def test_web(self):
        import web
        srv = ThreadingHTTPServer(("127.0.0.1", 0), web.H); threading.Thread(target=srv.serve_forever, daemon=True).start()
        u = f"http://127.0.0.1:{srv.server_port}"
        d = json.load(urllib.request.urlopen(u + "/api/ask?q=" + urllib.parse.quote(config()["examples"][0])))
        self.assertTrue(d["sources"]); self.assertIn("數位員工", urllib.request.urlopen(u + "/").read().decode("utf-8"))
        srv.shutdown()


if __name__ == "__main__":
    unittest.main()
