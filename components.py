import streamlit as st
from datetime import datetime

def message_bubble(role, content, thinking_chain=None):
    """
    消息气泡组件
    
    Args:
        role: 'user' 或 'assistant'
        content: 消息内容
        thinking_chain: 思考链列表，每个元素包含 type 和 content
    """
    if role == 'user':
        with st.container():
            st.markdown(
                f"""
                <div style="
                    background-color: rgba(124, 58, 237, 0.2);
                    border-radius: 12px;
                    padding: 16px;
                    margin: 10px 0;
                    border-left: 3px solid #7C3AED;
                    max-width: 80%;
                    float: right;
                ">
                    <div style="color: white; font-size: 16px;">{content}</div>
                </div>
                <div style="clear: both;"></div>
                """, 
                unsafe_allow_html=True
            )
    else:  # assistant
        with st.container():
            st.markdown(
                f"""
                <div style="
                    background-color: rgba(255,255,255,0.05);
                    border-radius: 12px;
                    padding: 16px;
                    margin: 10px 0;
                    border-left: 3px solid #A78BFA;
                    max-width: 80%;
                    float: left;
                ">
                    <div style="color: white; font-size: 16px;">{content}</div>
                </div>
                <div style="clear: both;"></div>
                """, 
                unsafe_allow_html=True
            )
            
            # 如果有思考链，则显示
            if thinking_chain:
                with st.expander("🔍 查看思考过程", expanded=False):
                    for step in thinking_chain:
                        thinking_step(step['type'], step['content'])

def thinking_step(step_type, content):
    """
    思考步骤组件
    
    Args:
        step_type: 'think', 'action', 'observation', 'deliver'
        content: 步骤内容
    """
    type_mapping = {
        'think': {'class': 'think-step', 'label': '思考'},
        'action': {'class': 'action-step', 'label': '行动'},
        'observation': {'class': 'observation-step', 'label': '观察'},
        'deliver': {'class': 'deliver-step', 'label': '交付'}
    }
    
    if step_type not in type_mapping:
        step_type = 'think'  # 默认值
        
    type_info = type_mapping[step_type]
    
    st.markdown(
        f"""
        <div class="thinking-chain">
            <strong class="{type_info['class']}">{type_info['label']}:</strong> 
            <span style="color: rgba(255,255,255,0.8);">{content}</span>
        </div>
        """, 
        unsafe_allow_html=True
    )

def loading_indicator(text="思考中..."):
    """
    加载指示器组件
    
    Args:
        text: 显示的文本
    """
    st.markdown(
        f"""
        <div style="
            display: flex;
            align-items: center;
            justify-content: center;
            padding: 20px;
            color: #A78BFA;
        ">
            <div style="
                width: 20px;
                height: 20px;
                border: 2px solid #A78BFA;
                border-top: 2px solid transparent;
                border-radius: 50%;
                animation: spin 1s linear infinite;
                margin-right: 10px;
            "></div>
            <span>{text}</span>
        </div>
        
        <style>
            @keyframes spin {{
                0% {{ transform: rotate(0deg); }}
                100% {{ transform: rotate(360deg); }}
            }}
        </style>
        """, 
        unsafe_allow_html=True
    )

def empty_state(icon, text):
    """
    空状态组件
    
    Args:
        icon: 图标（emoji 或文字）
        text: 描述文本
    """
    st.markdown(
        f"""
        <div style="
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            padding: 40px 20px;
            text-align: center;
            color: rgba(255,255,255,0.6);
        ">
            <div style="font-size: 48px; margin-bottom: 16px;">{icon}</div>
            <div style="font-size: 16px;">{text}</div>
        </div>
        """, 
        unsafe_allow_html=True
    )

def stat_card(label, value):
    """
    统计卡片组件
    
    Args:
        label: 标签
        value: 数值
    """
    st.markdown(
        f"""
        <div style="
            background: linear-gradient(135deg, #7C3AED, #A78BFA);
            border-radius: 12px;
            padding: 16px;
            text-align: center;
            margin: 10px 0;
        ">
            <div style="font-size: 24px; font-weight: bold; color: white;">{value}</div>
            <div style="font-size: 14px; color: rgba(255,255,255,0.8); margin-top: 4px;">{label}</div>
        </div>
        """, 
        unsafe_allow_html=True
    )