import os
from dotenv import load_dotenv

load_dotenv()

# 前端配置（后端配置在 backend/config.py）
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")