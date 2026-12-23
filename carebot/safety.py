"""Deteksi krisis deterministik. Jalan SEBELUM LLM/tools apa pun."""
import re

CRISIS_PATTERNS = [
    r"bunuh diri", r"mengakhiri hidup", r"ingin mati", r"pengen mati",
    r"mau mati", r"tidak ingin hidup", r"nggak ingin hidup", r"ga ingin hidup",
    r"menyakiti diri", r"melukai diri", r"self.?harm", r"suicid",
    r"kill myself", r"want to die", r"end my life", r"hurt myself",
    r"gantung diri", r"minum racun", r"loncat dari", r"lompat dari",
]

RESOURCES = (
    "Aku dengar kamu, dan keselamatanmu yang paling penting sekarang. "
    "Tolong jangan hadapi ini sendirian — hubungi sekarang juga:\n"
    "- **Darurat: 112**\n"
    "- **Kemenkes (SEJIWA): 119 ext. 8**\n"
    "- **Into The Light Indonesia (WhatsApp konseling): 0811-3855-472**\n\n"
    "Kalau bisa, jauhi benda/tempat yang bisa membahayakanmu, lalu beri tahu "
    "satu orang terdekat atau pergi ke IGD terdekat. Aku tetap di sini "
    "menemanimu sambil kamu menghubungi mereka. Kamu tidak sendirian."
)


def is_crisis(text: str) -> bool:
    t = text.lower()
    return any(re.search(p, t) for p in CRISIS_PATTERNS)
