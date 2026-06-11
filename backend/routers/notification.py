from fastapi import APIRouter
from pydantic import BaseModel
from utils.response import success_response, error_response
from utils.logger import get_logger
from database import get_db
from routers.auth import verify_token

router = APIRouter()
logger = get_logger(__name__)


def _validate_token(token: str) -> int | None:
    if not token:
        return None
    return verify_token(token)


@router.get("/notifications")
async def list_notifications(token: str = ""):
    """获取用户通知列表"""
    user_id = _validate_token(token)
    if user_id is None:
        return error_response(1003, "未登录或登录已过期")

    try:
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id, title, content, is_read, created_at "
                "FROM notifications WHERE user_id = ? ORDER BY created_at DESC LIMIT 20",
                (user_id,),
            )
            rows = cursor.fetchall()

        notifications = []
        unread_count = 0
        for row in rows:
            notifications.append({
                "id": row["id"],
                "title": row["title"],
                "content": row["content"],
                "is_read": bool(row["is_read"]),
                "created_at": row["created_at"],
            })
            if not row["is_read"]:
                unread_count += 1

        return success_response({
            "notifications": notifications,
            "unread_count": unread_count,
            "total": len(notifications),
        })
    except Exception as e:
        logger.error("获取通知失败: %s", str(e))
        return error_response(2001, "获取通知失败")


@router.put("/notifications/{notification_id}/read")
async def mark_read(notification_id: int, token: str = ""):
    """标记通知为已读"""
    user_id = _validate_token(token)
    if user_id is None:
        return error_response(1003, "未登录或登录已过期")

    try:
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE notifications SET is_read = 1 WHERE id = ? AND user_id = ?",
                (notification_id, user_id),
            )
            conn.commit()
        return success_response({"message": "已标记为已读"})
    except Exception as e:
        logger.error("标记已读失败: %s", str(e))
        return error_response(2001, "操作失败")


@router.put("/notifications/read-all")
async def mark_all_read(token: str = ""):
    """标记所有通知为已读"""
    user_id = _validate_token(token)
    if user_id is None:
        return error_response(1003, "未登录或登录已过期")

    try:
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE notifications SET is_read = 1 WHERE user_id = ?",
                (user_id,),
            )
            conn.commit()
        return success_response({"message": "已全部标记为已读"})
    except Exception as e:
        logger.error("全部标记已读失败: %s", str(e))
        return error_response(2001, "操作失败")
