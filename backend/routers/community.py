import json
from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional
from utils.response import success_response, error_response
from utils.logger import get_logger
from database import get_db
from routers.auth import verify_token

router = APIRouter()
logger = get_logger(__name__)

TOPIC_TAGS = ["行业交流", "经验分享", "问答求助", "资源对接", "线下活动", "融资对接"]

def _validate(token: str) -> int | None:
    if not token: return None
    return verify_token(token)

# ─── 帖子 ───

class PostCreate(BaseModel):
    content: str
    title: str = ""
    topic_tag: str = ""

class CommentCreate(BaseModel):
    content: str

@router.get("/community/posts")
async def list_posts(topic: str = "", token: str = ""):
    uid = _validate(token)
    try:
        with get_db() as conn:
            cursor = conn.cursor()
            if topic and topic != "全部":
                cursor.execute("""
                    SELECT p.*, u.phone FROM community_posts p
                    JOIN users u ON u.id = p.user_id
                    WHERE p.topic_tag = ? ORDER BY p.created_at DESC LIMIT 50
                """, (topic,))
            else:
                cursor.execute("""
                    SELECT p.*, u.phone FROM community_posts p
                    JOIN users u ON u.id = p.user_id
                    ORDER BY p.created_at DESC LIMIT 50
                """)
            rows = cursor.fetchall()

        posts = []
        for r in rows:
            post = dict(r)
            post["phone_masked"] = r["phone"][:3] + "****" + r["phone"][-4:] if r["phone"] else "未知"
            post["images"] = json.loads(r["images"]) if isinstance(r["images"], str) else []
            if uid:
                cursor2 = conn.cursor() if 'conn' in dir() else None
            posts.append(post)
        return success_response({"posts": posts, "topics": TOPIC_TAGS})
    except Exception as e:
        logger.error("获取帖子失败: %s", str(e))
        return error_response(2001, "获取失败")

@router.post("/community/posts")
async def create_post(body: PostCreate, token: str = ""):
    uid = _validate(token)
    if uid is None: return error_response(1003, "未登录")
    if not body.content.strip(): return error_response(1001, "内容不能为空")
    try:
        with get_db() as conn:
            conn.execute(
                "INSERT INTO community_posts (user_id, title, content, topic_tag) VALUES (?, ?, ?, ?)",
                (uid, body.title, body.content, body.topic_tag))
            conn.commit()
        return success_response({"message": "发布成功"})
    except Exception as e:
        logger.error("发布失败: %s", str(e))
        return error_response(2001, "发布失败")

@router.delete("/community/posts/{post_id}")
async def delete_post(post_id: int, token: str = ""):
    uid = _validate(token)
    if uid is None: return error_response(1003, "未登录")
    try:
        with get_db() as conn:
            conn.execute("DELETE FROM community_posts WHERE id = ? AND user_id = ?", (post_id, uid))
            conn.commit()
        return success_response({"message": "已删除"})
    except Exception as e:
        return error_response(2001, "删除失败")

# ─── 评论 ───

