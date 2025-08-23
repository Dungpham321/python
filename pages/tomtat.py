import streamlit as st
from docx import Document
import requests
import json
from io import BytesIO
from datetime import datetime
import os
from utils import extract_text, list_all_files, display_tree_with_expander, get_file_hash
# --- Cấu hình Deepseek ---
API_KEY = st.secrets["deepseek"]["api_key"]
MODEL = "openai/gpt-oss-20b:free"
REFERER = st.secrets["deepseek"]["referer"]
TITLE = st.secrets["deepseek"]["title"]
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
col1, col2, col3 = st.columns([1, 2, 1])
with col1:
    file_type = st.selectbox("📂 Chọn loại file", ["docx", "pdf", "txt"])
with col2:
    ten_pm = st.text_input("Mã phần mềm")
with col3:
    uploaded_file = st.file_uploader("📤 Tải lên file", type=file_type)

if "show_original" not in st.session_state:
    st.session_state.show_original = True

if uploaded_file:
    text = extract_text(uploaded_file, file_type).strip()
    if st.session_state.show_original:
        st.text_area("📄 Nội dung gốc:", text, height=300)

    if st.button("🧠 Tóm tắt nội dung"):
        summary = summarize_text(text)
        st.markdown("### ✨ Tóm tắt:")
        st.write(summary)

        st.session_state.show_original = False

        # Lưu vào file TXT
        today = datetime.today().strftime("%Y%m%d%H%M%S")
        if ten_pm != "":
            folder_path = f"cloud/{ten_pm}"
            os.makedirs(folder_path, exist_ok=True)
            file_path = os.path.join(folder_path, "tomtat"+today+".txt")
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(summary)
            st.success("✅ Đã lưu tóm tắt vào thư mục " + ten_pm)
        else:
            st.error(f"Mã phần mềm chưa được nhập")

        # Hiển thị danh sách file đã lưu
folder = f"cloud"
# files = list_all_files(folder)
st.markdown("### 📁 Danh sách tất cả file trong thư mục `cloud`:")
select_file = display_tree_with_expander(folder)
if select_file:
        if st.button("🔗 Gộp nội dung các file đã chọn"):
            if ten_pm != "":
                merged_content = ""
                seen_hashes = set()
                unique_files = []
                for path in select_file:
                    file_hash = get_file_hash(path)
                    if file_hash and file_hash not in seen_hashes:
                        seen_hashes.add(file_hash)
                        unique_files.append(path)
                    else:
                        st.warning(f"⚠️ Bỏ qua file trùng: {os.path.basename(path)}")

                for path in unique_files:
                    try:
                        with open(path, "r", encoding="utf-8") as f:
                            merged_content += f"\n--- 📄 {os.path.basename(path)} ---\n"
                            merged_content += f.read() + "\n"
                    except Exception as e:
                        st.error(f"Lỗi khi đọc {path}: {e}")
                st.text_area("📘 Nội dung đã gộp", merged_content, height=400)
                # ✅ Lưu vào file
                folder_path = f"cloud/{ten_pm}"
                os.makedirs(folder_path, exist_ok=True)
                file_path = os.path.join(folder_path, f"merged_file.txt")
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(merged_content)
                st.success(f"✅ Đã lưu nội dung gộp vào `{file_path}`")
            else:
                st.error(f"Bạn chưa nhập mã phần mềm")
else:
    st.info("👉 Chọn ít nhất một file để gộp.")



