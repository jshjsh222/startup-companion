import logging
import requests

logger = logging.getLogger(__name__)

API_BASE_URL = "http://localhost:8000"
CHAT_API_PATH = "/api/chat"
AUTH_API_PATH = "/api"
PROJECT_API_PATH = "/api/projects"
NOTIFICATION_API_PATH = "/api/notifications"
REQUEST_TIMEOUT = 30


def _fail(msg: str) -> dict:
    """统一返回错误字典，避免重复构造。"""
    return {"reply": "", "thinking_chain": [], "error": msg}


# ─── 用户认证 ───

def register_user(phone: str, password: str) -> dict:
    """用户注册"""
    try:
        resp = requests.post(
            f"{API_BASE_URL}{AUTH_API_PATH}/register",
            json={"phone": phone, "password": password},
            timeout=REQUEST_TIMEOUT,
        )
        body = resp.json()
        if resp.status_code != 200 or body.get("code") != 0:
            return {"success": False, "msg": body.get("msg", "注册失败")}
        return {"success": True, "msg": "注册成功", "data": body.get("data", {})}
    except requests.exceptions.ConnectionError:
        return {"success": False, "msg": "服务暂时不可用，请检查后端是否已启用"}
    except Exception as exc:
        logger.warning("注册异常: %s", exc)
        return {"success": False, "msg": "注册失败，请稍后重试"}


def login_user(phone: str, password: str) -> dict:
    """用户登录"""
    try:
        resp = requests.post(
            f"{API_BASE_URL}{AUTH_API_PATH}/login",
            json={"phone": phone, "password": password},
            timeout=REQUEST_TIMEOUT,
        )
        body = resp.json()
        if resp.status_code != 200 or body.get("code") != 0:
            return {"success": False, "msg": body.get("msg", "登录失败")}
        data = body.get("data", {})
        return {
            "success": True,
            "msg": "登录成功",
            "token": data.get("token", ""),
            "user_id": data.get("user_id"),
            "role": data.get("role", "user"),
        }
    except requests.exceptions.ConnectionError:
        return {"success": False, "msg": "服务暂时不可用，请检查后端是否已启用"}
    except Exception as exc:
        logger.warning("登录异常: %s", exc)
        return {"success": False, "msg": "登录失败，请稍后重试"}


# ─── 聊天 ───

def call_agent_api(message: str, session_id: str = "demo", role: str = "general", token: str = "", custom_instruction: str = "") -> dict:
    """
    调用后端 Agent 聊天 API。

    Args:
        message:            用户输入的聊天消息。
        session_id:         会话 ID，默认为 "demo"。
        role:               AI 角色预设，可选 general/market/finance/legal/tech。
        token:              登录 Token，用于鉴权。
        custom_instruction: 用户自定义指令，附加到系统提示词。

    Returns:
        成功: {"reply": str, "thinking_chain": list}
        失败: {"reply": "", "thinking_chain": [], "error": str}
    """
    try:
        resp = requests.post(
            f"{API_BASE_URL}{CHAT_API_PATH}",
            json={"message": message, "session_id": session_id, "role": role, "token": token, "custom_instruction": custom_instruction},
            timeout=REQUEST_TIMEOUT,
        )
    except requests.exceptions.ConnectionError:
        return _fail("服务暂时不可用，请检查后端是否已启动")
    except requests.exceptions.Timeout:
        return _fail("请求超时，请稍后重试")
    except requests.exceptions.RequestException as exc:
        logger.warning("请求后端异常: %s", exc)
        return _fail("服务暂时不可用，请稍后重试")

    # 尝试解析 JSON（无论状态码，后端即使报错也可能有 JSON body）
    try:
        body = resp.json()
    except ValueError:
        return _fail("服务响应格式错误")

    if resp.status_code != 200 or body.get("code") != 0:
        return _fail(body.get("msg", "服务暂时不可用，请稍后重试"))

    data = body.get("data", {})
    return {
        "reply": data.get("reply", ""),
        "thinking_chain": data.get("thinking_chain", []),
    }


# ─── 工具函数 ───

def _api_get(path: str, token: str) -> dict:
    """通用 GET 请求"""
    try:
        sep = "&" if "?" in path else "?"
        resp = requests.get(f"{API_BASE_URL}{path}{sep}token={token}", timeout=REQUEST_TIMEOUT)
        body = resp.json()
        if body.get("code") != 0:
            return {"success": False, "msg": body.get("msg", "请求失败")}
        return {"success": True, "data": body.get("data", {})}
    except Exception as exc:
        logger.warning("API GET 异常: %s", exc)
        return {"success": False, "msg": "服务暂时不可用"}


