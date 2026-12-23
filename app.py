"""CareBot Agent v2 — UI Streamlit.

Jalankan: streamlit run app.py
Core agent ada di paket carebot/ dan tidak butuh Streamlit/API key.
"""
import streamlit as st

from carebot import CareBotAgent

st.set_page_config(page_title="CareBot | Mental Health Support", page_icon="🌸", layout="centered")
st.title("🌸 CareBot: Dukungan Mental Health")
st.caption("Agent dengan planner multi-tools, memori jurnal/mood, dan safety krisis. "
           "Ketik 'bantuan' untuk menu.")

with st.sidebar:
    st.header("Sumber Daya Penting ⚠️")
    st.error("Jika krisis, hubungi layanan profesional!")
    st.markdown("📞 **Darurat:** 112")
    st.markdown("📞 **Into The Light (Konseling):** 0811-3855-472")
    st.markdown("📞 **Kemenkes (Hotline):** 119 (Ext. 8)")
    st.divider()
    if st.button("🗑️ Reset Sesi", use_container_width=True):
        st.session_state.messages = []
        st.session_state.agent = CareBotAgent()
        st.rerun()
    if "agent" in st.session_state:
        st.subheader("Catatanmu")
        st.write(st.session_state.agent.memory.summary())

if "agent" not in st.session_state:
    st.session_state.agent = CareBotAgent()
if "messages" not in st.session_state:
    st.session_state.messages = [{
        "role": "assistant",
        "content": "Halo, saya CareBot. Ceritakan apa yang kamu rasakan — aku bisa "
                   "memandukan pernapasan, grounding, jurnal, dan mencatat mood-mu.",
    }]

for m in st.session_state.messages:
    with st.chat_message(m["role"], avatar="💖" if m["role"] == "assistant" else "📝"):
        st.markdown(m["content"])

if prompt := st.chat_input("Saya merasa cemas, bantu saya tenang..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user", avatar="📝"):
        st.markdown(prompt)
    reply = st.session_state.agent.chat(prompt)
    trace = [t.get("tool", t["step"]) for t in st.session_state.agent.last_trace]
    with st.chat_message("assistant", avatar="💖"):
        if trace:
            st.caption("🧘 Tools agent: " + " → ".join(trace))
        st.markdown(reply)
    st.session_state.messages.append({"role": "assistant", "content": reply})
