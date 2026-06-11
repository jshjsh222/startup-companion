"""
RAG 知识库核心模块
基于 ChromaDB 的向量检索，支持课程文档和行业资料的智能问答

技术流程：
1. 上传文档 → 文本分割(chunking)
2. Embedding 转为向量 → 存入 Chroma 
3. 用户提问 → 向量相似度检索 Top-K
4. 检索片段 + 问题 → 送入大模型，AI 结合资料回答
"""
import os
import hashlib
import json
from pathlib import Path
from typing import List, Dict, Optional

# ─── 配置 ───
RAG_DIR = Path(__file__).parent / "chroma_db"
CHUNK_SIZE = 500      # 每段字符数
CHUNK_OVERLAP = 50    # 重叠字符数
TOP_K = 3             # 默认检索条数

# 全局单例 Chroma 集合
_collection = None


def _get_collection():
    """获取或创建 Chroma 集合（延迟初始化）"""
    global _collection
    if _collection is not None:
        return _collection

    try:
        import chromadb
        from chromadb.config import Settings

        os.makedirs(str(RAG_DIR), exist_ok=True)
        client = chromadb.PersistentClient(
            path=str(RAG_DIR),
            settings=Settings(anonymized_telemetry=False)
        )
        # 使用 ChromaDB 内置默认 embedding（all-MiniLM-L6-v2）
        _collection = client.get_or_create_collection(
            name="startup_knowledge",
            metadata={"hnsw:space": "cosine"}
        )
        return _collection
    except Exception as e:
        print(f"[RAG] ChromaDB 初始化失败: {e}")
        return None


def _get_embedding_fn():
    """使用 ChromaDB 内置默认 embedding"""
    return None  # ChromaDB 会自动使用内置默认模型


def _chunk_text(text: str, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> List[str]:
    """将长文本分割成多个块"""
    if not text:
        return []
    if len(text) <= chunk_size:
        return [text]

    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        if end >= len(text):
            chunks.append(text[start:])
            break
        # 尽量在句号处断开
        cut = text.rfind("。", start, end)
        if cut > start + chunk_size // 2:
            chunks.append(text[start:cut + 1])
            start = cut + 1
        else:
            chunks.append(text[start:end])
            start = end - overlap
    return chunks


def add_document(doc_id: str, title: str, content: str, category: str = "通用",
                 course_id: Optional[int] = None) -> Dict:
    """
    添加文档到知识库
    
    Args:
        doc_id: 文档唯一ID
        title: 文档标题
        content: 文档正文内容
        category: 分类（股权设计/财税合规/通用等）
        course_id: 关联课程ID（可选）
    
    Returns:
        {"success": bool, "chunks": int, "msg": str}
    """
    collection = _get_collection()
    if collection is None:
        return {"success": False, "chunks": 0, "msg": "ChromaDB 不可用"}

    try:
        chunks = _chunk_text(content)
        if not chunks:
            return {"success": False, "chunks": 0, "msg": "文档内容为空"}

        ids = []
        metadatas = []
        documents = []

        for i, chunk in enumerate(chunks):
            chunk_id = f"{doc_id}_{i}"
            ids.append(chunk_id)
            documents.append(chunk)
            metadatas.append({
                "doc_id": doc_id,
                "title": title,
                "category": category,
                "chunk_index": i,
                "total_chunks": len(chunks),
                "course_id": str(course_id or ""),
            })

        # 删除旧版本（如果存在）
        try:
            existing = collection.get(ids=[doc_id])
            if existing and existing.get("ids"):
                old_ids = [f"{doc_id}_{i}" for i in range(len(existing["ids"]))]
                collection.delete(ids=old_ids)
        except Exception:
            pass

        collection.add(
            ids=ids,
            documents=documents,
            metadatas=metadatas,
        )
        return {"success": True, "chunks": len(chunks), "msg": f"已存入 {len(chunks)} 个片段"}
    except Exception as e:
        return {"success": False, "chunks": 0, "msg": f"添加失败: {str(e)}"}


def search(query: str, top_k: int = TOP_K, category: Optional[str] = None,
           course_id: Optional[int] = None) -> List[Dict]:
    """
    向量检索知识库
    
    Args:
        query: 用户提问
        top_k: 返回最匹配的条数
        category: 按分类筛选（可选）
        course_id: 按课程筛选（可选）
    
    Returns:
        [{"id": str, "title": str, "content": str, "category": str, "score": float}, ...]
    """
    collection = _get_collection()
    if collection is None:
        return []

    try:
        where = {}
        if category:
            where["category"] = category
        if course_id:
            where["course_id"] = str(course_id)

        results = collection.query(
            query_texts=[query],
            n_results=top_k,
            where=where if where else None,
        )

        hits = []
        if results and results.get("ids") and results["ids"][0]:
            for i in range(len(results["ids"][0])):
                meta = results["metadatas"][0][i] if results.get("metadatas") else {}
                hits.append({
                    "id": results["ids"][0][i],
                    "title": meta.get("title", ""),
                    "content": results["documents"][0][i] if results.get("documents") else "",
                    "category": meta.get("category", ""),
                    "score": results["distances"][0][i] if results.get("distances") else 0,
                })
        return hits
    except Exception as e:
        print(f"[RAG] 检索失败: {e}")
        return []


def list_documents() -> List[Dict]:
    """列出知识库中所有文档（按 doc_id 去重）"""
    collection = _get_collection()
    if collection is None:
        return []

    try:
        all_data = collection.get()
        seen = {}
        if all_data and all_data.get("metadatas"):
            for i, meta in enumerate(all_data["metadatas"]):
                doc_id = meta.get("doc_id", "")
                if doc_id not in seen:
                    seen[doc_id] = {
                        "doc_id": doc_id,
                        "title": meta.get("title", ""),
                        "category": meta.get("category", ""),
                        "course_id": meta.get("course_id", ""),
                        "chunks": 1,
                    }
                else:
                    seen[doc_id]["chunks"] += 1
        return list(seen.values())
    except Exception as e:
        print(f"[RAG] 列出文档失败: {e}")
        return []


def delete_document(doc_id: str) -> Dict:
    """从知识库删除文档"""
    collection = _get_collection()
    if collection is None:
        return {"success": False, "msg": "ChromaDB 不可用"}

    try:
        # 找出该文档的所有分片 ID
        all_data = collection.get()
        if all_data and all_data.get("metadatas"):
            to_delete = []
            for i, meta in enumerate(all_data["metadatas"]):
                if meta.get("doc_id") == doc_id and all_data["ids"]:
                    to_delete.append(all_data["ids"][i])
            if to_delete:
                collection.delete(ids=to_delete)
        return {"success": True, "msg": f"已删除文档 {doc_id}"}
    except Exception as e:
        return {"success": False, "msg": f"删除失败: {str(e)}"}


def get_collection_stats() -> Dict:
    """获取知识库统计信息"""
    collection = _get_collection()
    if collection is None:
        return {"total_chunks": 0, "total_docs": 0}

    try:
        count = collection.count()
        docs = list_documents()
        return {
            "total_chunks": count,
            "total_docs": len(docs),
            "documents": docs,
        }
    except Exception as e:
        return {"total_chunks": 0, "total_docs": 0, "error": str(e)}
