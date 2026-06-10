import sqlite3
import os
from contextlib import contextmanager
from typing import Optional

def get_db_path() -> str:
    """获取数据库文件路径，从环境变量读取，默认为 ../data.db"""
    # 从环境变量读取，如果不存在则使用默认值
    return os.getenv("DATABASE_PATH", "../data.db")

@contextmanager
def get_db():
    """
    获取数据库连接，支持上下文管理
    """
    conn = sqlite3.connect(get_db_path())
    conn.row_factory = sqlite3.Row  # 使结果可以通过列名访问
    try:
        yield conn
    finally:
        conn.close()

def init_db():
    """
    初始化数据库，创建所需表格
    """
    db_path = get_db_path()
    
    # 确保目录存在
    os.makedirs(os.path.dirname(os.path.abspath(db_path)), exist_ok=True) if os.path.dirname(db_path) else None
    
    with get_db() as conn:
        cursor = conn.cursor()
        
        # 创建 users 表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY,
                phone TEXT UNIQUE,
                password_hash TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # 创建 sessions 表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS sessions (
                id INTEGER PRIMARY KEY,
                user_id INTEGER,
                title TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # 创建 messages 表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY,
                session_id INTEGER,
                role TEXT,
                content TEXT,
                thinking_chain_json TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # 创建 knowledge_docs 表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS knowledge_docs (
                id INTEGER PRIMARY KEY,
                title TEXT,
                content TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        conn.commit()

if __name__ == "__main__":
    init_db()
    print(f"数据库初始化完成，路径: {get_db_path()}")