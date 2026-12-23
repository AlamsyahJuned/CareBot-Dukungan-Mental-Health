"""CareBot Agent: loop plan -> act (tools) -> observe -> respond.

Beda dari versi lama (LangChain ReAct + Replicate, satu tool per giliran):
- Planner lokal memilih BEBERAPA tools sekaligus sesuai kebutuhan
  (mis. cemas + susah tidur = pernapasan + grounding + tips tidur).
- Memori persisten: jurnal & mood tersimpan, bisa diringkas.
- Safety krisis deterministik jalan sebelum apa pun.
- LLM opsional (OpenAI-compatible) hanya memperhalus bahasa;
  tanpa API key agent tetap berfungsi penuh.
"""
import re

from . import safety, tools
from .llm import LLM
from .memory import Memory

INTENTS = [
    (r"cemas|gelisah|panik|deg.?degan|overthinking|khawatir", ["teknik_pernapasan", "grounding_54321"]),
    (r"stres|stress|tegang|pusing|lelah|capek|burnout", ["teknik_pernapasan", "relaksasi_otot"]),
    (r"tidur|insomnia|begadang|ngantuk", ["tips_tidur", "teknik_pernapasan"]),
    (r"sedih|menangis|nangis|galau|kecewa|patah hati", ["kerangka_jurnal", "grounding_54321"]),
    (r"marah|kesal|emosi|jengkel", ["teknik_pernapasan", "kerangka_jurnal"]),
    (r"jurnal|refleksi|menulis|curhat", ["kerangka_jurnal"]),
    (r"napas|pernapasan|tenang|relaksasi|meditasi", ["teknik_pernapasan"]),
    (r"grounding|fokus|hadir|mindful", ["grounding_54321"]),
]

OPENERS = [
    (r"cemas|gelisah|panik", "Wajar merasa cemas, terima kasih sudah cerita. Kita pelankan dulu sama-sama ya."),
    (r"sedih|menangis|nangis|galau", "Aku dengar kamu. Sedih itu berat, dan kamu tidak harus menanggungnya sendiri."),
    (r"stres|stress|capek|lelah", "Kedengarannya harimu berat. Istirahat sebentar itu bukan malas, itu perlu."),
    (r"tidur|insomnia", "Susah tidur memang menguras tenaga. Kita coba tenangkan badan dan pikiran dulu."),
    (r"marah|kesal|emosi", "Marah itu sinyal, bukan kesalahan. Kita beri ruang dulu sebelum bertindak."),
]


class CareBotAgent:
    def __init__(self, memory_path: str = "carebot_memory.json", llm: LLM | None = None):
        self.memory = Memory(memory_path)
        self.llm = llm or LLM()
        self.history: list[dict] = []
        self.last_trace: list[dict] = []

    # --- planner ---------------------------------------------------------
    def plan(self, text: str) -> list[str]:
        t = text.lower()
        chosen: list[str] = []
        for pattern, tool_names in INTENTS:
            if re.search(pattern, t):
                for name in tool_names:
                    if name not in chosen:
                        chosen.append(name)
        return chosen[:3]  # maks 3 tools per giliran, tidak membanjiri user

    # --- loop utama ------------------------------------------------------
    def chat(self, text: str) -> str:
        text = (text or "").strip()
        self.last_trace = []
        if not text:
            return "Halo, aku CareBot. Cerita saja apa yang kamu rasakan, atau ketik 'bantuan'."

        # 1) SAFETY dulu, tanpa kecuali
        if safety.is_crisis(text):
            self.last_trace.append({"step": "safety", "result": "crisis_resources"})
            return self._finish(text, safety.RESOURCES)

        low = text.lower()

        # 2) Perintah memori
        if low.startswith("jurnal:"):
            entry = self.memory.add_journal(text.split(":", 1)[1])
            self.last_trace.append({"step": "tool", "tool": "simpan_jurnal", "result": entry["at"]})
            return self._finish(text, "Jurnalmu sudah kusimpan. Menuliskan perasaan itu langkah berani — "
                                      "bagaimana rasanya setelah ditulis?")
        if low.startswith("mood:"):
            m = re.match(r"mood:\s*([a-zA-Z ]+?)(?:\s+(\d{1,2}))?$", low)
            if m:
                label, score = m.group(1).strip(), int(m.group(2)) if m.group(2) else None
                self.memory.add_mood(label, score)
                self.last_trace.append({"step": "tool", "tool": "catat_mood", "result": label})
                return self._finish(text, f"Mood '{label}'" + (f" skor {score}/10" if score else "") +
                                          " sudah kucatat. Mau coba satu teknik menenangkan?")
        if any(k in low for k in ("ringkasan", "perkembangan", "catatanku", "riwayat")):
            self.last_trace.append({"step": "tool", "tool": "ringkasan_memori"})
            return self._finish(text, self.memory.summary())
        if low in ("bantuan", "help", "menu"):
            return self._finish(text, "Aku bisa membantu:\n"
                                      "- Cerita perasaanmu (cemas, sedih, stres, susah tidur...)\n"
                                      "- 'jurnal: isi jurnalmu' untuk menyimpan jurnal\n"
                                      "- 'mood: cemas 4' untuk mencatat mood (skor 1-10)\n"
                                      "- 'ringkasan' untuk melihat perkembangan catatanmu\n"
                                      "- Minta 'pernapasan', 'grounding', atau 'tips tidur'")

        # 3) PLAN -> ACT: jalankan tools terpilih
        planned = self.plan(text)
        observations = []
        for name in planned:
            fn = tools.TOOLS[name]
            arg = "478" if (name == "teknik_pernapasan" and "tidur" in low) else \
                  (text[:40] if name == "kerangka_jurnal" else None)
            result = fn(arg) if arg else fn()
            observations.append(result)
            self.last_trace.append({"step": "tool", "tool": name})

        # 4) RESPOND: LLM memperhalus bila ada, kalau tidak pakai lokal
        opener = next((msg for pat, msg in OPENERS if re.search(pat, low)),
                      "Terima kasih sudah cerita, aku di sini mendengarkan.")
        local = opener
        if observations:
            local += "\n\n" + "\n\n".join(observations)
            local += "\n\nCoba satu dulu pelan-pelan, lalu ceritakan bagaimana rasanya."
        else:
            local += ("\n\nBoleh ceritakan lebih lanjut? Misalnya sejak kapan terasa, "
                      "dan apa yang paling mengganggumu saat ini. Kalau mau, aku bisa "
                      "pandukan pernapasan, grounding, atau jurnal refleksi.")

        llm_reply = self.llm.reply(self.history, text, "\n\n".join(observations))
        return self._finish(text, llm_reply or local)

    def _finish(self, user_text: str, reply: str) -> str:
        self.history.append({"role": "user", "content": user_text})
        self.history.append({"role": "assistant", "content": reply})
        return reply
