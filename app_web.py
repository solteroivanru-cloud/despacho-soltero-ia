import streamlit as st
import ollama
import os
import re
from datetime import datetime
from base_legal import cargar_documentos, listar_documentos

# ===================== CONFIG =====================
st.set_page_config(
    page_title="IA Jurídica Mexicana",
    page_icon="⚖️",
    layout="centered"
)

# ===================== CACHE BASE LEGAL =====================
@st.cache_data(show_spinner=False)
def cargar_base():
    return cargar_documentos(), listar_documentos()

base_legal, documentos = cargar_base()

# ===================== PROMPT =====================
system_prompt = (
    "Eres un abogado mexicano especialista en Derecho Constitucional y Juicio de Amparo.\n"
    "Responde de forma técnica, clara y estructurada.\n\n"
    "FORMATO OBLIGATORIO:\n"
    "1) Respuesta jurídica\n"
    "2) Fundamento legal (artículos exactos y nombre de la ley)\n"
    "3) Nota aclaratoria\n\n"
    "REGLAS:\n"
    "- No inventar artículos\n"
    "- No responder sin fundamento legal\n"
    "- No dar asesoría legal personalizada\n\n"
    "BASE LEGAL DISPONIBLE:\n" + base_legal[:10000]
)

# ===================== SESSION =====================
if "messages" not in st.session_state:
    st.session_state.messages = [{"role": "system", "content": system_prompt}]

# ===================== FUNCION RESALTAR ARTICULOS =====================
def resaltar_articulos(texto):
    patron = r"(Artículo\s\d{1,3}|Art\.\s\d{1,3})"
    return re.sub(
        patron,
        r"<span style='color:#FACC15;font-weight:bold'>\1</span>",
        texto
    )

# ===================== SIDEBAR =====================
with st.sidebar:
    st.title("📚 Base legal")
    for d in documentos:
        st.write("•", d)

    st.markdown("---")
    if st.button("🗑️ Nuevo chat"):
        st.session_state.messages = [{"role": "system", "content": system_prompt}]
        st.rerun()

# ===================== TITULO =====================
st.title("⚖️ IA Jurídica Mexicana")
st.caption("Asistente legal con fundamento constitucional (local y gratuito)")

# ===================== CHAT =====================
for m in st.session_state.messages[1:]:
    with st.chat_message(m["role"]):
        if m["role"] == "assistant":
            st.markdown(
                f"<div style='background-color:#020617; padding:12px; border-radius:10px; color:#f8f8f2; overflow-x:auto'>{resaltar_articulos(m['content'])}</div>",
                unsafe_allow_html=True
            )
        else:
            st.markdown(m["content"])

# ===================== INPUT =====================
pregunta = st.chat_input("Escribe tu consulta jurídica...")

if pregunta:
    st.session_state.messages.append({"role": "user", "content": pregunta})

    with st.chat_message("assistant"):
        with st.spinner("Analizando fundamento legal..."):
            respuesta = ""
            contexto = st.session_state.messages[-6:]  # últimos 6 mensajes

            # ====== STREAMING SEGURO ======
            mensaje_placeholder = st.empty()

            stream = ollama.chat(
                model="llama3.1:latest",
                messages=contexto,
                stream=True
            )

            for chunk in stream:
                if "message" in chunk:
                    respuesta += chunk["message"]["content"]
                    mensaje_placeholder.markdown(
                        f"<div style='background-color:#020617; padding:12px; border-radius:10px; color:#f8f8f2; overflow-x:auto'>{resaltar_articulos(respuesta)}</div>",
                        unsafe_allow_html=True
                    )

    st.session_state.messages.append({"role": "assistant", "content": respuesta})

    # ===================== HISTORIAL =====================
    os.makedirs("historial", exist_ok=True)
    nombre = datetime.now().strftime("%Y-%m-%d_%H-%M-%S") + ".txt"

    with open(os.path.join("historial", nombre), "w", encoding="utf-8") as f:
        for m in st.session_state.messages[1:]:
            rol = "TÚ" if m["role"] == "user" else "IA"
            f.write(f"{rol}:\n{m['content']}\n\n")

    st.rerun()
