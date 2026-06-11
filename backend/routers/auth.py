import hashlib
import secrets
import time
from fastapi import APIRouter
from pydantic import BaseModel
from utils.response import success_response, error_response
from utils.logger import get_logger
from database import get_db

router = APIRouter()
logger = get_logger(__name__)

# 简易内存 Token 存储（生产环境应使用 Redis 或 JWT）
_tokens: dict[str, dict] = {}

class LoginRequest(BaseModel):
    phone: str
    password: str

class RegisterRequest(BaseModel):
    phone: str
    password: str

def _hash_password(password: str, salt: str = "") -> str:
    """SHA256 加盐哈希"""
    return hashlib.sha256((password + salt).encode()).hexdigest()

def _generate_token() -> str:
    """生成随机 Token"""
    return secrets.token_hex(32)

@router.post("/register")
async def register(request: RegisterRequest):
    """
    用户注册接口
    """
    if not request.phone or len(request.phone) < 5:
        return error_response(1001, "手机号格式不正确")
    if not request.password or len(request.password) < 6:
        return error_response(1001, "密码长度不能少于6位")

    try:
        with get_db() as conn:
            cursor = conn.cursor()
            # 检查是否已存在
            cursor.execute("SELECT id FROM users WHERE phone = ?", (request.phone,))
            if cursor.fetchone():
                return error_response(1002, "该手机号已注册")

            salt = secrets.token_hex(8)
            password_hash = _hash_password(request.password, salt)
            cursor.execute(
                "INSERT INTO users (phone, password_hash) VALUES (?, ?)",
                (request.phone, f"{salt}:{password_hash}")
            )
            conn.commit()
            user_id = cursor.lastrowid

        logger.info("用户注册成功: phone=%s, id=%s", request.phone, user_id)
        return success_response({"message": "注册成功", "user_id": user_id})
    except Exception as e:
        logger.error("注册失败: %s", str(e))
        return error_response(2001, "注册失败，请稍后重试")

@router.post("/login")
async def login(request: LoginRequest):
    """
    用户登录接口
    """
    if not request.phone or not request.password:
        return error_response(1001, "手机号和密码不能为空")

    try:
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id, password_hash, role FROM users WHERE phone = ?",
                (request.phone,)
            )
            row = cursor.fetchone()

        if not row:
            return error_response(1002, "手机号未注册")

        user_id = row["id"]
        role = row["role"] if "role" in row.keys() else "user"

        stored = row["password_hash"]
        if ":" not in stored:
            return error_response(2001, "账号数据异常")

        salt, hashed = stored.split(":", 1)
        if _hash_password(request.password, salt) != hashed:
            return error_response(1003, "密码错误")

        # 生成 Token
        token = _generate_token()
        _tokens[token] = {"user_id": user_id, "expires_at": time.time() + 86400 * 7}

        logger.info("用户登录成功: phone=%s, id=%s, role=%s", request.phone, user_id, role)
        return success_response({
            "token": token,
            "user_id": user_id,
            "role": role,
        })
    except Exception as e:
        logger.error("登录失败: %s", str(e))
        return error_response(2001, "登录失败，请稍后重试")

def verify_token(token: str) -> int | None:
    """验证 Token，返回 user_id 或 None"""
    data = _tokens.get(token)
    if not data:
        return None
    if data["expires_at"] < time.time():
        _tokens.pop(token, None)
        return None
    return data["user_id"]