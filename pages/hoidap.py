import streamlit as st
import os
import requests
import json
from datetime import datetime
import re
import time
from utils import find_top_chunks_by_embedding
# --- Cấu hình Deepseek ---
API_KEY = st.secrets["deepseek"]["api_key"]
MODEL = "openai/gpt-oss-20b:free"
REFERER = st.secrets["deepseek"]["referer"]
TITLE = st.secrets["deepseek"]["title"]
ma =  st.query_params.get("ma")
# --- Đọc nội dung tóm tắt ---
def load_summary():
    file_path = os.path.join("cloud", ma, "merged_file.txt")
    if os.path.exists(file_path):
        with open(file_path, "r", encoding="utf-8") as f:
            return f.read()
    else:
        return "❌ Bạn chưa gộp file tài liệu merged_file.txt trong thư mục"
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
st.markdown("<h1 style='text-align: center;'>🤖 Chatbot chăm sóc khách hàng</h1>", unsafe_allow_html=True)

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