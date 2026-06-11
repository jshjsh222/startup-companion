import os
import sys
from pathlib import Path

# 添加项目根目录到 Python 路径，以便导入根目录的 database.py
sys.path.append(str(Path(__file__).parent.parent))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from config import get_config
from database import init_db
from routers import health, auth, agent, project, notification, project_detail, task, course, community, session_mgr, admin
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
app.include_router(project.router, prefix="/api", tags=["project"])
app.include_router(notification.router, prefix="/api", tags=["notification"])
app.include_router(project_detail.router, prefix="/api", tags=["project_detail"])
app.include_router(task.router, prefix="/api", tags=["task"])
app.include_router(course.router, prefix="/api", tags=["course"])
app.include_router(community.router, prefix="/api", tags=["community"])
app.include_router(session_mgr.router, prefix="/api", tags=["session"])
app.include_router(admin.router, prefix="/api", tags=["admin"])

# 添加全局异常处理中间件
add_error_middleware(app)

@app.on_event("startup")
async def startup_event():
    """启动时初始化数据库和预设数据"""
    print("正在初始化数据库...")
    init_db()
    print("数据库初始化完成")
    # 初始化预设课程数据
    from routers.course import seed_courses
    seed_courses()
    print("预设课程数据初始化完成")
    from routers.community import seed_events
    seed_events()
    print("预设活动数据初始化完成")
    # 创建默认管理员账号（如果不存在）
    from database import get_db
    import hashlib, secrets
    with get_db() as conn:
        cur = conn.cursor()
        cur.execute("SELECT id FROM users WHERE role='admin'")
        if not cur.fetchone():
            salt = secrets.token_hex(8)
            pw_hash = hashlib.sha256(("admin123" + salt).encode()).hexdigest()
            cur.execute(
                "INSERT INTO users (phone, password_hash, role) VALUES (?, ?, 'admin')",
                ("13800000000", f"{salt}:{pw_hash}"))
            conn.commit()
            print("✅ 默认管理员账号已创建: 13800000000 / admin123")

@app.get("/")
async def root():
    return {"message": "创业陪跑 Agent API"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)