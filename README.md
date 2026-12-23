# CareBot — Dukungan Mental Health (AI Agent v2)

CareBot adalah AI agent pendamping dukungan mental health berbahasa Indonesia:
mendengarkan, memvalidasi perasaan, dan menjalankan tools coping yang tepat.
Bukan pengganti profesional, tidak mendiagnosis.

## Upgrade dari v1

| Aspek | v1 | v2 (agent) |
|---|---|---|
| Otak | LangChain ReAct + Replicate Llama-3-8B (wajib token, berbayar) | Planner lokal + tools; LLM opsional OpenAI-compatible (termasuk Ollama gratis lokal) |
| Tools | 2 (pernapasan, jurnal), satu per giliran | 5 tools, planner memilih s.d. 3 sekaligus (cemas+susah tidur = pernapasan+grounding+tips tidur) |
| Memori | Buffer sesi, hilang saat refresh | Persisten JSON: jurnal, mood, ringkasan perkembangan |
| Safety | Prompt saja | Deteksi krisis deterministik jalan **sebelum** LLM/tools, langsung beri kontak darurat |
| Dependensi | 14 paket berat | Core murni standard library; Streamlit hanya untuk UI |
| Tes | — | Unit test planner, safety, memori |

## Arsitektur

```
pesan user
  -> safety.is_crisis()        # krisis? langsung sumber daya darurat
  -> perintah memori           # jurnal: / mood: / ringkasan
  -> planner.plan()            # pilih tools sesuai intent
  -> tools.*                   # pernapasan, grounding, jurnal, otot, tidur
  -> llm.reply() (opsional)    # perhalus bahasa; gagal -> jawaban lokal
  -> memori + trace tersimpan  # agent.last_trace untuk transparansi
```

## Menjalankan

```bash
python cli.py --demo     # demo tanpa API key
python cli.py            # chat di terminal
pip install -r requirements.txt
streamlit run app.py     # UI web
python -m unittest discover tests
```

LLM opsional: salin `.env.example` ke `.env`, isi base URL/model
(OpenRouter, Ollama lokal, dll). Tanpa itu agent tetap berfungsi penuh.

## Perintah chat

- Cerita bebas: "aku cemas dan susah tidur"
- `jurnal: isi jurnalmu` — simpan jurnal
- `mood: cemas 4` — catat mood + skor 1-10
- `ringkasan` — perkembangan catatanmu
- `bantuan` — menu

## Keamanan

Jika krisis: **112** (darurat), **119 ext. 8** (Kemenkes/SEJIWA),
**0811-3855-472** (Into The Light Indonesia, WhatsApp).
