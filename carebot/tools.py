"""Tools coping CareBot. Murni fungsi, tanpa dependensi eksternal."""


def teknik_pernapasan(jenis: str = "kotak") -> str:
    jenis = (jenis or "kotak").lower()
    if "478" in jenis or "4-7-8" in jenis:
        return ("Teknik Pernapasan 4-7-8:\n"
                "1. Tarik napas lewat hidung (4 detik).\n"
                "2. Tahan napas (7 detik).\n"
                "3. Hembuskan perlahan lewat mulut (8 detik).\n"
                "Ulangi 3-4 siklus. Berhenti kalau pusing.")
    return ("Teknik Pernapasan Kotak (Box Breathing):\n"
            "1. Tarik napas perlahan (4 detik).\n"
            "2. Tahan napas (4 detik).\n"
            "3. Hembuskan napas perlahan (4 detik).\n"
            "4. Tahan lagi (4 detik).\n"
            "Ulangi siklus ini 3-5 kali, bahu rileks, rahang tidak dikatupkan.")


def grounding_54321() -> str:
    return ("Grounding 5-4-3-2-1, sebutkan pelan-pelan:\n"
            "- 5 hal yang kamu LIHAT\n- 4 hal yang bisa kamu SENTUH\n"
            "- 3 suara yang kamu DENGAR\n- 2 bau yang kamu CIUM\n"
            "- 1 rasa di mulutmu / satu napas dalam\n"
            "Ini membantu otak kembali ke momen sekarang.")


def kerangka_jurnal(topik: str = "perasaanmu") -> str:
    return (f"Kerangka jurnal untuk '{topik}':\n"
            "1. Apa yang memicu perasaan ini hari ini?\n"
            "2. Bagaimana reaksi fisik tubuhmu?\n"
            "3. Pikiran apa yang paling sering muncul?\n"
            "4. Apa satu hal kecil yang bisa kamu lakukan sekarang untuk jeda?\n"
            "Tulis bebas saja, tidak ada jawaban salah. "
            "Kirim dengan awalan 'jurnal:' kalau mau kusimpan.")


def relaksasi_otot() -> str:
    return ("Relaksasi otot progresif singkat:\n"
            "1. Kepalkan tangan kuat-kuat 5 detik, lalu lepas. Rasakan bedanya.\n"
            "2. Angkat bahu ke telinga 5 detik, lalu jatuhkan.\n"
            "3. Kerutkan wajah 5 detik, lalu rilekskan.\n"
            "4. Kencangkan kaki 5 detik, lalu lepas.\n"
            "Tarik napas pelan di antara tiap langkah.")


def tips_tidur() -> str:
    return ("Untuk tidur yang lebih nyenyak malam ini:\n"
            "- Matikan layar 30-60 menit sebelum tidur, redupkan lampu.\n"
            "- Tulis daftar kekhawatiran di kertas supaya otak berhenti memutarnya.\n"
            "- Kamar sejuk dan gelap; bangun di jam yang sama tiap hari.\n"
            "- Hindari kafein setelah jam 14.00 dan tidur siang panjang.\n"
            "Kalau pikiran ramai di kasur, coba pernapasan 4-7-8.")


TOOLS = {
    "teknik_pernapasan": teknik_pernapasan,
    "grounding_54321": grounding_54321,
    "kerangka_jurnal": kerangka_jurnal,
    "relaksasi_otot": relaksasi_otot,
    "tips_tidur": tips_tidur,
}
