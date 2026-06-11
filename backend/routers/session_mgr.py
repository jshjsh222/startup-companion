from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional
from utils.response import success_response, error_response
from utils.logger import get_logger
from database import get_db
from routers.auth import verify_token

router = APIRouter()
logger = get_logger(__name__)


def _validate(token: str) -> int | None:
    if not token: return None
    return verify_token(token)


class SessionCreate(BaseModel):
    title: str = "新对话"

class SessionRename(BaseModel):
    title: str

class MessageSave(BaseModel):
    session_id: int
    role: str
    content: str
    thinking_chain_json: str = "[]"


@router.get("/sessions")
async def list_sessions(token: str = ""):
    """获取用户的所有会话"""
    uid = _validate(token)
    if uid is None:
        return error_response(1003, "未登录")
    try:
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id, title, created_at FROM sessions WHERE user_id = ? ORDER BY created_at DESC LIMIT 50",
                (uid,))
            rows = cursor.fetchall()
        sessions = [dict(r) for r in rows]
        return success_response({"sessions": sessions})
    except Exception as e:
        logger.error("获取会话列表失败: %s", str(e))
        return error_response(2001, "获取失败")


@router.post("/sessions")
async def create_session(body: SessionCreate, token: str = ""):
    """创建新会话"""
    uid = _validate(token)
    if uid is None:
        return error_response(1003, "未登录")
    try:
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO sessions (user_id, title) VALUES (?, ?)",
                (uid, body.title))
            conn.commit()
            sid = cursor.lastrowid
        return success_response({"id": sid, "title": body.title})
    except Exception as e:
        logger.error("创建会话失败: %s", str(e))
        return error_response(2001, "创建失败")


@router.put("/sessions/{session_id}")
async def rename_session(session_id: int, body: SessionRename, token: str = ""):
    """重命名会话"""
    uid = _validate(token)
    if uid is None:
        return error_response(1003, "未登录")
    try:
        with get_db() as conn:
            conn.execute(
                "UPDATE sessions SET title = ? WHERE id = ? AND user_id = ?",
                (body.title, session_id, uid))
            conn.commit()
        return success_response({"message": "已重命名"})
    except Exception as e:
        return error_response(2001, "重命名失败")


@router.delete("/sessions/{session_id}")
async def delete_session(session_id: int, token: str = ""):
    """删除会话"""
    uid = _validate(token)
    if uid is None:
        return error_response(1003, "未登录")
    try:
        with get_db() as conn:
            conn.execute("DELETE FROM messages WHERE session_id = ?", (session_id,))
            conn.execute("DELETE FROM sessions WHERE id = ? AND user_id = ?", (session_id, uid))
            conn.commit()
        return success_response({"message": "已删除"})
    except Exception as e:
        return error_response(2001, "删除失败")


@router.get("/sessions/{session_id}/messages")
async def list_messages(session_id: int, token: str = ""):
    """获取会话消息历史"""
    uid = _validate(token)
    if uid is None:
        return error_response(1003, "未登录")
    try:
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id, role, content, thinking_chain_json, created_at FROM messages "
                "WHERE session_id = ? ORDER BY id",
                (session_id,))
            rows = cursor.fetchall()
        messages = []
        for r in rows:
            import json
            tc = json.loads(r["thinking_chain_json"]) if r["thinking_chain_json"] else []
            messages.append({
                "id": r["id"],
                "role": r["role"],
                "content": r["content"],
                "thinking_chain": tc,
                "created_at": r["created_at"],
            })
        return success_response({"messages": messages})
    except Exception as e:
        logger.error("获取消息失败: %s", str(e))
        return error_response(2001, "获取失败")


@router.post("/sessions/{session_id}/messages")
async def save_message(session_id: int, body: MessageSave, token: str = ""):
    """保存单条消息"""
    uid = _validate(token)
    if uid is None:
        return error_response(1003, "未登录")
    try:
        with get_db() as conn:
            conn.execute(
                "INSERT INTO messages (session_id, role, content, thinking_chain_json) VALUES (?, ?, ?, ?)",
                (session_id, body.role, body.content, body.thinking_chain_json))
            conn.commit()

            # 自动更新会话标题为第一条用户消息
            cursor = conn.cursor()
            cursor.execute("SELECT title FROM sessions WHERE id = ? AND user_id = ?", (session_id, uid))
            session = cursor.fetchone()
            if session and session["title"] == "新对话" and body.role == "user":
                new_title = body.content[:20] + ("..." if len(body.content) > 20 else "")
                conn.execute("UPDATE sessions SET title = ? WHERE id = ?", (new_title, session_id))
            conn.commit()
        return success_response({"message": "已保存"})
    except Exception as e:
        logger.error("保存消息失败: %s", str(e))
        return error_response(2001, "保存失败")
