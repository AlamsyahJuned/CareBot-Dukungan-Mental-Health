"""LLM opsional lewat API OpenAI-compatible (OpenRouter/Ollama/dll).

Tanpa API key, CareBot tetap jalan penuh dengan planner + tools lokal.
Env: CAREBOT_LLM_BASE_URL, CAREBOT_LLM_API_KEY, CAREBOT_LLM_MODEL.
"""
import json
import os
import urllib.request

SYSTEM = (
    "Kamu CareBot, pendamping dukungan mental health berbahasa Indonesia yang "
    "empatik, hangat, dan ringkas. Dengarkan, validasi perasaan, beri saran "
    "coping sederhana. JANGAN mendiagnosis, jangan memberi label penyakit, "
    "jangan menggantikan profesional. Utamakan keamanan."
)


class LLM:
    def __init__(self):
        self.base = os.getenv("CAREBOT_LLM_BASE_URL", "").rstrip("/")
        self.key = os.getenv("CAREBOT_LLM_API_KEY", "")
        self.model = os.getenv("CAREBOT_LLM_MODEL", "")

    @property
    def available(self) -> bool:
        return bool(self.base and self.model)

    def reply(self, history: list[dict], user_text: str, tool_notes: str = "") -> str | None:
        if not self.available:
            return None
        messages = [{"role": "system", "content": SYSTEM}]
        messages += history[-10:]
        content = user_text
        if tool_notes:
            content += f"\n\n[Catatan tools yang sudah dijalankan agent]\n{tool_notes}"
        messages.append({"role": "user", "content": content})
        body = json.dumps({"model": self.model, "messages": messages,
                           "temperature": 0.6, "max_tokens": 500}).encode()
        req = urllib.request.Request(
            f"{self.base}/chat/completions", data=body,
            headers={"Content-Type": "application/json",
                     **({"Authorization": f"Bearer {self.key}"} if self.key else {})})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                data = json.load(r)
            return data["choices"][0]["message"]["content"].strip()
        except Exception:
            return None  # fallback ke jawaban lokal, jangan crash
