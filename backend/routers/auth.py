from fastapi import APIRouter
from pydantic import BaseModel
from utils.response import success_response, error_response

router = APIRouter()

class LoginRequest(BaseModel):
    phone: str
    password: str

class RegisterRequest(BaseModel):
    phone: str
    password: str

@router.post("/login")
async def login(request: LoginRequest):
    """
    用户登录接口 - 模拟实现
    """
    # TODO: 实现真实的登录逻辑
    # 暂时返回模拟 token
    return success_response({
        "token": "mock_token_for_development",
        "user_id": 1,
        "expires_in": 3600
    })

@router.post("/register")
async def register(request: RegisterRequest):
    """
    用户注册接口 - 模拟实现
    """
    # TODO: 实现真实的注册逻辑
    # 暂时返回成功
    return success_response({
        "message": "注册成功",
        "user_id": 1
    })