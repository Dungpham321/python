import fitz  # PyMuPDF
import chardet
import os
from io import BytesIO
import streamlit as st
from docx import Document
import hashlib
from sentence_transformers import SentenceTransformer, util
import streamlit as st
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
# List file
def list_all_files(folder_path):
    all_files = []
    for root, dirs, files in os.walk(folder_path):
        for file in files:
            full_path = os.path.join(root, file)
            all_files.append(full_path)
    return all_files
# Danh sach dạng cây
def display_tree_with_expander(folder_path):
    selected_files = []
    for root, dirs, files in os.walk(folder_path):
        rel_root = os.path.relpath(root, folder_path)
        if rel_root == ".":
            continue
        with st.expander(f"📁 {rel_root}", expanded=False):
            for file in files:
                file_path = os.path.join(root, file)
                if file.endswith(".txt"):
                    # Tạo checkbox phía trên tiêu đề file
                    col1, col2 = st.columns([0.05, 0.95])
                    with col1:
                        checked = st.checkbox("", key="chk_" + file_path)
                        if checked:
                            selected_files.append(file_path)
                    with col2:
                        with st.expander(f"📄 {file}", expanded=False):
                            try:
                                with open(file_path, "r", encoding="utf-8") as f:
                                    content = f.read()
                                st.text_area("📄 Nội dung:", content, height=200, key=file_path)
                            except Exception as e:
                                st.error(f"Không thể đọc file: {e}")
                else:
                    st.markdown(f"- 📄 `{file}` (không hỗ trợ xem)")

    return selected_files
# hash file
def get_file_hash(path):
    try:
        with open(path, "rb") as f:
            return hashlib.md5(f.read()).hexdigest()
    except:
        return None
model_embed = SentenceTransformer("VoVanPhuc/sup-SimCSE-VietNamese-phobert-base")
def find_top_chunks_by_embedding(chunks, question, top_k=3):
    question_embedding = model_embed.encode(question, convert_to_tensor=True)
    chunk_embeddings = model_embed.encode(chunks, convert_to_tensor=True)
    scores = util.cos_sim(question_embedding, chunk_embeddings)[0]
    top_indices = scores.topk(k=top_k).indices
    selected_chunks = [chunks[i] for i in top_indices]
    return "\n".join(selected_chunks)

