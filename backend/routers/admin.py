"""
管理员后台 API
负责：课程管理、社群审核、通知发送、用户管理、数据统计
"""
from fastapi import APIRouter, Body
from pydantic import BaseModel
from typing import Optional
from utils.response import success_response, error_response
from utils.logger import get_logger
from database import get_db
from routers.auth import verify_token

router = APIRouter()
logger = get_logger(__name__)


def _require_admin(token: str) -> int | None:
    """验证管理员身份"""
    if not token:
        return None
    user_id = verify_token(token)
    if user_id is None:
        return None
    with get_db() as conn:
        cur = conn.cursor()
        cur.execute("SELECT role FROM users WHERE id = ?", (user_id,))
        row = cur.fetchone()
    if row and row["role"] == "admin":
        return user_id
    return None


# ─── 仪表盘统计 ───

@router.get("/admin/stats")
async def admin_stats(token: str = ""):
    """管理员仪表盘统计数据"""
    uid = _require_admin(token)
    if uid is None:
        return error_response(1003, "无权限，仅管理员可访问")

    try:
        with get_db() as conn:
            cur = conn.cursor()
            cur.execute("SELECT COUNT(*) FROM users")
            total_users = cur.fetchone()[0]
            cur.execute("SELECT COUNT(*) FROM users WHERE role='admin'")
            admin_count = cur.fetchone()[0]
            cur.execute("SELECT COUNT(*) FROM projects")
            total_projects = cur.fetchone()[0]
            cur.execute("SELECT COUNT(*) FROM courses")
            total_courses = cur.fetchone()[0]
            cur.execute("SELECT COUNT(*) FROM community_posts")
            total_posts = cur.fetchone()[0]
            cur.execute("SELECT COUNT(*) FROM community_events")
            total_events = cur.fetchone()[0]
            cur.execute("SELECT COUNT(*) FROM notifications WHERE is_read=0")
            unread_notices = cur.fetchone()[0]

        return success_response({
            "total_users": total_users,
            "admin_count": admin_count,
            "total_projects": total_projects,
            "total_courses": total_courses,
            "total_posts": total_posts,
            "total_events": total_events,
            "unread_notices": unread_notices,
        })
    except Exception as e:
        logger.error("获取统计数据失败: %s", str(e))
        return error_response(2001, "获取失败")


# ─── 用户管理 ───

@router.get("/admin/users")
async def list_users(token: str = ""):
    """查看所有用户"""
    uid = _require_admin(token)
    if uid is None:
        return error_response(1003, "无权限")

    try:
        with get_db() as conn:
            cur = conn.cursor()
            cur.execute("SELECT id, phone, role, created_at FROM users ORDER BY id")
            users = [dict(r) for r in cur.fetchall()]
        return success_response({"users": users})
    except Exception as e:
        logger.error("获取用户列表失败: %s", str(e))
        return error_response(2001, "获取失败")


# ─── 课程管理 ───

@router.post("/admin/courses")
async def create_course(token: str = "", title: str = Body(""), description: str = Body(""),
                         category: str = Body(""), cover_emoji: str = Body("📚"), author: str = Body("")):
    """新增课程"""
    uid = _require_admin(token)
    if uid is None:
        return error_response(1003, "无权限")

    if not title:
        return error_response(1001, "课程标题不能为空")

    try:
        with get_db() as conn:
            cur = conn.cursor()
            cur.execute(
                "INSERT INTO courses (title, description, category, cover_emoji, price, author) "
                "VALUES (?, ?, ?, ?, 0, ?)",
                (title, description, category, cover_emoji, author))
            course_id = cur.lastrowid
            conn.commit()
        return success_response({"id": course_id, "message": "课程创建成功"})
    except Exception as e:
        logger.error("创建课程失败: %s", str(e))
        return error_response(2001, "创建失败")


