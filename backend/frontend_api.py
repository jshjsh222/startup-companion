import logging
import requests

logger = logging.getLogger(__name__)

API_BASE_URL = "http://localhost:8000"
CHAT_API_PATH = "/api/chat"
REQUEST_TIMEOUT = 30


def _fail(msg: str) -> dict:
    """统一返回错误字典，避免重复构造。"""
    return {"reply": "", "thinking_chain": [], "error": msg}


def call_agent_api(message: str, session_id: str = "demo") -> dict:
    """
    调用后端 Agent 聊天 API。

    Args:
        message:    用户输入的聊天消息。
        session_id: 会话 ID，默认为 "demo"。

    Returns:
        成功: {"reply": str, "thinking_chain": list}
        失败: {"reply": "", "thinking_chain": [], "error": str}
    """
    try:
        resp = requests.post(
            f"{API_BASE_URL}{CHAT_API_PATH}",
            json={"message": message, "session_id": session_id},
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