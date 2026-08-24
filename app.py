import streamlit as st
import google.generativeai as genai
import requests
from streamlit_lottie import st_lottie

# 1. Sahifa sozlamalari
st.set_page_config(page_title="AI Rus Tili", page_icon="🇷🇺", layout="wide")

# 2. Animatsiyani yuklash
def load_lottieurl(url: str):
    r = requests.get(url)
    if r.status_code != 200:
        return None
    return r.json()

lottie_bot = load_lottieurl("https://lottie.host/9326f212-32b5-412e-8da0-87a19eb189d2/r2GjU92G74.json")

# 3. Yuqori qism dizayni
col1, col2 = st.columns([1, 4])
with col1:
    if lottie_bot:
        st_lottie(lottie_bot, height=130, key="robot")
with col2:
    st.markdown("<h1 style='color: #1E90FF; margin-bottom: 0px;'>🇷🇺 Rus Tili AI Repetitori</h1>", unsafe_allow_html=True)
    st.markdown("<p style='font-size: 18px; color: gray; margin-top: 0px;'>Zerikarli kitoblarni unuting! Interaktiv suhbat orqali o'rganamiz.</p>", unsafe_allow_html=True)

st.markdown("---")

# 4. Yon menyu
with st.sidebar:
    st.markdown("### ⚙️ Sozlamalar")
    api_key = st.text_input("🔑 Gemini API Key:", type="password")
    level = st.selectbox("📈 Darajangiz:", ["A1 (Boshlang'ich)", "A2 (Oddiy)", "B1 (O'rta)", "B2 (Ilg'or)"])
    mode = st.radio("🎯 Rejim:", ["Erkin suhbat", "Xatolarni tekshirish", "Lug'at boyitish"])
    st.markdown("<br><hr><p style='text-align: center; color: gray; font-size: 12px;'>AI orqali ishlaydi 🤖</p>", unsafe_allow_html=True)

if not api_key:
    st.info("Boshlash uchun chap menyuga API kalitni kiriting.")
    st.stop()

# 5. AI sozlamalari
genai.configure(api_key=api_key)
system_prompt = f"Siz do'stona rus tili o'qituvchisisiz. Foydalanuvchi darajasi: {level}. Rejim: {mode}."
model = genai.GenerativeModel("gemini-3.6-flash", system_instruction=system_prompt)

if "messages" not in st.session_state:
    st.session_state.messages = [{"role": "assistant", "content": "Привет! Я твой AI-учитель русского языка. О чём хочешь поговорить сегодня?"}]

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if user_input := st.chat_input("Ruscha yoki o'zbekcha yozing..."):
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    history = [{"role": "user" if m["role"] == "user" else "model", "parts": [m["content"]]} for m in st.session_state.messages[:-1]]
    chat = model.start_chat(history=history)
    
    # 6. ASOSIY O'ZGARISH: So'zma-so'z (Stream) chiqarish
    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        full_response = ""
        
        # stream=True orqali matnni qismlarga bo'lib olamiz
        response = chat.send_message(user_input, stream=True)
        for chunk in response:
            full_response += chunk.text
            # Matn oxiriga kursor (▌) qo'shib, yozilayotgan effektni beramiz
            message_placeholder.markdown(full_response + "▌")
        
        # Oxirida kursorni olib tashlaymiz
        message_placeholder.markdown(full_response)
    
    st.session_state.messages.append({"role": "assistant", "content": full_response})        
