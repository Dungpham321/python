import streamlit as st
import os
import requests
import json
from datetime import datetime
import re
import time

# --- Cấu hình Deepseek ---
API_KEY = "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"
MODEL = "deepseek/deepseek-chat-v3.1"
REFERER = "https://your-app.vercel.app"
TITLE = "Deepseek Chatbot"

# --- Đọc nội dung tóm tắt ---
def load_summary():
    today = datetime.today().strftime("%Y-%m-%d")
    file_path = os.path.join("cloud", today, "tomtat.txt")
    if os.path.exists(file_path):
        with open(file_path, "r", encoding="utf-8") as f:
            return f.read()
    else:
        file_path = os.path.join("cloud", "2025-08-22", "tomtat.txt")
        with open(file_path, "r", encoding="utf-8") as f:
            return f.read()
    return None

# --- Gọi Deepseek ---
def ask_deepseek(context, question):
    prompt = f"Dựa trên văn bản sau, hãy trả lời câu hỏi bằng tiếng Việt: \n{context} \nCâu hỏi: {question}"
    # f"Văn bản:\n{context}\n\nCâu hỏi: {question}\nTrả lời bằng tiếng Việt:"
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": REFERER,
        "X-Title": TITLE
    }
    payload = {
        "model": MODEL,
        "messages": [{"role": "user", "content": prompt}]
    }
    response = requests.post("https://openrouter.ai/api/v1/chat/completions", headers=headers, data=json.dumps(payload))
    if response.status_code == 200:
        return response.json()["choices"][0]["message"]["content"]
    else:
        return f"❌ Lỗi: {response.status_code}\n{response.text}"


def show_typing_effect(role, text, delay=0.2):
    with st.chat_message(role):
        placeholder = st.empty()
        lines = text.split("\n")
        output = ""
        for line in lines:
            output += line + "\n"
            placeholder.markdown(output)
            time.sleep(delay)


# --- Giao diện chatbot ---

st.markdown("""
    <style>
        [data-testid="stSidebar"] {display: none;}
        [data-testid="stHeader"] {display: none;}
        .block-container {padding-top: 0rem;}
    </style>
""", unsafe_allow_html=True)
st.set_page_config(page_title="💬 Chatbot hỏi đáp", layout="wide")
st.markdown("<h1 style='text-align: center;'>🤖 Chatbot hỏi đáp từ tài liệu</h1>", unsafe_allow_html=True)

if "context" not in st.session_state:
    try:
        st.session_state.context = load_summary()
    except FileNotFoundError:
        st.session_state.context = None

context = st.session_state.context
if context:
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    for msg in st.session_state.chat_history:
        st.chat_message(msg["role"]).write(msg["content"])

    user_input = st.chat_input("Nhập câu hỏi...")

    if user_input:
        st.chat_message("user").write(user_input)
        st.session_state.chat_history.append({"role": "user", "content": user_input})
        with st.spinner("Đang trả lời..."):
            answer = ask_deepseek(context, user_input)
        show_typing_effect("assistant", answer)
        st.session_state.chat_history.append({"role": "assistant", "content": answer})
else:
    st.warning("⚠️ Không tìm thấy file tóm tắt hôm nay. Hãy tóm tắt trước rồi quay lại.")