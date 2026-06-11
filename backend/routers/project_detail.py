import os
import json
import shutil
from datetime import datetime
from fastapi import APIRouter, UploadFile, File, Form
from pydantic import BaseModel
from typing import Optional
from utils.response import success_response, error_response
from utils.logger import get_logger
from database import get_db
from routers.auth import verify_token

router = APIRouter()
logger = get_logger(__name__)

UPLOAD_DIR = "uploads"

def _validate(token: str) -> int | None:
    if not token:
        return None
    return verify_token(token)


# ─── 数据模型 ───

class MilestoneCreate(BaseModel):
    title: str
    description: str = ""
    due_date: str = ""

class MilestoneUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None
    due_date: Optional[str] = None

class FinancialCreate(BaseModel):
    period: str
    revenue: float = 0
    cost: float = 0
    profit: float = 0

class ProjectDetailUpdate(BaseModel):
    business_model: Optional[str] = None
    team_info: Optional[str] = None
    market_position: Optional[str] = None
    bp_content: Optional[str] = None


# ─── 项目详情 ───

@router.get("/projects/{project_id}/detail")
async def get_project_detail(project_id: int, token: str = ""):
    """获取项目完整详情"""
    uid = _validate(token)
    if uid is None:
        return error_response(1003, "未登录")

    try:
        with get_db() as conn:
            cursor = conn.cursor()
            # 项目基本信息
            cursor.execute(
                "SELECT id, name, description, stage, stage_progress, created_at, updated_at "
                "FROM projects WHERE id = ? AND user_id = ?", (project_id, uid))
            proj = cursor.fetchone()
            if not proj:
                return error_response(1002, "项目不存在")

            # 扩展详情
            cursor.execute(
                "SELECT business_model, team_info, market_position, bp_content, bp_file_path "
                "FROM project_details WHERE project_id = ?", (project_id,))
            detail = cursor.fetchone()

            # 里程碑
            cursor.execute(
                "SELECT id, title, description, status, due_date, created_at "
                "FROM milestones WHERE project_id = ? ORDER BY created_at", (project_id,))
            milestones = [dict(m) for m in cursor.fetchall()]

            # 附件
            cursor.execute(
                "SELECT id, name, category, file_path, file_size, created_at "
                "FROM attachments WHERE project_id = ? ORDER BY created_at", (project_id,))
            attachments = [dict(a) for a in cursor.fetchall()]

            # 财务数据
            cursor.execute(
                "SELECT id, period, revenue, cost, profit, created_at "
                "FROM financials WHERE project_id = ? ORDER BY period", (project_id,))
            financials = [dict(f) for f in cursor.fetchall()]

        project = dict(proj)
        project["detail"] = dict(detail) if detail else {
            "business_model": "", "team_info": "", "market_position": "",
            "bp_content": "", "bp_file_path": ""
        }
        project["milestones"] = milestones
        project["attachments"] = attachments
        project["financials"] = financials

        return success_response(project)
    except Exception as e:
        logger.error("获取项目详情失败: %s", str(e))
        return error_response(2001, "获取详情失败")


@router.put("/projects/{project_id}/detail")
async def update_project_detail(project_id: int, body: ProjectDetailUpdate, token: str = ""):
    """更新项目扩展信息（商业模式/团队/赛道/BP内容）"""
    uid = _validate(token)
    if uid is None:
        return error_response(1003, "未登录")

    try:
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id FROM projects WHERE id = ? AND user_id = ?", (project_id, uid))
            if not cursor.fetchone():
                return error_response(1002, "项目不存在")

            cursor.execute("SELECT id FROM project_details WHERE project_id = ?", (project_id,))
            exists = cursor.fetchone()

            updates = {}
            if body.business_model is not None:
                updates["business_model"] = body.business_model
            if body.team_info is not None:
                updates["team_info"] = body.team_info
            if body.market_position is not None:
                updates["market_position"] = body.market_position
            if body.bp_content is not None:
                updates["bp_content"] = body.bp_content

            if not updates:
                return success_response({"message": "无更新"})

            updates["updated_at"] = datetime.now().isoformat()

            if exists:
                set_clause = ", ".join(f"{k} = ?" for k in updates)
                values = list(updates.values()) + [project_id]
                cursor.execute(
                    f"UPDATE project_details SET {set_clause} WHERE project_id = ?", values)
            else:
                keys = ", ".join(updates.keys())
                placeholders = ", ".join("?" for _ in updates)
                values = list(updates.values()) + [project_id]
                cursor.execute(
                    f"INSERT INTO project_details (project_id, {keys}) VALUES (?, {placeholders})",
                    [project_id] + list(updates.values()))
            conn.commit()

        return success_response({"message": "保存成功"})
    except Exception as e:
        logger.error("更新项目详情失败: %s", str(e))
        return error_response(2001, "保存失败")


# ─── 里程碑 ───

@router.post("/projects/{project_id}/milestones")
async def create_milestone(project_id: int, body: MilestoneCreate, token: str = ""):
    uid = _validate(token)
    if uid is None:
        return error_response(1003, "未登录")
    try:
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO milestones (project_id, title, description, due_date) VALUES (?, ?, ?, ?)",
                (project_id, body.title, body.description, body.due_date))
            conn.commit()
            mid = cursor.lastrowid
        return success_response({"id": mid, "message": "里程碑已添加"})
    except Exception as e:
        logger.error("添加里程碑失败: %s", str(e))
        return error_response(2001, "添加失败")


