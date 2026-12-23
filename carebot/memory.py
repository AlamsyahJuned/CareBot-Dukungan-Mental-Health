"""Memori persisten CareBot: jurnal, mood, profil. JSON lokal, tanpa server."""
import json
import os
from collections import Counter
from datetime import datetime, timezone


class Memory:
    def __init__(self, path: str = "carebot_memory.json"):
        self.path = path
        self.data = {"journal": [], "mood": [], "profile": {}}
        if os.path.exists(path):
            try:
                with open(path, encoding="utf-8") as f:
                    self.data.update(json.load(f))
            except (json.JSONDecodeError, OSError):
                pass

    def _save(self):
        tmp = self.path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(self.data, f, ensure_ascii=False, indent=2)
        os.replace(tmp, self.path)

    @staticmethod
    def _now() -> str:
        return datetime.now(timezone.utc).isoformat(timespec="seconds")

    def add_journal(self, text: str) -> dict:
        entry = {"at": self._now(), "text": text.strip()}
        self.data["journal"].append(entry)
        self._save()
        return entry

    def add_mood(self, label: str, score: int | None = None) -> dict:
        entry = {"at": self._now(), "label": label.strip().lower(), "score": score}
        self.data["mood"].append(entry)
        self._save()
        return entry

    def set_profile(self, key: str, value: str):
        self.data["profile"][key] = value
        self._save()

    def summary(self) -> str:
        j, m = self.data["journal"], self.data["mood"]
        if not j and not m:
            return "Belum ada jurnal/mood tercatat. Mulai dengan 'jurnal: ...' atau 'mood: cemas 4'."
        lines = [f"Catatanmu: {len(j)} jurnal, {len(m)} catatan mood."]
        if m:
            top = Counter(e["label"] for e in m).most_common(3)
            lines.append("Mood tersering: " + ", ".join(f"{k} ({v}x)" for k, v in top) + ".")
            scores = [e["score"] for e in m if e.get("score")]
            if scores:
                lines.append(f"Rata-rata skor mood: {sum(scores)/len(scores):.1f}/10 "
                             f"(terakhir {scores[-1]}/10).")
        if j:
            lines.append(f"Jurnal terakhir: \"{j[-1]['text'][:120]}\"")
        return "\n".join(lines)
