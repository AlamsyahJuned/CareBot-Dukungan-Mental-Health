"""CLI CareBot Agent. Jalankan: python cli.py  (atau: python cli.py --demo)"""
import sys

from carebot import CareBotAgent

DEMO = [
    "aku cemas banget dan susah tidur akhir-akhir ini",
    "mood: cemas 4",
    "jurnal: hari ini deadline menumpuk, tapi aku sempat jalan sore",
    "ringkasan",
]


def main():
    agent = CareBotAgent()
    if "--demo" in sys.argv:
        for msg in DEMO:
            print(f"\nKamu: {msg}\nCareBot: {agent.chat(msg)}")
            print("  trace:", [t.get("tool", t["step"]) for t in agent.last_trace])
        return
    print("🌸 CareBot Agent — ketik 'bantuan' untuk menu, 'keluar' untuk berhenti.")
    while True:
        try:
            msg = input("\nKamu: ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if msg.lower() in ("keluar", "exit", "quit"):
            break
        print(f"CareBot: {agent.chat(msg)}")


if __name__ == "__main__":
    main()
