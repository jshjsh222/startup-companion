from fastapi import APIRouter
from utils.response import success_response

router = APIRouter()

@router.get("/health")
async def health_check():
    """
    健康检查接口
    """
    return success_response({"status": "running"})