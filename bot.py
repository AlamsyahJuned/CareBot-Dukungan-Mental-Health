import streamlit as st
from langchain.agents import initialize_agent, AgentType
from langchain.memory import ConversationBufferMemory
from langchain_community.llms import Replicate
from langchain_core.tools import tool
from dotenv import load_dotenv
import os


load_dotenv()

@tool
def teknik_pernapasan(input: str) -> str:
    """
    Memberikan instruksi sederhana untuk teknik pernapasan relaksasi (Box Breathing) untuk membantu menenangkan kecemasan atau stres ringan.
    Input: Jenis teknik (misal: 'kotak', '478') atau kata kunci seperti 'tenang'.
    """
    input = input.lower()
    
    return """
    Mari kita coba Teknik Pernapasan Kotak (Box Breathing):
    1. Tarik napas perlahan (4 detik).
    2. Tahan napas (4 detik).
    3. Hembuskan napas perlahan (4 detik).
    4. Tahan lagi (4 detik).
    Ulangi siklus ini 3-5 kali.
    """

@tool
def catat_jurnal_simpel(topik: str) -> str:
    """
    Memandu user untuk menulis jurnal refleksi ringan. Alat ini hanya memberikan kerangka pertanyaan.
    Input: Topik atau emosi saat ini (misal: 'marah', 'capek', 'bingung').
    """
    topik = topik.lower()
    return f"""
    Kerangka Jurnal untuk '{topik}':
    1. Apa yang memicu perasaan ini hari ini?
    2. Bagaimana reaksi fisik tubuh Anda?
    3. Apa satu hal kecil yang dapat Anda lakukan sekarang untuk memberi diri Anda jeda?
    """

# --- BUILD AGENT ---

def build_agent():
    """Membangun agen chatbot dengan tools pendukung mental health yang dioptimasi token."""
    
    if not os.getenv("REPLICATE_API_TOKEN"):
        st.error("API Token Replicate belum disetting di file .env!")
        
    
    llm = Replicate(
        model="meta/meta-llama-3-8b-instruct",
        model_kwargs={"temperature": 0.5, "max_length": 400, "top_p": 1} 
    )

    system_message = """
    Kamu adalah 'CareBot', chatbot dukungan mental health yang empatik, suportif, dan ringkas.
    Tugas utama: Mendengarkan, memvalidasi, dan memberikan saran coping sederhana menggunakan tools (pernapasan/jurnal).
    JANGAN PERNAH mendiagnosis. Selalu utamakan keamanan. Gunakan Bahasa Indonesia yang tenang.
    """

    memory = ConversationBufferMemory(
        memory_key="chat_history",
        return_messages=True
    )

    tools = [teknik_pernapasan, catat_jurnal_simpel]

    agent_executor = initialize_agent(
        llm=llm,
        tools=tools, 
        agent=AgentType.CHAT_CONVERSATIONAL_REACT_DESCRIPTION,
        memory=memory,
        agent_kwargs={"system_message": system_message},
        verbose=True, 
        handle_parsing_errors=True
    )

    return agent_executor