def _api_post(path: str, token: str, json_data: dict) -> dict:
    """通用 POST 请求（token 作为 query param）"""
    try:
        resp = requests.post(f"{API_BASE_URL}{path}?token={token}", json=json_data, timeout=REQUEST_TIMEOUT)
        body = resp.json()
        if body.get("code") != 0:
            return {"success": False, "msg": body.get("msg", "请求失败")}
        return {"success": True, "data": body.get("data", {})}
    except Exception as exc:
        logger.warning("API POST 异常: %s", exc)
        return {"success": False, "msg": "服务暂时不可用"}


def _api_put(path: str, token: str, json_data: dict) -> dict:
    """通用 PUT 请求（token 作为 query param）"""
    try:
        resp = requests.put(f"{API_BASE_URL}{path}?token={token}", json=json_data, timeout=REQUEST_TIMEOUT)
        body = resp.json()
        if body.get("code") != 0:
            return {"success": False, "msg": body.get("msg", "请求失败")}
        return {"success": True, "data": body.get("data", {})}
    except Exception as exc:
        logger.warning("API PUT 异常: %s", exc)
        return {"success": False, "msg": "服务暂时不可用"}


def _api_delete(path: str, token: str) -> dict:
    """通用 DELETE 请求"""
    try:
        resp = requests.delete(f"{API_BASE_URL}{path}?token={token}", timeout=REQUEST_TIMEOUT)
        body = resp.json()
        if body.get("code") != 0:
            return {"success": False, "msg": body.get("msg", "请求失败")}
        return {"success": True, "data": body.get("data", {})}
    except Exception as exc:
        logger.warning("API DELETE 异常: %s", exc)
        return {"success": False, "msg": "服务暂时不可用"}


# ─── 项目 ───

def create_project(name: str, description: str, token: str) -> dict:
    return _api_post(PROJECT_API_PATH, token, {"name": name, "description": description})


def list_projects(token: str) -> dict:
    return _api_get(PROJECT_API_PATH, token)


def get_project(project_id: int, token: str) -> dict:
    return _api_get(f"{PROJECT_API_PATH}/{project_id}", token)


def update_project(project_id: int, token: str, **kwargs) -> dict:
    return _api_put(f"{PROJECT_API_PATH}/{project_id}", token, kwargs)


def delete_project(project_id: int, token: str) -> dict:
    return _api_delete(f"{PROJECT_API_PATH}/{project_id}", token)


# ─── 通知 ───

def list_notifications(token: str) -> dict:
    return _api_get(NOTIFICATION_API_PATH, token)


def mark_notification_read(notification_id: int, token: str) -> dict:
    return _api_put(f"{NOTIFICATION_API_PATH}/{notification_id}/read", token, {})


def mark_all_notifications_read(token: str) -> dict:
    return _api_put(f"{NOTIFICATION_API_PATH}/read-all", token, {})


# ─── 项目详情 ───

def get_project_detail(project_id: int, token: str) -> dict:
    return _api_get(f"{PROJECT_API_PATH}/{project_id}/detail", token)


def update_project_detail(project_id: int, token: str, **kwargs) -> dict:
    return _api_put(f"{PROJECT_API_PATH}/{project_id}/detail", token, kwargs)


# ─── 里程碑 ───

def create_milestone(project_id: int, token: str, title: str, description: str = "", due_date: str = "") -> dict:
    return _api_post(f"{PROJECT_API_PATH}/{project_id}/milestones", token,
                     {"title": title, "description": description, "due_date": due_date})


def update_milestone(project_id: int, milestone_id: int, token: str, **kwargs) -> dict:
    return _api_put(f"{PROJECT_API_PATH}/{project_id}/milestones/{milestone_id}", token, kwargs)


def delete_milestone(project_id: int, milestone_id: int, token: str) -> dict:
    return _api_delete(f"{PROJECT_API_PATH}/{project_id}/milestones/{milestone_id}", token)


# ─── 财务数据 ───

def add_financial(project_id: int, token: str, period: str, revenue: float = 0, cost: float = 0, profit: float = 0) -> dict:
    return _api_post(f"{PROJECT_API_PATH}/{project_id}/financials", token,
                     {"period": period, "revenue": revenue, "cost": cost, "profit": profit})