@router.put("/projects/{project_id}/milestones/{milestone_id}")
async def update_milestone(project_id: int, milestone_id: int, body: MilestoneUpdate, token: str = ""):
    uid = _validate(token)
    if uid is None:
        return error_response(1003, "未登录")
    try:
        with get_db() as conn:
            cursor = conn.cursor()
            updates, values = [], []
            for k, v in body.model_dump(exclude_none=True).items():
                updates.append(f"{k} = ?")
                values.append(v)
            if not updates:
                return success_response({"message": "无更新"})
            values += [milestone_id, project_id]
            cursor.execute(
                f"UPDATE milestones SET {', '.join(updates)} WHERE id = ? AND project_id = ?",
                values)
            conn.commit()
        return success_response({"message": "已更新"})
    except Exception as e:
        logger.error("更新里程碑失败: %s", str(e))
        return error_response(2001, "更新失败")


@router.delete("/projects/{project_id}/milestones/{milestone_id}")
async def delete_milestone(project_id: int, milestone_id: int, token: str = ""):
    uid = _validate(token)
    if uid is None:
        return error_response(1003, "未登录")
    try:
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM milestones WHERE id = ? AND project_id = ?",
                           (milestone_id, project_id))
            conn.commit()
        return success_response({"message": "已删除"})
    except Exception as e:
        logger.error("删除里程碑失败: %s", str(e))
        return error_response(2001, "删除失败")


# ─── 财务数据 ───

@router.post("/projects/{project_id}/financials")
async def add_financial(project_id: int, body: FinancialCreate, token: str = ""):
    uid = _validate(token)
    if uid is None:
        return error_response(1003, "未登录")
    try:
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO financials (project_id, period, revenue, cost, profit) VALUES (?, ?, ?, ?, ?)",
                (project_id, body.period, body.revenue, body.cost, body.profit))
            conn.commit()
        return success_response({"message": "已添加"})
    except Exception as e:
        logger.error("添加财务数据失败: %s", str(e))
        return error_response(2001, "添加失败")


@router.delete("/projects/{project_id}/financials/{financial_id}")
async def delete_financial(project_id: int, financial_id: int, token: str = ""):
    uid = _validate(token)
    if uid is None:
        return error_response(1003, "未登录")
    try:
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM financials WHERE id = ? AND project_id = ?",
                           (financial_id, project_id))
            conn.commit()
        return success_response({"message": "已删除"})
    except Exception as e:
        logger.error("删除财务数据失败: %s", str(e))
        return error_response(2001, "删除失败")


# ─── 附件上传 ───

@router.post("/projects/{project_id}/attachments")
async def upload_attachment(
    project_id: int,
    file: UploadFile = File(...),
    category: str = Form(""),
    token: str = Form(""),
):
    uid = _validate(token)
    if uid is None:
        return error_response(1003, "未登录")

    try:
        # 确保上传目录存在
        project_dir = os.path.join(UPLOAD_DIR, str(project_id))
        os.makedirs(project_dir, exist_ok=True)

        # 保存文件
        safe_name = file.filename.replace(" ", "_")
        file_path = os.path.join(project_dir, safe_name)
        with open(file_path, "wb") as f:
            content = await file.read()
            f.write(content)

        file_size = len(content)

        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO attachments (project_id, name, category, file_path, file_size) VALUES (?, ?, ?, ?, ?)",
                (project_id, file.filename, category, file_path, file_size))
            conn.commit()
            aid = cursor.lastrowid

        return success_response({
            "id": aid,
            "name": file.filename,
            "category": category,
            "file_size": file_size,
            "file_path": file_path,
        })
    except Exception as e:
        logger.error("上传附件失败: %s", str(e))
        return error_response(2001, "上传失败")


@router.delete("/projects/{project_id}/attachments/{attachment_id}")
async def delete_attachment(project_id: int, attachment_id: int, token: str = ""):
    uid = _validate(token)
    if uid is None:
        return error_response(1003, "未登录")
    try:
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT file_path FROM attachments WHERE id = ? AND project_id = ?",
                (attachment_id, project_id))
            row = cursor.fetchone()
            if row and os.path.exists(row["file_path"]):
                os.remove(row["file_path"])
            cursor.execute("DELETE FROM attachments WHERE id = ? AND project_id = ?",
                           (attachment_id, project_id))
            conn.commit()
        return success_response({"message": "已删除"})
    except Exception as e:
        logger.error("删除附件失败: %s", str(e))
        return error_response(2001, "删除失败")


# ─── 导出项目资料 ───

@router.get("/projects/{project_id}/export")
async def export_project(project_id: int, token: str = ""):
    """导出项目所有资料为 JSON"""
    uid = _validate(token)
    if uid is None:
        return error_response(1003, "未登录")

    try:
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id, name, description, stage, stage_progress, created_at, updated_at "
                "FROM projects WHERE id = ? AND user_id = ?", (project_id, uid))
            proj = cursor.fetchone()
            if not proj:
                return error_response(1002, "项目不存在")

            cursor.execute("SELECT * FROM project_details WHERE project_id = ?", (project_id,))
            detail = dict(cursor.fetchone()) if cursor.fetchone() else {}

            cursor.execute("SELECT * FROM milestones WHERE project_id = ?", (project_id,))
            milestones = [dict(m) for m in cursor.fetchall()]

            cursor.execute("SELECT * FROM financials WHERE project_id = ?", (project_id,))
            financials = [dict(f) for f in cursor.fetchall()]

            cursor.execute(
                "SELECT id, name, category, file_size, created_at FROM attachments WHERE project_id = ?",
                (project_id,))
            attachments = [dict(a) for a in cursor.fetchall()]

        data = {
            "project": dict(proj),
            "detail": detail,
            "milestones": milestones,
            "financials": financials,
            "attachments": attachments,
            "exported_at": datetime.now().isoformat(),
        }
        return success_response(data)
    except Exception as e:
        logger.error("导出失败: %s", str(e))
        return error_response(2001, "导出失败")
