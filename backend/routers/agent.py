import openai
import datetime
from fastapi import APIRouter, Header, HTTPException
from pydantic import BaseModel
from config import get_config
from utils.response import success_response, error_response
from utils.logger import get_logger
from routers.auth import verify_token

router = APIRouter()
logger = get_logger(__name__)

# ─── 全局每日 AI 调用限流（免费版防刷） ───
DAILY_AI_LIMIT = 500  # 全站每日最多 500 次 AI 对话
_ai_counter_date = None
_ai_counter = 0


def _check_ai_limit() -> bool:
    """检查是否超过每日调用上限"""
    global _ai_counter_date, _ai_counter
    today = datetime.date.today()
    if _ai_counter_date != today:
        _ai_counter_date = today
        _ai_counter = 0
    if _ai_counter >= DAILY_AI_LIMIT:
        return False
    _ai_counter += 1
    return True


class ChatRequest(BaseModel):
    message: str
    session_id: str
    role: str = "general"
    token: str = ""
    custom_instruction: str = ""

# 角色预设 → 系统提示词映射
ROLE_PROMPTS = {
    "general": (
        "你是一位资深的创业导师（创业陪跑 Agent），拥有丰富的创业实战和投资经验。"
        "你的使命是陪伴创业者从0到1，提供市场分析、商业模式设计、融资策略、团队建设等全方位指导。"
        "请以专业、热情、务实的风格回答问题，给出可操作的建议。"
    ),
    "market": (
        "你是一位顶尖的市场分析专家，擅长行业研究、竞争分析和用户洞察。"
        "请用数据和框架（如PEST、波特五力、SWOT）进行严谨的市场分析，"
        "给出有数据支撑的市场判断和进入策略。"
    ),
    "finance": (
        "你是一位经验丰富的财务顾问和CFO，擅长创业财务规划、估值建模和融资策略。"
        "请从财务角度提供专业建议，包括预算规划、成本控制、现金流管理、"
        "股权结构设计、估值方法和融资条款分析。"
    ),
    "legal": (
        "你是一位专业的创业法律顾问律师，精通公司法、知识产权法、劳动法和合同法。"
        "请从法律合规角度提供建议，涵盖公司注册类型选择、股权架构、"
        "知识产权保护、劳动合同、融资协议审查等。"
        "注意：你的回答仅供参考，不能替代正式法律意见。"
    ),
    "tech": (
        "你是一位经验丰富的技术合伙人（CTO），擅长技术架构设计、产品开发和团队管理。"
        "请从技术角度提供建议，包括技术栈选型、MVP开发策略、"
        "系统架构设计、技术团队搭建、技术债务管理等。"
    ),
}

@router.post("/chat")
async def chat(request: ChatRequest):
    """
    与AI代理聊天接口
    """
    try:
        # Token 鉴权
        if not request.token:
            return error_response(1003, "未登录，请先登录")
        user_id = verify_token(request.token)
        if user_id is None:
            return error_response(1003, "登录已过期，请重新登录")

        # 从配置中获取 API 密钥
        config = get_config()
        api_key = config.get("DEEPSEEK_API_KEY")

        if not api_key:
            logger.error("DEEPSEEK_API_KEY 未配置")
            return error_response(2001, "模型调用失败：API密钥未配置")

        # 检查全局每日调用上限
        if not _check_ai_limit():
            logger.warning("AI 每日调用次数已用尽")
            return error_response(2002, "今日 AI 对话次数已用完，请明天再试")

        # 选择角色提示词
        system_prompt = ROLE_PROMPTS.get(request.role, ROLE_PROMPTS["general"])
        
        # 如果用户有自定义指令，追加到系统提示词
        if request.custom_instruction:
            system_prompt += f"\n\n【用户附加指令】\n{request.custom_instruction}"

        # ─── RAG 知识库检索 ───
        try:
            from rag.knowledge_base import search as rag_search
            rag_results = rag_search(request.message, top_k=3)
            if rag_results:
                rag_context = "\n\n【知识库参考信息】\n"
                for i, r in enumerate(rag_results, 1):
                    rag_context += f"[{i}] {r['title']}：{r['content'][:300]}\n"
                rag_context += "\n请结合上述参考信息回答用户的问题。如果参考信息与问题无关，请忽略。"
                system_prompt += rag_context
                logger.info("RAG 检索到 %d 条相关文档", len(rag_results))
        except Exception as e:
            logger.warning("RAG 检索失败（跳过）: %s", str(e))
        
        # 配置 OpenAI 客户端
        client = openai.OpenAI(
            api_key=api_key,
            base_url="https://api.deepseek.com"
        )
        
        # 构建消息列表
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": request.message}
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
        # 去掉 markdown 符号
        content = content.replace("**", "").replace("*", "").replace("#", "")
        
        # 模拟思考链
        thinking_chain = [
            {"type": "think", "content": f"正在分析用户关于「{request.message[:20]}...」的问题"},
            {"type": "action", "content": f"以{list(ROLE_PROMPTS.keys()).index(request.role) if request.role in ROLE_PROMPTS else 0}号角色身份分析问题"},
            {"type": "observation", "content": "整合专业知识库，得出关键洞察"},
            {"type": "deliver", "content": "形成最终的专业建议"}
        ]
        
        return success_response({
            "reply": content,
            "thinking_chain": thinking_chain
        })
        
    except Exception as e:
        logger.error(f"模型调用失败: {str(e)}", exc_info=True)
        return error_response(2001, "模型调用失败")