def delete_financial(project_id: int, financial_id: int, token: str) -> dict:
    return _api_delete(f"{PROJECT_API_PATH}/{project_id}/financials/{financial_id}", token)


# ─── 附件上传 ───

def upload_attachment(project_id: int, token: str, file, category: str = "") -> dict:
    """上传附件（使用 multipart/form-data）"""
    try:
        files = {"file": (file.name, file, "application/octet-stream")}
        data = {"category": category, "token": token}
        resp = requests.post(
            f"{API_BASE_URL}{PROJECT_API_PATH}/{project_id}/attachments",
            files=files, data=data, timeout=REQUEST_TIMEOUT)
        body = resp.json()
        if body.get("code") != 0:
            return {"success": False, "msg": body.get("msg", "上传失败")}
        return {"success": True, "data": body.get("data", {})}
    except Exception as exc:
        logger.warning("上传附件异常: %s", exc)
        return {"success": False, "msg": "上传失败"}


def delete_attachment(project_id: int, attachment_id: int, token: str) -> dict:
    return _api_delete(f"{PROJECT_API_PATH}/{project_id}/attachments/{attachment_id}", token)


# ─── 导出 ───

def export_project(project_id: int, token: str) -> dict:
    return _api_get(f"{PROJECT_API_PATH}/{project_id}/export", token)


# ─── 任务打卡 ───

def generate_tasks(project_id: int, token: str) -> dict:
    return _api_post(f"{PROJECT_API_PATH}/{project_id}/tasks/generate", token, {})


def list_tasks(project_id: int, token: str) -> dict:
    return _api_get(f"{PROJECT_API_PATH}/{project_id}/tasks", token)


def update_task(project_id: int, task_id: int, token: str, **kwargs) -> dict:
    return _api_put(f"{PROJECT_API_PATH}/{project_id}/tasks/{task_id}", token, kwargs)


def submit_checkin(task_id: int, token: str, content: str = "", files: list = None) -> dict:
    """提交打卡（multipart）"""
    try:
        import os
        req_files = []
        if files:
            for f in files:
                data = f.getvalue() if hasattr(f, 'getvalue') else f.read() if hasattr(f, 'read') else b""
                name = f.name if hasattr(f, 'name') else "file.jpg"
                req_files.append(("files", (name, data, "application/octet-stream")))
        data = {"content": content, "token": token}
        resp = requests.post(
            f"{API_BASE_URL}/api/tasks/{task_id}/checkin",
            data=data, files=req_files, timeout=REQUEST_TIMEOUT)
        body = resp.json()
        if body.get("code") != 0:
            return {"success": False, "msg": body.get("msg", "提交失败")}
        return {"success": True, "data": body.get("data", {})}
    except Exception as exc:
        logger.warning("提交打卡异常: %s", exc)
        return {"success": False, "msg": "提交失败"}


def request_extension(task_id: int, token: str, reason: str, new_deadline: str = "") -> dict:
    return _api_post(f"/api/tasks/{task_id}/extend", token,
                     {"reason": reason, "new_deadline": new_deadline})


def task_history(task_id: int, token: str) -> dict:
    return _api_get(f"/api/tasks/{task_id}/history", token)


# ─── 会话管理 ───

def list_sessions(token: str) -> dict:
    return _api_get("/api/sessions", token)

def create_session(token: str, title: str = "新对话") -> dict:
    return _api_post("/api/sessions", token, {"title": title})

def delete_session(session_id: int, token: str) -> dict:
    return _api_delete(f"/api/sessions/{session_id}", token)

def rename_session(session_id: int, token: str, title: str) -> dict:
    return _api_put(f"/api/sessions/{session_id}", token, {"title": title})

def list_session_messages(session_id: int, token: str) -> dict:
    return _api_get(f"/api/sessions/{session_id}/messages", token)

def save_session_message(session_id: int, role: str, content: str, thinking_chain_json: str, token: str) -> dict:
    return _api_post(f"/api/sessions/{session_id}/messages", token, {
        "session_id": session_id, "role": role, "content": content,
        "thinking_chain_json": thinking_chain_json})


# ─── 课程 ───

def list_courses(category: str = "", token: str = "") -> dict:
    return _api_get(f"/api/courses?category={category}", token)


def get_course_detail(course_id: int, token: str) -> dict:
    return _api_get(f"/api/courses/{course_id}", token)


