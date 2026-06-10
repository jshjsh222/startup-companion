import streamlit as st
import time
from config import *
from theme import apply_theme
from components import *
from backend.frontend_api import call_agent_api

# 应用主题
apply_theme()

# PWA 支持
st.markdown("""
<link rel="manifest" href="data:application/json;base64,ewogICJuYW1lIjogIuWbvueJhSIsCiAgInNob3J0X25hbWUiOiAi5Zu+54mHIiwKICAic3RhcnRfdXJsIjogIi4iLAogICJkaXNwbGF5IjogInN0YW5kbG9uZSIsCiAgImJhY2tncm91bmRfY29sb3IiOiAiIzBCMEYxOSIsCiAgInRoZW1lX2NvbG9yIjogIiM3QzNBRUQiCn0=">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
""", unsafe_allow_html=True)

# 初始化会话状态
if 'messages' not in st.session_state:
    st.session_state.messages = []

if 'current_session' not in st.session_state:
    st.session_state.current_session = "新对话"

# 移动端适配
col_sidebar, col_main = st.columns([1, 4])

with col_sidebar:
    with st.sidebar:
        # Logo
        st.title("🤖 创业陪跑 Agent")
        
        # 新对话按钮
        if st.button("🆕 新对话"):
            st.session_state.messages = []
            st.session_state.current_session = "新对话"
            st.rerun()
        
        st.divider()
        
        # 静态会话历史
        st.subheader("📋 会话历史")
        sessions = ["市场分析报告", "融资策略咨询", "法律风险排查"]
        for session in sessions:
            if st.button(session, key=f"session_{session}"):
                st.session_state.current_session = session
                st.session_state.messages = [
                    {"role": "user", "content": "我想在成都开一家宠物咖啡馆"},
                    {"role": "assistant", "content": "好的，我已经为您准备了关于在成都开设宠物咖啡馆的详细分析报告...", "thinking_chain": [
                        {"type": "think", "content": "分析用户需求，了解宠物咖啡馆市场"},
                        {"type": "action", "content": "收集成都宠物咖啡馆市场数据"},
                        {"type": "observation", "content": "发现成都宠物市场规模较大，竞争相对较小"},
                        {"type": "deliver", "content": "生成宠物咖啡馆开业建议"}
                    ]}
                ]
                st.rerun()
        
        st.divider()
        
        # 知识库状态
        st.subheader("📚 知识库")
        st.success("✅ 已就绪")
        
        st.divider()
        
        # 统计卡片
        st.subheader("📊 统计数据")
        stat_card("搜索次数", "3")
        stat_card("爬虫次数", "1") 
        stat_card("画布次数", "2")

with col_main:
    # 主区域标题
    st.header(f"💬 {st.session_state.current_session}")
    
    # 对话历史显示
    if not st.session_state.messages:
        # 显示欢迎消息
        with st.container():
            st.markdown("""
            <div style="
                background: linear-gradient(135deg, #7C3AED, #A78BFA);
                border-radius: 12px;
                padding: 24px;
                text-align: center;
                margin: 20px 0;
            ">
                <h2 style="color: white; margin: 0;">欢迎使用创业陪跑 Agent</h2>
                <p style="color: rgba(255,255,255,0.8); margin: 10px 0 0 0;">我是您的创业智能助手，随时为您提供专业的创业咨询服务</p>
            </div>
            """, unsafe_allow_html=True)
        
        # 预设对话示例
        st.subheader("💡 示例对话")
        example_messages = [
            {"role": "user", "content": "我想在成都开一家宠物咖啡馆"},
            {"role": "assistant", "content": "好的！我已为您分析了在成都开设宠物咖啡馆的可行性，并制定了一份详细的行动计划：\n\n1. 市场定位：面向年轻养宠人群，主打萌宠互动体验\n2. 选址建议：推荐在武侯区、锦江区等人流密集且允许宠物进入的商业区\n3. 投资预算：初期投入约20-30万元\n4. 运营要点：注重宠物安全与客户体验\n\n您可以进一步咨询具体细节，我会为您深度解答。", "thinking_chain": [
                {"type": "think", "content": "分析用户需求，了解宠物咖啡馆市场"},
                {"type": "action", "content": "收集成都宠物咖啡馆市场数据"},
                {"type": "observation", "content": "发现成都宠物市场规模较大，竞争相对较小"},
                {"type": "deliver", "content": "生成宠物咖啡馆开业建议"}
            ]}
        ]
        
        for msg in example_messages:
            if msg["role"] == "user":
                message_bubble(msg["role"], msg["content"])
            else:
                message_bubble(msg["role"], msg["content"], msg.get("thinking_chain"))
    else:
        # 显示实际对话历史
        for msg in st.session_state.messages:
            if msg["role"] == "user":
                message_bubble(msg["role"], msg["content"])
            else:
                message_bubble(msg["role"], msg["content"], msg.get("thinking_chain"))

    # 底部输入框
    st.divider()
    with st.form("message_form", clear_on_submit=True):
        user_input = st.text_input("请输入您的问题...", key="user_input")
        submitted = st.form_submit_button("发送")
        
        if submitted and user_input:
            # 添加用户消息到历史
            st.session_state.messages.append({"role": "user", "content": user_input})
            
            # 显示用户消息
            message_bubble("user", user_input)
            
            # 显示加载指示器
            with st.spinner():
                loading_placeholder = st.empty()
                with loading_placeholder.container():
                    loading_indicator("正在思考并生成回答...")
                
                # 调用后端 API 获取真实回复
                api_result = call_agent_api(user_input)
                
                # 清除加载指示器
                loading_placeholder.empty()
                
                if "error" in api_result:
                    # 显示错误信息
                    st.error(api_result["error"])
                    
                    # 添加错误提示到消息历史
                    st.session_state.messages.append({
                        "role": "assistant", 
                        "content": api_result["error"],
                        "thinking_chain": []
                    })
                    
                    # 显示错误消息
                    message_bubble("assistant", api_result["error"], [])
                else:
                    # 获取 API 返回的回复和思考链
                    reply = api_result["reply"]
                    thinking_chain = api_result["thinking_chain"]
                    
                    # 添加真实回复到历史
                    st.session_state.messages.append({
                        "role": "assistant", 
                        "content": reply,
                        "thinking_chain": thinking_chain
                    })
                    
                    # 显示真实回复
                    message_bubble("assistant", reply, thinking_chain)
                
                # 重新运行以更新界面
                st.rerun()

# 移动端适配脚本
st.markdown("""
<script>
// 检测屏幕宽度并调整布局
function adjustLayout() {
    const isMobile = window.innerWidth < 768;
    const sidebar = document.querySelector('[data-testid="stSidebar"]');
    if (sidebar) {
        sidebar.style.display = isMobile ? 'none' : 'block';
    }
}

// 页面加载和窗口大小改变时执行
window.addEventListener('load', adjustLayout);
window.addEventListener('resize', adjustLayout);
</script>
""", unsafe_allow_html=True)