@router.get("/community/posts/{post_id}/comments")
async def list_comments(post_id: int, token: str = ""):
    try:
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT c.*, u.phone FROM post_comments c
                JOIN users u ON u.id = c.user_id
                WHERE c.post_id = ? ORDER BY c.created_at
            """, (post_id,))
            rows = cursor.fetchall()
        comments = []
        for r in rows:
            c = dict(r)
            c["phone_masked"] = r["phone"][:3] + "****" + r["phone"][-4:] if r["phone"] else "未知"
            comments.append(c)
        return success_response({"comments": comments})
    except Exception as e:
        return error_response(2001, "获取失败")

@router.post("/community/posts/{post_id}/comments")
async def create_comment(post_id: int, body: CommentCreate, token: str = ""):
    uid = _validate(token)
    if uid is None: return error_response(1003, "未登录")
    if not body.content.strip(): return error_response(1001, "内容不能为空")
    try:
        with get_db() as conn:
            conn.execute("INSERT INTO post_comments (post_id, user_id, content) VALUES (?, ?, ?)",
                         (post_id, uid, body.content))
            conn.commit()
        return success_response({"message": "评论成功"})
    except Exception as e:
        return error_response(2001, "评论失败")

# ─── 点赞 ───

@router.post("/community/posts/{post_id}/like")
async def toggle_like(post_id: int, token: str = ""):
    uid = _validate(token)
    if uid is None: return error_response(1003, "未登录")
    try:
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id FROM post_likes WHERE post_id = ? AND user_id = ?", (post_id, uid))
            if cursor.fetchone():
                cursor.execute("DELETE FROM post_likes WHERE post_id = ? AND user_id = ?", (post_id, uid))
                cursor.execute("UPDATE community_posts SET likes = max(0, likes - 1) WHERE id = ?", (post_id,))
                conn.commit()
                return success_response({"liked": False, "message": "已取消点赞"})
            else:
                cursor.execute("INSERT INTO post_likes (post_id, user_id) VALUES (?, ?)", (post_id, uid))
                cursor.execute("UPDATE community_posts SET likes = likes + 1 WHERE id = ?", (post_id,))
                conn.commit()
                return success_response({"liked": True, "message": "已点赞"})
    except Exception as e:
        return error_response(2001, "操作失败")

# ─── 私信 ───

class MessageCreate(BaseModel):
    to_user_id: int
    content: str

@router.post("/community/messages")
async def send_message(body: MessageCreate, token: str = ""):
    uid = _validate(token)
    if uid is None: return error_response(1003, "未登录")
    try:
        with get_db() as conn:
            conn.execute("INSERT INTO user_messages (from_user_id, to_user_id, content) VALUES (?, ?, ?)",
                         (uid, body.to_user_id, body.content))
            conn.commit()
        return success_response({"message": "发送成功"})
    except Exception as e:
        return error_response(2001, "发送失败")

@router.get("/community/messages")
async def list_messages(token: str = ""):
    uid = _validate(token)
    if uid is None: return error_response(1003, "未登录")
    try:
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT m.*, u.phone as from_phone FROM user_messages m
                JOIN users u ON u.id = m.from_user_id
                WHERE m.to_user_id = ? OR m.from_user_id = ?
                ORDER BY m.created_at DESC LIMIT 50
            """, (uid, uid))
            rows = cursor.fetchall()
            unread = sum(1 for r in rows if r["to_user_id"] == uid and not r["is_read"])
            # 标记已读
            conn.execute("UPDATE user_messages SET is_read = 1 WHERE to_user_id = ?", (uid,))
            conn.commit()
        messages = [dict(r) for r in rows]
        return success_response({"messages": messages, "unread": unread})
    except Exception as e:
        return error_response(2001, "获取失败")

# ─── 线下活动 ───

SEED_EVENTS = [
    {"title": "成都创业者私享会", "description": "分享创业经验，对接资源，结识志同道合的伙伴", "location": "成都市高新区", "event_date": "2026-07-15", "max_participants": 30},
    {"title": "AI+创业主题沙龙", "description": "探讨AI技术在创业中的应用与机遇", "location": "成都市锦江区", "event_date": "2026-07-22", "max_participants": 20},
    {"title": "融资路演对接会", "description": "与投资人面对面，获取融资机会", "location": "成都市武侯区", "event_date": "2026-08-05", "max_participants": 25},
]

def seed_events():
    try:
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM community_events")
            if cursor.fetchone()[0] > 0: return
            for e in SEED_EVENTS:
                cursor.execute(
                    "INSERT INTO community_events (title, description, location, event_date, max_participants) VALUES (?, ?, ?, ?, ?)",
                    (e["title"], e["description"], e["location"], e["event_date"], e["max_participants"]))
            conn.commit()
            logger.info("预设活动数据初始化完成: %d 个", len(SEED_EVENTS))
    except Exception as e:
        logger.error("初始化活动失败: %s", str(e))

@router.get("/community/events")
async def list_events(token: str = ""):
    uid = _validate(token)
    try:
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM community_events ORDER BY event_date")
            rows = cursor.fetchall()
            events = []
            for r in rows:
                e = dict(r)
                if uid:
                    cursor.execute("SELECT id FROM event_registrations WHERE event_id = ? AND user_id = ?",
                                   (r["id"], uid))
                    e["registered"] = cursor.fetchone() is not None
                else:
                    e["registered"] = False
                events.append(e)
        return success_response({"events": events})
    except Exception as e:
        logger.error("获取活动失败: %s", str(e))
        return error_response(2001, "获取失败")

@router.post("/community/events/{event_id}/register")
async def register_event(event_id: int, token: str = ""):
    uid = _validate(token)
    if uid is None: return error_response(1003, "未登录")
    try:
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id, max_participants, current_participants FROM community_events WHERE id = ?", (event_id,))
            event = cursor.fetchone()
            if not event: return error_response(1002, "活动不存在")
            if event["current_participants"] >= event["max_participants"]:
                return error_response(1001, "报名已满")
            cursor.execute("INSERT OR IGNORE INTO event_registrations (event_id, user_id) VALUES (?, ?)",
                           (event_id, uid))
            cursor.execute("UPDATE community_events SET current_participants = current_participants + 1 WHERE id = ?", (event_id,))
            conn.commit()
        return success_response({"message": "报名成功"})
    except Exception as e:
        return error_response(2001, "报名失败")
