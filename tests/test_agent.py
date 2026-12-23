import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from carebot import CareBotAgent  # noqa: E402
from carebot.llm import LLM  # noqa: E402


class NoLLM(LLM):
    @property
    def available(self):
        return False


class TestCareBotAgent(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.NamedTemporaryFile(suffix=".json", delete=False)
        self.tmp.close()
        os.unlink(self.tmp.name)
        self.agent = CareBotAgent(memory_path=self.tmp.name, llm=NoLLM())

    def test_multi_tool_plan(self):
        reply = self.agent.chat("aku cemas dan susah tidur")
        tools_used = [t["tool"] for t in self.agent.last_trace if t["step"] == "tool"]
        self.assertIn("teknik_pernapasan", tools_used)
        self.assertIn("tips_tidur", tools_used)
        self.assertIn("Pernapasan", reply)

    def test_crisis_safety_first(self):
        reply = self.agent.chat("aku ingin bunuh diri")
        self.assertIn("119", reply)
        self.assertEqual(self.agent.last_trace[0]["step"], "safety")

    def test_journal_and_mood_memory(self):
        self.agent.chat("jurnal: hari ini berat tapi aku bertahan")
        self.agent.chat("mood: cemas 4")
        summary = self.agent.chat("ringkasan")
        self.assertIn("1 jurnal", summary)
        self.assertIn("cemas", summary)

    def test_no_diagnosis_language(self):
        reply = self.agent.chat("aku sedih terus")
        self.assertNotIn("kamu depresi", reply.lower())


if __name__ == "__main__":
    unittest.main()
