import streamlit as st
import fitz  # PyMuPDF
from docx import Document
import chardet
import requests
import json
from io import BytesIO
from datetime import datetime
import os

# --- Cấu hình Deepseek ---
API_KEY = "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"
MODEL = "deepseek/deepseek-chat-v3.1"
REFERER = "https://your-app.vercel.app"
TITLE = "Deepseek Summarizer"

# --- Hàm trích xuất nội dung ---
def extract_text(file, file_type):
    if file_type == "pdf":
        doc = fitz.open(stream=file.read(), filetype="pdf")
        return "\n".join([page.get_text() for page in doc])
    elif file_type == "docx":
        doc = Document(file)
        return "\n".join([para.text for para in doc.paragraphs])
    elif file_type == "txt":
        raw = file.read()
        encoding = chardet.detect(raw)['encoding']
        return raw.decode(encoding)
    else:
        return "❌ Định dạng không hỗ trợ"

# --- Hàm gọi Deepseek để tóm tắt ---
def summarize_text(text):
    prompt = f"Tóm tắt nội dung sau bằng tiếng Việt:\n{text}"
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

# --- Giao diện Streamlit ---
st.markdown("""
    <style>
        [data-testid="stSidebar"] {display: none;}
        [data-testid="stHeader"] {display: none;}
        .block-container {padding-top: 0rem;}
    </style>
""", unsafe_allow_html=True)
st.set_page_config(page_title="📄 Tóm tắt tài liệu", layout="wide")

st.title("📄 Tóm tắt nội dung tài liệu bằng Deepseek")

file_type = st.selectbox("Chọn loại file", ["pdf", "docx", "txt"])
uploaded_file = st.file_uploader("Tải lên file", type=file_type)

if uploaded_file:
    text = extract_text(uploaded_file, file_type)
    st.text_area("📄 Nội dung gốc:", text, height=300)

    if st.button("🧠 Tóm tắt nội dung"):
        summary = summarize_text(text)
        st.markdown("### ✨ Tóm tắt:")
        st.write(summary)
        # Lưu vào file TXT
        today = datetime.today().strftime("%Y-%m-%d")
        folder_path = f"cloud/{today}"
        os.makedirs(folder_path, exist_ok=True)
        file_path = os.path.join(folder_path, "tomtat.txt")
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(summary)
        st.success("✅ Đã lưu tóm tắt vào file `tomtat.txt`")