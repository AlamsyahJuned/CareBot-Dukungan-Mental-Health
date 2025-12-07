import streamlit as st
from bot import build_agent

st.set_page_config(
    page_title="CareBot | Mental Health Support",
    page_icon="🌸",
    layout="centered"
)

# Menambahkan CSS 
st.markdown("""
<style>
    /* 1. BACKGROUND GRADIENT LEMBUT */
    .stApp {
        background: linear-gradient(135deg, #e0f7fa 0%, #e8f8f5 100%); 
        color: #333333;
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    }
    
    /* 2. JUDUL DAN TEKS */
    h1 {
        color: #4a6c6c; 
        font-weight: 600;
    }
    
    /* 3. CHAT BUBBLE REFINEMENT */
    
    .stChatMessage {
        border-radius: 12px;
        box-shadow: 0 2px 5px rgba(0, 0, 0, 0.05); 
    }
    
    .stChatMessage[data-testid="stChatMessage"][data-query-key*="user"] {
        background-color: #d1e7e7; 
    }
    .stChatMessage[data-testid="stChatMessage"][data-query-key*="assistant"] {
        background-color: #ffffff;
    }
    
    /* 4. UTILITIES */
    
    .emergency-box {
        padding: 10px;
        border-radius: 8px;
        border: 2px solid #ff6347; 
        background-color: #ffe8e6;
        color: #ff6347;
        font-weight: bold;
        text-align: center;
        margin-bottom: 15px;
    }
    .tool-log-box {
        background-color: #e8f8f5; 
        border-left: 5px solid #289999; 
        padding: 10px;
        margin-bottom: 10px;
        border-radius: 4px;
        font-family: monospace;
        font-size: 0.85em;
        color: #289999;
    }
</style>
""", unsafe_allow_html=True)


st.title("🌸 CareBot: Dukungan Mental Health")
st.caption("Gunakan fitur 'pernapasan' atau 'jurnal' untuk bantuan refleksi.")

# --- SIDEBAR: SUMBER DAYA DARURAT ---
with st.sidebar:
    st.header("Sumber Daya Penting ⚠️")
    
    st.markdown("""
    <div class="emergency-box">
        Jika krisis, hubungi layanan profesional!
    </div>
    """, unsafe_allow_html=True)

    st.markdown("📞 **Into The Light (Konseling):** 0811-3855-472")
    st.markdown("📞 **Kemenkes (Hotline):** 119 (Ext. 8)")

    st.divider()

    st.header("Pengaturan Chat")
    if st.button("🗑️ Reset Sesi", use_container_width=True):
        st.session_state.messages = []
        st.session_state.agent = build_agent()
        st.rerun()

# --- INISIALISASI SESSION STATE ---
if "agent" not in st.session_state:
    try:
        st.session_state.agent = build_agent()
    except Exception as e:
        st.error(f"Gagal memuat CareBot: {e}. Pastikan API Token sudah benar.")
        st.stop()


if "messages" not in st.session_state:
    st.session_state.messages = []
    st.session_state.messages.append({
        "role": "assistant",
        "content": "Halo, saya CareBot. Saya di sini untuk mendengarkan dan mendukung Anda. Anda bisa meminta **teknik pernapasan** atau **catat jurnal** untuk membantu refleksi diri."
    })


# --- RENDER HISTORY CHAT ---
for m in st.session_state.messages:
    if m["role"] == "tool_log":
        with st.chat_message("assistant", avatar="💖"):
            st.markdown(m["content"], unsafe_allow_html=True)
    else:
        avatar_icon = "💖" if m["role"] == "assistant" else "📝"
        with st.chat_message(m["role"], avatar=avatar_icon):
            st.markdown(m["content"])

# --- INPUT USER ---
if prompt := st.chat_input("Saya merasa cemas, bantu saya tenang..."):
    
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user", avatar="📝"):
        st.markdown(prompt)

    with st.chat_message("assistant", avatar="💖"):
        message_placeholder = st.empty()
        full_response = ""
        tool_container = st.container()

        try:
            for step in st.session_state.agent.stream({"input": prompt}):
                
                if "actions" in step:
                    for action in step["actions"]:
                        tool_name = action.tool
                        tool_input = action.tool_input
                        
                        tool_html = f"""
                        <div class='tool-log-box'>
                            🧘 <b>Menggunakan Alat Dukungan:</b> {tool_name}<br>
                            🎯 <b>Fokus:</b> {tool_input}
                        </div>
                        """
                        
                        tool_container.markdown(tool_html, unsafe_allow_html=True)
                        st.session_state.messages.append({
                            "role": "tool_log", 
                            "content": tool_html
                        })

                elif "output" in step:
                    # Tampilkan output per langkah (chunk)
                    full_response += step["output"]
                    message_placeholder.markdown(full_response + "▌") # Tampilkan efek ketik instan
                    # time.sleep(0.005) # Jeda waktu dihapus untuk mempercepat tampilan

            message_placeholder.markdown(full_response) # Tampilkan respons final
            
            st.session_state.messages.append({
                "role": "assistant", 
                "content": full_response
            })

        except Exception as e:
            st.error(f"Terjadi kesalahan koneksi API: {e}")
            st.markdown("⚠️ *Maaf, ada masalah koneksi API. Coba tunggu sebentar.*")
