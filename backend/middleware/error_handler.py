from fastapi import Request, HTTPException
from fastapi.responses import JSONResponse
from utils.response import error_response
from utils.logger import get_logger

logger = get_logger(__name__)

async def handle_exception(request: Request, exc: Exception):
    """
    全局异常处理器
    """
    logger.error(f"服务器内部错误: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content=error_response(9999, "服务器内部错误")
    )

def add_error_middleware(app):
    """
    为 FastAPI 应用添加全局异常处理中间件
    """
    app.add_exception_handler(Exception, handle_exception)