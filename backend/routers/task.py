import os
import json
from datetime import datetime, timedelta
from fastapi import APIRouter, UploadFile, File, Form
from pydantic import BaseModel
from typing import Optional
from utils.response import success_response, error_response
from utils.logger import get_logger
from database import get_db
from routers.auth import verify_token

router = APIRouter()
logger = get_logger(__name__)

TASK_UPLOAD_DIR = "uploads/tasks"


def _validate(token: str) -> int | None:
    if not token:
        return None
    return verify_token(token)


# ─── 数据模型 ───

class TaskCreate(BaseModel):
    title: str
    description: str = ""
    category: str = "weekly"
    period_start: str = ""
    period_end: str = ""

class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None

class ExtensionRequest(BaseModel):
    reason: str
    new_deadline: str = ""


# ─── 预设创业任务模板 ───

WEEKLY_TASKS = [
    "收集行业最新动态与竞品信息",
    "梳理本周核心目标与关键结果",
    "完成一次客户/用户访谈",
    "更新项目进展文档",
    "检查财务流水与预算执行",
]

MONTHLY_TASKS = [
    "完成月度经营数据分析",
    "提交月度复盘报告",
    "检查知识产权与法律合规",
    "评估团队绩效与人员需求",
    "更新商业计划书与融资进展",
    "梳理下月关键里程碑",
]


@router.post("/projects/{project_id}/tasks/generate")
async def generate_tasks(project_id: int, token: str = ""):
    """为项目自动生成预设任务"""
    uid = _validate(token)
    if uid is None:
        return error_response(1003, "未登录")

    try:
        today = datetime.now()
        week_start = (today - timedelta(days=today.weekday())).strftime("%Y-%m-%d")
        week_end = (today + timedelta(days=6 - today.weekday())).strftime("%Y-%m-%d")
        month_start = today.replace(day=1).strftime("%Y-%m-%d")
        month_end = (today.replace(day=28) + timedelta(days=4)).replace(day=1) - timedelta(days=1)
        month_end = month_end.strftime("%Y-%m-%d")

        with get_db() as conn:
            cursor = conn.cursor()
            count = 0

            # 生成周任务
            for i, t in enumerate(WEEKLY_TASKS):
                cursor.execute(
                    "SELECT id FROM tasks WHERE project_id = ? AND title = ? AND period_start = ?",
                    (project_id, t, week_start))
                if not cursor.fetchone():
                    cursor.execute(
                        "INSERT INTO tasks (project_id, user_id, title, category, period_start, period_end, sort_order) "
                        "VALUES (?, ?, ?, 'weekly', ?, ?, ?)",
                        (project_id, uid, t, week_start, week_end, i))
                    count += 1

            # 生成月任务
            for i, t in enumerate(MONTHLY_TASKS):
                cursor.execute(
                    "SELECT id FROM tasks WHERE project_id = ? AND title = ? AND period_start = ?",
                    (project_id, t, month_start))
                if not cursor.fetchone():
                    cursor.execute(
                        "INSERT INTO tasks (project_id, user_id, title, category, period_start, period_end, sort_order) "
                        "VALUES (?, ?, ?, 'monthly', ?, ?, ?)",
                        (project_id, uid, t, month_start, month_end, i + len(WEEKLY_TASKS)))
                    count += 1

            conn.commit()

        return success_response({"generated": count, "message": f"已生成 {count} 个新任务"})
    except Exception as e:
        logger.error("生成任务失败: %s", str(e))
        return error_response(2001, "生成任务失败")


@router.get("/projects/{project_id}/tasks")
async def list_tasks(project_id: int, token: str = ""):
    """获取项目任务列表"""
    uid = _validate(token)
    if uid is None:
        return error_response(1003, "未登录")

    try:
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id, title, description, category, period_start, period_end, "
                "status, sort_order, created_at FROM tasks "
                "WHERE project_id = ? ORDER BY category, sort_order",
                (project_id,))
            rows = cursor.fetchall()

        tasks = []
        for r in rows:
            # 获取最近的打卡记录
            with get_db() as conn2:
                c2 = conn2.cursor()
                c2.execute(
                    "SELECT id, content, image_paths, review_status, reviewer_comment, created_at "
                    "FROM task_checkins WHERE task_id = ? ORDER BY created_at DESC LIMIT 1",
                    (r["id"],))
                checkin = c2.fetchone()

                c2.execute(
                    "SELECT id, reason, new_deadline, status, created_at "
                    "FROM task_extensions WHERE task_id = ? ORDER BY created_at DESC LIMIT 1",
                    (r["id"],))
                ext = c2.fetchone()

            tasks.append({
                "id": r["id"],
                "title": r["title"],
                "description": r["description"],
                "category": r["category"],
                "period_start": r["period_start"],
                "period_end": r["period_end"],
                "status": r["status"],
                "sort_order": r["sort_order"],
                "created_at": r["created_at"],
                "latest_checkin": dict(checkin) if checkin else None,
                "latest_extension": dict(ext) if ext else None,
            })

        # 统计
        total = len(tasks)
        completed = sum(1 for t in tasks if t["status"] == "completed")
        overdue = sum(1 for t in tasks if t["status"] == "overdue")
        pending = sum(1 for t in tasks if t["status"] in ("pending", "in_progress"))
        rate = round((completed / total * 100) if total > 0 else 0, 1)

        return success_response({
            "tasks": tasks,
            "stats": {"total": total, "completed": completed, "overdue": overdue,
                       "pending": pending, "completion_rate": rate},
        })
    except Exception as e:
        logger.error("获取任务列表失败: %s", str(e))
        return error_response(2001, "获取失败")