@router.put("/admin/courses/{course_id}")
async def update_course(course_id: int, token: str = "",
                         title: str = Body(""), description: str = Body(""),
                         category: str = Body(""), cover_emoji: str = Body(""), author: str = Body("")):
    """编辑课程"""
    uid = _require_admin(token)
    if uid is None:
        return error_response(1003, "无权限")

    try:
        with get_db() as conn:
            cur = conn.cursor()
            fields = []
            values = []
            if title:
                fields.append("title=?")
                values.append(title)
            if description:
                fields.append("description=?")
                values.append(description)
            if category:
                fields.append("category=?")
                values.append(category)
            if cover_emoji:
                fields.append("cover_emoji=?")
                values.append(cover_emoji)
            if author:
                fields.append("author=?")
                values.append(author)
            if fields:
                values.append(course_id)
                cur.execute(
                    f"UPDATE courses SET {', '.join(fields)} WHERE id=?",
                    values)
                conn.commit()
        return success_response({"message": "课程已更新"})
    except Exception as e:
        logger.error("更新课程失败: %s", str(e))
        return error_response(2001, "更新失败")


@router.delete("/admin/courses/{course_id}")
async def delete_course(course_id: int, token: str = ""):
    """删除课程"""
    uid = _require_admin(token)
    if uid is None:
        return error_response(1003, "无权限")

    try:
        with get_db() as conn:
            cur = conn.cursor()
            cur.execute("DELETE FROM course_lessons WHERE course_id=?", (course_id,))
            cur.execute("DELETE FROM user_courses WHERE course_id=?", (course_id,))
            cur.execute("DELETE FROM courses WHERE id=?", (course_id,))
            conn.commit()
        return success_response({"message": "课程已删除"})
    except Exception as e:
        logger.error("删除课程失败: %s", str(e))
        return error_response(2001, "删除失败")


@router.post("/admin/courses/{course_id}/lessons")
async def add_lesson(course_id: int, token: str = "",
                      title: str = Body(""), content: str = Body(""), duration: str = Body("10:00")):
    """添加课时"""
    uid = _require_admin(token)
    if uid is None:
        return error_response(1003, "无权限")

    if not title:
        return error_response(1001, "课时标题不能为空")

    try:
        with get_db() as conn:
            cur = conn.cursor()
            cur.execute("SELECT COUNT(*) FROM course_lessons WHERE course_id=?", (course_id,))
            sort_order = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO course_lessons (course_id, title, content, duration, is_free, sort_order) "
                "VALUES (?, ?, ?, ?, 1, ?)",
                (course_id, title, content, duration, sort_order))
            conn.commit()
        return success_response({"message": "课时添加成功", "id": cur.lastrowid})
    except Exception as e:
        logger.error("添加课时失败: %s", str(e))
        return error_response(2001, "添加失败")


# ─── 社群管理 ───

@router.delete("/admin/posts/{post_id}")
async def delete_post(post_id: int, token: str = ""):
    """删除违规帖子"""
    uid = _require_admin(token)
    if uid is None:
        return error_response(1003, "无权限")

    try:
        with get_db() as conn:
            cur = conn.cursor()
            cur.execute("DELETE FROM post_likes WHERE post_id=?", (post_id,))
            cur.execute("DELETE FROM post_comments WHERE post_id=?", (post_id,))
            cur.execute("DELETE FROM community_posts WHERE id=?", (post_id,))
            conn.commit()
        return success_response({"message": "帖子已删除"})
    except Exception as e:
        logger.error("删除帖子失败: %s", str(e))
        return error_response(2001, "删除失败")


# ─── 通知管理 ───

@router.post("/admin/notifications")
async def send_notification(token: str = "", title: str = Body(""), content: str = Body(""), target: str = Body("all")):
    """发送系统通知（all=全部用户）"""
    uid = _require_admin(token)
    if uid is None:
        return error_response(1003, "无权限")

    if not title or not content:
        return error_response(1001, "标题和内容不能为空")

    try:
        with get_db() as conn:
            cur = conn.cursor()
            if target == "all":
                cur.execute("SELECT id FROM users")
                users = cur.fetchall()
                for u in users:
                    cur.execute(
                        "INSERT INTO notifications (user_id, title, content) VALUES (?, ?, ?)",
                        (u["id"], title, content))
            else:
                cur.execute(
                    "INSERT INTO notifications (user_id, title, content) VALUES (?, ?, ?)",
                    (int(target), title, content))
            conn.commit()
        return success_response({"message": "通知已发送"})
    except Exception as e:
        logger.error("发送通知失败: %s", str(e))
        return error_response(2001, "发送失败")


