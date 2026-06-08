"""
Task 5 — Semantic Search Module.

Viết module tìm kiếm ngữ nghĩa (dense retrieval) trên vector store.

Yêu cầu:
    - Input: query string + top_k
    - Output: danh sách chunks có score, sorted descending
    - Phải tương thích với embedding model và vector store ở Task 4
"""


def semantic_search(query: str, top_k: int = 10) -> list[dict]:
    """
    Tìm kiếm ngữ nghĩa sử dụng vector similarity.

    Args:
        query: Câu truy vấn
        top_k: Số lượng kết quả tối đa

    Returns:
        List of {
            'content': str,      # Nội dung chunk
            'score': float,      # Cosine similarity score
            'metadata': dict     # source, doc_type, chunk_index
        }
        Sorted by score descending.
    """
    import chromadb
    from pathlib import Path
    from sentence_transformers import SentenceTransformer

    # Bước 1: Embed query bằng cùng model ở Task 4
    model = SentenceTransformer(r"D:\AI20K\models\all-MiniLM-L6-v2")
    query_embedding = model.encode(query).tolist()

    # Bước 2: Query vector store (ChromaDB)
    db_path = Path(__file__).parent.parent / "data" / "vectorstore"
    client = chromadb.PersistentClient(path=str(db_path))
    collection = client.get_collection(name="DrugLawDocs")
    
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k
    )

    out = []
    if results and results["documents"] and results["documents"][0]:
        for i in range(len(results["documents"][0])):
            distance = results["distances"][0][i] if results.get("distances") else 0.0
            # ChromaDB cosine distance: 0 is exact match, higher is further
            score = 1.0 - distance
            out.append({
                "content": results["documents"][0][i],
                "score": score,
                "metadata": results["metadatas"][0][i]
            })
    return out


if __name__ == "__main__":
    # Test
    results = semantic_search("hình phạt cho tội tàng trữ ma tuý", top_k=5)
    for r in results:
        print(f"[{r['score']:.3f}] {r['content'][:100]}...")
