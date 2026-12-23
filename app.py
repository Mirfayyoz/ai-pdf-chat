import os
import streamlit as st
from pypdf import PdfReader
from dotenv import load_dotenv
from google import genai
from google.genai import types

# 1. API kalitni yuklaymiz
load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# 2. Brauzer tabining nomi va sahifa sozlamasi
st.set_page_config(page_title="Mening AI Yordamchim", page_icon="🤖", layout="centered")
st.title("🤖 Shaxsiy AI Hujjat Tahlilchisi")
st.caption("PDF fayl yuklang yoki to'g'ridan-to'g'ri savol bering")

# 3. YON PANEL (Sidebar): Sozlamalar va PDF yuklash oynasi
with st.sidebar:
    st.header("⚙️ Sozlamalar")
    harorat = st.slider("Aniqlik / Ijodiylik (Temperature)", min_value=0.0, max_value=1.0, value=0.2, step=0.1)

    yuklangan_pdf = st.file_uploader("PDF hujjat yuklang (ixtiyoriy)", type=["pdf"])
    pdf_matni = ""
    if yuklangan_pdf is not None:
        reader = PdfReader(yuklangan_pdf)
        pdf_matni = "\n".join(sahifa.extract_text() or "" for sahifa in reader.pages[:10])
        st.success(f"PDF yuklandi! ({len(reader.pages)} sahifadan dastlabki 10 tasi o'qildi)")

    if st.button("🗑️ Suhbatni tozalash"):
        st.session_state.xabarlar = []
        st.rerun()

# 4. SESSIYA XOTIRASI: Chat tarixini saqlaymiz
if "xabarlar" not in st.session_state:
    st.session_state.xabarlar = []

# Oldingi barcha xabarlarni ekranga chizib chiqamiz
for xabar in st.session_state.xabarlar:
    with st.chat_message(xabar["rol"]):
        st.markdown(xabar["matn"])

# 5. CHAT KIRITISH MAYDONI (Pastdagi yozish joyi)
savol = st.chat_input("Savolingizni bu yerga yozing...")

if savol:
    # Foydalanuvchi xabarini xotiraga qo'shamiz va ekranga chiqaramiz
    st.session_state.xabarlar.append({"rol": "user", "matn": savol})
    with st.chat_message("user"):
        st.markdown(savol)

    # AI javobini tayyorlaymiz (agar PDF yuklangan bo'lsa, matnini promptga qo'shamiz)
    tizimli_qoida = "Sen foydalanuvchiga o'zbek tilida aniq va tushunarli javob beruvchi AI yordamchisan."
    if pdf_matni:
        tizimli_qoida += f"\n\nQuyidagi yuklangan PDF hujjat matniga tayanib javob ber:\n{pdf_matni}"

    # AI pufakchasi ichida jonli oqim (Streaming) bilan javob chiqaramiz
    with st.chat_message("assistant"):
        javob_joyi = st.empty()
        toliq_javob = ""

        with st.spinner("AI o'ylamoqda..."):
            oqim = client.models.generate_content_stream(
                model="gemini-3.5-flash-lite",
                contents=savol,
                config=types.GenerateContentConfig(
                    system_instruction=tizimli_qoida,
                    temperature=harorat,
                ),
            )
            for bolak in oqim:
                if bolak.text:
                    toliq_javob += bolak.text
                    javob_joyi.markdown(toliq_javob + "▌")

        javob_joyi.markdown(toliq_javob)

    # Yakuniy AI javobini ham sessiya xotirasiga saqlab qo'yamiz
    st.session_state.xabarlar.append({"rol": "assistant", "matn": toliq_javob})