import os
import sys
from pathlib import Path

# 添加项目根目录到 Python 路径，以便导入根目录的 database.py
sys.path.append(str(Path(__file__).parent.parent))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from config import get_config
from database import init_db
from routers import health, auth, agent
from middleware.error_handler import add_error_middleware

# 创建 FastAPI 应用实例
app = FastAPI(title="创业陪跑 Agent API", version="1.0.0")

# 配置 CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 在生产环境中应限制为特定域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 挂载路由
app.include_router(health.router, prefix="/api", tags=["health"])
app.include_router(auth.router, prefix="/api", tags=["auth"])
app.include_router(agent.router, prefix="/api", tags=["agent"])

# 添加全局异常处理中间件
add_error_middleware(app)

@app.on_event("startup")
async def startup_event():
    """启动时初始化数据库"""
    print("正在初始化数据库...")
    init_db()
    print("数据库初始化完成")

@app.get("/")
async def root():
    return {"message": "创业陪跑 Agent API"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)