def purchase_course(course_id: int, token: str) -> dict:
    return _api_post(f"/api/courses/{course_id}/purchase", token, {})


def update_lesson_progress(course_id: int, lesson_id: int, token: str, completed: int = 0, progress: float = 0.0) -> dict:
    return _api_post(f"/api/courses/{course_id}/lessons/{lesson_id}/progress", token,
                     {"completed": completed, "progress": progress})


def get_user_learning(token: str) -> dict:
    return _api_get("/api/user/learning", token)


# ─── 社群 ───

def list_posts(topic: str = "", token: str = "") -> dict:
    return _api_get(f"/api/community/posts?topic={topic}", token)


def create_post(content: str, title: str = "", topic_tag: str = "", token: str = "") -> dict:
    return _api_post("/api/community/posts", token,
                     {"content": content, "title": title, "topic_tag": topic_tag})


def delete_post(post_id: int, token: str) -> dict:
    return _api_delete(f"/api/community/posts/{post_id}", token)


def list_comments(post_id: int, token: str) -> dict:
    return _api_get(f"/api/community/posts/{post_id}/comments", token)


def create_comment(post_id: int, content: str, token: str) -> dict:
    return _api_post(f"/api/community/posts/{post_id}/comments", token, {"content": content})


def toggle_like(post_id: int, token: str) -> dict:
    return _api_post(f"/api/community/posts/{post_id}/like", token, {})


def send_message(to_user_id: int, content: str, token: str) -> dict:
    return _api_post("/api/community/messages", token, {"to_user_id": to_user_id, "content": content})


def list_messages(token: str) -> dict:
    return _api_get("/api/community/messages", token)


def list_events(token: str) -> dict:
    return _api_get("/api/community/events", token)


def register_event(event_id: int, token: str) -> dict:
    return _api_post(f"/api/community/events/{event_id}/register", token, {})


# ═══════════════════════════════════════════
#  管理员后台 API
# ═══════════════════════════════════════════

def admin_stats(token: str) -> dict:
    return _api_get("/api/admin/stats", token)


def admin_list_users(token: str) -> dict:
    return _api_get("/api/admin/users", token)


def admin_create_course(token: str, title: str, description: str = "",
                         category: str = "", cover_emoji: str = "📚", author: str = "") -> dict:
    return _api_post("/api/admin/courses", token, {
        "title": title, "description": description,
        "category": category, "cover_emoji": cover_emoji, "author": author})


def admin_update_course(token: str, course_id: int, **kwargs) -> dict:
    return _api_put(f"/api/admin/courses/{course_id}", token, kwargs)


def admin_delete_course(token: str, course_id: int) -> dict:
    return _api_delete(f"/api/admin/courses/{course_id}", token)


def admin_add_lesson(token: str, course_id: int, title: str,
                      content: str = "", duration: str = "10:00") -> dict:
    return _api_post(f"/api/admin/courses/{course_id}/lessons", token, {
        "title": title, "content": content, "duration": duration})


def admin_delete_post(token: str, post_id: int) -> dict:
    return _api_delete(f"/api/admin/posts/{post_id}", token)


def admin_delete_event(token: str, event_id: int) -> dict:
    return _api_delete(f"/api/admin/events/{event_id}", token)


def admin_send_notification(token: str, title: str, content: str, target: str = "all") -> dict:
    return _api_post("/api/admin/notifications", token, {
        "title": title, "content": content, "target": target})


# ═══════════════════════════════════════════
#  RAG 知识库 API
# ═══════════════════════════════════════════

def admin_knowledge_stats(token: str) -> dict:
    return _api_get("/api/admin/knowledge/stats", token)


def admin_knowledge_add(token: str, doc_id: str, title: str, content: str,
                         category: str = "通用", course_id: int = 0) -> dict:
    return _api_post("/api/admin/knowledge/add", token, {
        "doc_id": doc_id, "title": title, "content": content,
        "category": category, "course_id": course_id})


def admin_knowledge_list(token: str) -> dict:
    return _api_get("/api/admin/knowledge/list", token)


def admin_knowledge_delete(token: str, doc_id: str) -> dict:
    return _api_delete(f"/api/admin/knowledge/{doc_id}", token)


def admin_knowledge_search(token: str, query: str, top_k: int = 3) -> dict:
    return _api_post("/api/admin/knowledge/search", token, {
        "query": query, "top_k": top_k})