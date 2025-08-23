import streamlit as st

st.markdown("""
    <style>
        [data-testid="stSidebar"] {display: none;}
        [data-testid="stHeader"] {display: none;}
        .block-container {padding-top: 0rem;}
    </style>
""", unsafe_allow_html=True)

st.set_page_config(page_title="📚 Ứng dụng AI tài liệu", layout="wide")

st.title("📚 Ứng dụng AI tài liệu")
st.markdown("""
Chào Dũng 👋  
Chọn chức năng bên dưới:

👉 [**Tóm tắt tài liệu**](./tomtat)  
👉 [**Hỏi đáp từ nội dung tóm tắt**](./hoidap?ma={ma})
""")