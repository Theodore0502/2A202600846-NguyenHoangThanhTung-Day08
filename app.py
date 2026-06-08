import streamlit as st
import sys
import os
import json
import re
from pathlib import Path
import chromadb
from dotenv import load_dotenv

load_dotenv()

# Ensure src is in python path
sys.path.append(os.path.join(os.path.dirname(__file__)))

from src.task10_generation import generate_with_citation

st.set_page_config(page_title="RAG Pipeline UI", layout="wide", page_icon="⚖️")

# ==========================================
# SIDEBAR
# ==========================================
with st.sidebar:
    st.header("🔎 Cấu hình Tìm kiếm (Retrieval)")
    top_k = st.slider("Top K (Số lượng chunk trích xuất)", min_value=1, max_value=10, value=5)
    score_threshold = st.slider("Score Threshold (Ngưỡng hiển thị nguồn)", min_value=0.0, max_value=1.0, value=0.01, step=0.01)

    st.markdown("---")
    # Metric
    try:
        db_path = Path(__file__).parent / "data" / "vectorstore"
        if db_path.exists():
            client = chromadb.PersistentClient(path=str(db_path))
            collection = client.get_or_create_collection("DrugLawDocs")
            st.metric("Tổng số Chunks trong Vector DB", collection.count())
        else:
            st.metric("Tổng số Chunks trong Vector DB", 0)
    except Exception:
        st.metric("Tổng số Chunks trong Vector DB", "Lỗi DB")

# ==========================================
# MAIN AREA
# ==========================================
st.header("💬 Trò chuyện với RAG")
query = st.chat_input("Hỏi tôi thông tin gì đó trong tài liệu...")

if query:
    with st.chat_message("user"):
        st.write(query)
        
    with st.chat_message("assistant"):
        with st.spinner("Đang truy xuất Vector DB và suy nghĩ..."):
            try:
                result = generate_with_citation(query, top_k=top_k, score_threshold=score_threshold)
                
                st.write(result["answer"])
                
                st.markdown(f"**📚 Nguồn thông tin (Top {len(result['sources'])} | Điểm >= {score_threshold})**")
                for source in result['sources']:
                    meta = source.get('metadata', {})
                    score = source.get('score', 0)
                    
                    with st.expander(f"Dòng nguồn: {meta.get('source', 'N/A')} - Chunk ID: {meta.get('chunk_index', 'N/A')} - Độ tin cậy: {score:.4f}"):
                        st.text(source.get('content', ''))
                        
                with st.expander("🔍 Retrieval Trace (Dữ liệu gửi lên LLM)"):
                    st.json(result['sources'])
                    
            except Exception as e:
                st.error(f"Lỗi: {str(e)}")