@router.put("/projects/{project_id}/tasks/{task_id}")
async def update_task(project_id: int, task_id: int, body: TaskUpdate, token: str = ""):
    """更新任务状态"""
    uid = _validate(token)
    if uid is None:
        return error_response(1003, "未登录")

    try:
        with get_db() as conn:
            cursor = conn.cursor()
            updates, values = [], []
            if body.title is not None:
                updates.append("title = ?"); values.append(body.title)
            if body.description is not None:
                updates.append("description = ?"); values.append(body.description)
            if body.status is not None:
                if body.status not in ("pending", "in_progress", "completed", "overdue"):
                    return error_response(1001, "无效状态")
                updates.append("status = ?"); values.append(body.status)
            updates.append("updated_at = CURRENT_TIMESTAMP")
            values += [task_id, project_id]
            cursor.execute(
                f"UPDATE tasks SET {', '.join(updates)} WHERE id = ? AND project_id = ?",
                values)
            conn.commit()
        return success_response({"message": "已更新"})
    except Exception as e:
        logger.error("更新任务失败: %s", str(e))
        return error_response(2001, "更新失败")


# ─── 打卡提交 ───

@router.post("/tasks/{task_id}/checkin")
async def submit_checkin(
    task_id: int,
    content: str = Form(""),
    token: str = Form(""),
    files: list[UploadFile] = File(default=[]),
):
    """提交任务打卡（文字+图片）"""
    uid = _validate(token)
    if uid is None:
        return error_response(1003, "未登录")

    try:
        # 保存图片
        image_paths = []
        task_dir = os.path.join(TASK_UPLOAD_DIR, str(task_id))
        os.makedirs(task_dir, exist_ok=True)

        for f in files:
            safe_name = f.filename.replace(" ", "_") if f.filename else f"img_{len(image_paths)}.jpg"
            fp = os.path.join(task_dir, safe_name)
            with open(fp, "wb") as out:
                out.write(await f.read())
            image_paths.append(fp)

        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO task_checkins (task_id, content, image_paths) VALUES (?, ?, ?)",
                (task_id, content, json.dumps(image_paths)))
            conn.commit()

            # 更新任务状态为进行中
            cursor.execute(
                "UPDATE tasks SET status = 'in_progress', updated_at = CURRENT_TIMESTAMP WHERE id = ?",
                (task_id,))
            conn.commit()

        logger.info("任务 %s 打卡提交成功, %d 张图片", task_id, len(image_paths))
        return success_response({"message": "打卡提交成功，等待督导审核"})
    except Exception as e:
        logger.error("提交打卡失败: %s", str(e))
        return error_response(2001, "提交失败")


@router.put("/tasks/{task_id}/checkin/{checkin_id}/review")
async def review_checkin(task_id: int, checkin_id: int, token: str = "", status: str = "approved", comment: str = ""):
    """督导审核打卡"""
    uid = _validate(token)
    if uid is None:
        return error_response(1003, "未登录")

    if status not in ("approved", "rejected"):
        return error_response(1001, "审核状态无效")

    try:
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE task_checkins SET review_status = ?, reviewer_comment = ? WHERE id = ? AND task_id = ?",
                (status, comment, checkin_id, task_id))
            if status == "approved":
                cursor.execute(
                    "UPDATE tasks SET status = 'completed', updated_at = CURRENT_TIMESTAMP WHERE id = ?",
                    (task_id,))
            conn.commit()
        return success_response({"message": "审核完成"})
    except Exception as e:
        logger.error("审核打卡失败: %s", str(e))
        return error_response(2001, "审核失败")


# ─── 延期申请 ───

@router.post("/tasks/{task_id}/extend")
async def request_extension(task_id: int, body: ExtensionRequest, token: str = ""):
    """申请任务延期"""
    uid = _validate(token)
    if uid is None:
        return error_response(1003, "未登录")

    if not body.reason:
        return error_response(1001, "请填写延期原因")

    try:
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO task_extensions (task_id, reason, new_deadline) VALUES (?, ?, ?)",
                (task_id, body.reason, body.new_deadline))
            cursor.execute(
                "UPDATE tasks SET status = 'extended', updated_at = CURRENT_TIMESTAMP WHERE id = ?",
                (task_id,))
            conn.commit()
        return success_response({"message": "延期申请已提交"})
    except Exception as e:
        logger.error("申请延期失败: %s", str(e))
        return error_response(2001, "提交失败")


# ─── 过往记录 ───

@router.get("/tasks/{task_id}/history")
async def task_history(task_id: int, token: str = ""):
    """获取任务的所有打卡和延期记录"""
    uid = _validate(token)
    if uid is None:
        return error_response(1003, "未登录")

    try:
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id, content, image_paths, review_status, reviewer_comment, created_at "
                "FROM task_checkins WHERE task_id = ? ORDER BY created_at DESC",
                (task_id,))
            checkins = [dict(r) for r in cursor.fetchall()]

            cursor.execute(
                "SELECT id, reason, new_deadline, status, created_at "
                "FROM task_extensions WHERE task_id = ? ORDER BY created_at DESC",
                (task_id,))
            extensions = [dict(r) for r in cursor.fetchall()]

        return success_response({"checkins": checkins, "extensions": extensions})
    except Exception as e:
        logger.error("获取任务历史失败: %s", str(e))
        return error_response(2001, "获取失败")
