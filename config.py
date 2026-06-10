import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 从环境变量读取 API 密钥
DASHSCOPE_API_KEY = os.getenv("DASHSCOPE_API_KEY")
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")