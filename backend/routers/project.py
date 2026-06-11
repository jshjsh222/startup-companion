from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional
from utils.response import success_response, error_response
from utils.logger import get_logger
from database import get_db
from routers.auth import verify_token

router = APIRouter()
logger = get_logger(__name__)

# ─── 数据模型 ───

class ProjectCreate(BaseModel):
    name: str
    description: str = ""

class ProjectUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    stage: Optional[str] = None
    stage_progress: Optional[float] = None

# 项目阶段列表
STAGES = ["构思", "公司注册", "产品落地", "运营推广", "融资"]
STAGE_EMOJIS = {"构思": "💡", "公司注册": "📄", "产品落地": "🛠", "运营推广": "📢", "融资": "💰"}


def _validate_token(token: str) -> int | None:
    """统一 Token 校验"""
    if not token:
        return None
    return verify_token(token)


@router.post("/projects")
async def create_project(request: ProjectCreate, token: str = ""):
    """创建新创业项目"""
    user_id = _validate_token(token)
    if user_id is None:
        return error_response(1003, "未登录或登录已过期")

    if not request.name or len(request.name.strip()) < 1:
        return error_response(1001, "项目名称不能为空")

    try:
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO projects (user_id, name, description) VALUES (?, ?, ?)",
                (user_id, request.name.strip(), request.description.strip()),
            )
            conn.commit()
            project_id = cursor.lastrowid

        logger.info("用户 %s 创建项目: %s (id=%s)", user_id, request.name, project_id)
        return success_response({
            "id": project_id,
            "name": request.name.strip(),
            "description": request.description.strip(),
            "stage": "构思",
            "stage_progress": 0.0,
            "created_at": None,  # 由前端重新获取完整数据
        })
    except Exception as e:
        logger.error("创建项目失败: %s", str(e))
        return error_response(2001, "创建项目失败")


@router.get("/projects")
async def list_projects(token: str = ""):
    """获取用户的所有项目"""
    user_id = _validate_token(token)
    if user_id is None:
        return error_response(1003, "未登录或登录已过期")

    try:
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id, name, description, stage, stage_progress, created_at, updated_at "
                "FROM projects WHERE user_id = ? ORDER BY updated_at DESC",
                (user_id,),
            )
            rows = cursor.fetchall()

        projects = []
        for row in rows:
            projects.append({
                "id": row["id"],
                "name": row["name"],
                "description": row["description"],
                "stage": row["stage"],
                "stage_progress": row["stage_progress"],
                "stage_emoji": STAGE_EMOJIS.get(row["stage"], "💡"),
                "created_at": row["created_at"],
                "updated_at": row["updated_at"],
            })

        return success_response({"projects": projects, "total": len(projects)})
    except Exception as e:
        logger.error("获取项目列表失败: %s", str(e))
        return error_response(2001, "获取项目列表失败")


@router.get("/projects/{project_id}")
async def get_project(project_id: int, token: str = ""):
    """获取单个项目详情"""
    user_id = _validate_token(token)
    if user_id is None:
        return error_response(1003, "未登录或登录已过期")

    try:
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id, name, description, stage, stage_progress, created_at, updated_at "
                "FROM projects WHERE id = ? AND user_id = ?",
                (project_id, user_id),
            )
            row = cursor.fetchone()

        if not row:
            return error_response(1002, "项目不存在")

        return success_response({
            "id": row["id"],
            "name": row["name"],
            "description": row["description"],
            "stage": row["stage"],
            "stage_progress": row["stage_progress"],
            "stage_emoji": STAGE_EMOJIS.get(row["stage"], "💡"),
            "created_at": row["created_at"],
            "updated_at": row["updated_at"],
        })
    except Exception as e:
        logger.error("获取项目详情失败: %s", str(e))
        return error_response(2001, "获取项目详情失败")


@router.put("/projects/{project_id}")
async def update_project(project_id: int, request: ProjectUpdate, token: str = ""):
    """更新项目信息"""
    user_id = _validate_token(token)
    if user_id is None:
        return error_response(1003, "未登录或登录已过期")

    try:
        with get_db() as conn:
            cursor = conn.cursor()
            # 验证项目归属
            cursor.execute(
                "SELECT id FROM projects WHERE id = ? AND user_id = ?",
                (project_id, user_id),
            )
            if not cursor.fetchone():
                return error_response(1002, "项目不存在")

            updates = []
            values = []
            if request.name is not None:
                updates.append("name = ?")
                values.append(request.name.strip())
            if request.description is not None:
                updates.append("description = ?")
                values.append(request.description.strip())
            if request.stage is not None:
                if request.stage not in STAGES:
                    return error_response(1001, f"无效的阶段，可选: {', '.join(STAGES)}")
                updates.append("stage = ?")
                values.append(request.stage)
            if request.stage_progress is not None:
                progress = max(0.0, min(1.0, request.stage_progress))
                updates.append("stage_progress = ?")
                values.append(progress)

            if not updates:
                return error_response(1001, "没有要更新的字段")

            updates.append("updated_at = CURRENT_TIMESTAMP")
            values.append(project_id)
            values.append(user_id)

            cursor.execute(
                f"UPDATE projects SET {', '.join(updates)} WHERE id = ? AND user_id = ?",
                values,
            )
            conn.commit()

        logger.info("用户 %s 更新项目 %s", user_id, project_id)
        return success_response({"message": "更新成功"})
    except Exception as e:
        logger.error("更新项目失败: %s", str(e))
        return error_response(2001, "更新项目失败")


@router.delete("/projects/{project_id}")
async def delete_project(project_id: int, token: str = ""):
    """删除项目"""
    user_id = _validate_token(token)
    if user_id is None:
        return error_response(1003, "未登录或登录已过期")

    try:
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "DELETE FROM projects WHERE id = ? AND user_id = ?",
                (project_id, user_id),
            )
            conn.commit()
            if cursor.rowcount == 0:
                return error_response(1002, "项目不存在")

        logger.info("用户 %s 删除项目 %s", user_id, project_id)
        return success_response({"message": "删除成功"})
    except Exception as e:
        logger.error("删除项目失败: %s", str(e))
        return error_response(2001, "删除项目失败")
