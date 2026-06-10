import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

def get_config():
    """
    获取配置信息
    """
    return {
        "DEEPSEEK_API_KEY": os.getenv("DEEPSEEK_API_KEY"),
        "DATABASE_PATH": os.getenv("DATABASE_PATH", "../data.db"),
        "LOG_LEVEL": os.getenv("LOG_LEVEL", "INFO")
    }