# ─── 活动管理 ───

@router.delete("/admin/events/{event_id}")
async def delete_event(event_id: int, token: str = ""):
    """删除活动"""
    uid = _require_admin(token)
    if uid is None:
        return error_response(1003, "无权限")

    try:
        with get_db() as conn:
            cur = conn.cursor()
            cur.execute("DELETE FROM event_registrations WHERE event_id=?", (event_id,))
            cur.execute("DELETE FROM community_events WHERE id=?", (event_id,))
            conn.commit()
        return success_response({"message": "活动已删除"})
    except Exception as e:
        logger.error("删除活动失败: %s", str(e))
        return error_response(2001, "删除失败")


# ═══════════════════════════════════════════
#  RAG 知识库管理
# ═══════════════════════════════════════════

@router.get("/admin/knowledge/stats")
async def knowledge_stats(token: str = ""):
    """知识库统计"""
    uid = _require_admin(token)
    if uid is None:
        return error_response(1003, "无权限")
    try:
        from rag.knowledge_base import get_collection_stats
        return success_response(get_collection_stats())
    except Exception as e:
        logger.error("获取知识库统计失败: %s", str(e))
        return error_response(2001, "获取失败")


@router.post("/admin/knowledge/add")
async def knowledge_add(token: str = "", doc_id: str = Body(""), title: str = Body(""),
                         content: str = Body(""), category: str = Body("通用"),
                         course_id: int = Body(0)):
    """添加文档到知识库"""
    uid = _require_admin(token)
    if uid is None:
        return error_response(1003, "无权限")
    if not title or not content:
        return error_response(1001, "标题和内容不能为空")
    try:
        from rag.knowledge_base import add_document
        cid = course_id if course_id > 0 else None
        result = add_document(doc_id or title, title, content, category, cid)
        if result["success"]:
            return success_response(result)
        return error_response(2001, result["msg"])
    except Exception as e:
        logger.error("添加知识库文档失败: %s", str(e))
        return error_response(2001, f"添加失败: {str(e)}")


@router.get("/admin/knowledge/list")
async def knowledge_list(token: str = ""):
    """列出知识库文档"""
    uid = _require_admin(token)
    if uid is None:
        return error_response(1003, "无权限")
    try:
        from rag.knowledge_base import list_documents
        docs = list_documents()
        return success_response({"documents": docs})
    except Exception as e:
        logger.error("列出知识库文档失败: %s", str(e))
        return error_response(2001, "获取失败")


@router.delete("/admin/knowledge/{doc_id}")
async def knowledge_delete(doc_id: str, token: str = ""):
    """删除知识库文档"""
    uid = _require_admin(token)
    if uid is None:
        return error_response(1003, "无权限")
    try:
        from rag.knowledge_base import delete_document
        result = delete_document(doc_id)
        if result["success"]:
            return success_response(result)
        return error_response(2001, result["msg"])
    except Exception as e:
        logger.error("删除知识库文档失败: %s", str(e))
        return error_response(2001, "删除失败")


@router.post("/admin/knowledge/search")
async def knowledge_search(token: str = "", query: str = Body(""), top_k: int = Body(3)):
    """测试知识库检索"""
    uid = _require_admin(token)
    if uid is None:
        return error_response(1003, "无权限")
    if not query:
        return error_response(1001, "搜索关键词不能为空")
    try:
        from rag.knowledge_base import search
        results = search(query, top_k=top_k)
        return success_response({"results": results})
    except Exception as e:
        logger.error("知识库检索失败: %s", str(e))
        return error_response(2001, "检索失败")
