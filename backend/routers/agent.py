import openai
from fastapi import APIRouter
from pydantic import BaseModel
from config import get_config
from utils.response import success_response, error_response
from utils.logger import get_logger

router = APIRouter()
logger = get_logger(__name__)

class ChatRequest(BaseModel):
    message: str
    session_id: str

@router.post("/chat")
async def chat(request: ChatRequest):
    """
    与AI代理聊天接口
    """
    try:
        # 从配置中获取 API 密钥
        config = get_config()
        api_key = config.get("DEEPSEEK_API_KEY")
        
        if not api_key:
            logger.error("DEEPSEEK_API_KEY 未配置")
            return error_response(2001, "模型调用失败：API密钥未配置")
        
        # 配置 OpenAI 客户端
        client = openai.OpenAI(
            api_key=api_key,
            base_url="https://api.deepseek.com"
        )
        
        # 构建消息列表
        messages = [
            {
                "role": "system", 
                "content": "你是一个专业的创业顾问，专门为创业者提供市场分析、商业模式、融资策略等方面的建议。请以专业、友好的态度回答用户的问题。"
            },
            {
                "role": "user", 
                "content": request.message
            }
        ]
        
        # 调用 DeepSeek 模型
        response = client.chat.completions.create(
            model="deepseek-chat",
            messages=messages,
            temperature=0.7,
            max_tokens=1000
        )
        
        # 获取回复内容
        content = response.choices[0].message.content
        
        # 模拟思考链
        thinking_chain = [
            {"step": "思考", "content": f"正在分析用户关于「{request.message[:20]}...」的问题"},
            {"step": "分析", "content": "收集相关信息并整理思路"},
            {"step": "总结", "content": "形成最终的专业建议"}
        ]
        
        return success_response({
            "reply": content,
            "thinking_chain": thinking_chain
        })
        
    except Exception as e:
        logger.error(f"模型调用失败: {str(e)}", exc_info=True)
        return error_response(2001, "模型调用失败")