import streamlit as st

# AI 科技风样式变量定义
THEME_COLORS = {
    "primary_bg": "#0B0F19",
    "card_bg": "rgba(255,255,255,0.05)",
    "primary_gradient_start": "#7C3AED",
    "primary_gradient_end": "#A78BFA",
    "success_color": "#10B981",
    "warning_color": "#F59E0B",
    "error_color": "#EF4444",
}

THEME_FONTS = {
    "font_family": "Inter",
    "font_size_small": "14px",
    "font_size_medium": "16px",
    "font_size_large": "20px",
    "font_size_xlarge": "24px",
}

THEME_MISC = {
    "border_radius": "12px",
    "box_shadow": "0 4px 12px rgba(0,0,0,0.1)",
}

def apply_theme():
    """应用 AI 科技风主题"""
    st.markdown(
        f"""
        <style>
            :root {{
                --primary-bg: {THEME_COLORS['primary_bg']};
                --card-bg: {THEME_COLORS['card_bg']};
                --primary-gradient-start: {THEME_COLORS['primary_gradient_start']};
                --primary-gradient-end: {THEME_COLORS['primary_gradient_end']};
                --success-color: {THEME_COLORS['success_color']};
                --warning-color: {THEME_COLORS['warning_color']};
                --error-color: {THEME_COLORS['error_color']};
                --border-radius: {THEME_MISC['border_radius']};
                --box-shadow: {THEME_MISC['box_shadow']};
                --font-family: '{THEME_FONTS['font_family']}';
                --font-size-small: {THEME_FONTS['font_size_small']};
                --font-size-medium: {THEME_FONTS['font_size_medium']};
                --font-size-large: {THEME_FONTS['font_size_large']};
                --font-size-xlarge: {THEME_FONTS['font_size_xlarge']};
            }}
            
            /* 整体背景 */
            .stApp {{
                background-color: {THEME_COLORS['primary_bg']};
                font-family: var(--font-family);
            }}
            
            /* 卡片样式 */
            .st-emotion-cache-1v0mbdj, .st-emotion-cache-16zktxe {{
                background-color: {THEME_COLORS['card_bg']};
                border-radius: var(--border-radius);
                box-shadow: var(--box-shadow);
            }}
            
            /* 侧边栏样式 */
            .css-1d391kg {{
                background-color: rgba(11, 15, 25, 0.95);
            }}
            
            /* 输入框样式 */
            .stTextInput > div > div > input,
            .stTextArea > div > textarea {{
                background-color: {THEME_COLORS['card_bg']};
                color: white;
                border-radius: var(--border-radius);
                border: 1px solid rgba(255,255,255,0.1);
            }}
            
            /* 按钮样式 */
            .stButton > button {{
                background: linear-gradient(90deg, {THEME_COLORS['primary_gradient_start']}, {THEME_COLORS['primary_gradient_end']});
                color: white;
                border-radius: var(--border-radius);
                border: none;
                padding: 8px 16px;
            }}
            
            /* 文本颜色 */
            .stMarkdown, .stText {{
                color: white;
            }}
            
            /* 标题颜色 */
            h1, h2, h3, h4, h5, h6 {{
                color: white;
            }}
            
            /* 链接颜色 */
            a {{
                color: {THEME_COLORS['primary_gradient_end']};
            }}
            
            /* 自定义滚动条 */
            ::-webkit-scrollbar {{
                width: 8px;
            }}
            
            ::-webkit-scrollbar-track {{
                background: rgba(255,255,255,0.05);
                border-radius: 4px;
            }}
            
            ::-webkit-scrollbar-thumb {{
                background: {THEME_COLORS['primary_gradient_start']};
                border-radius: 4px;
            }}
            
            /* 思考链容器样式 */
            .thinking-chain {{
                background-color: rgba(124, 58, 237, 0.1);
                border-left: 3px solid {THEME_COLORS['primary_gradient_start']};
                padding: 12px;
                margin: 10px 0;
                border-radius: 0 var(--border-radius) var(--border-radius) 0;
            }}
            
            /* 思考步骤样式 */
            .think-step {{ color: {THEME_COLORS['primary_gradient_end']}; }}
            .action-step {{ color: {THEME_COLORS['warning_color']}; }}
            .observation-step {{ color: {THEME_COLORS['success_color']}; }}
            .deliver-step {{ color: {THEME_COLORS['primary_gradient_start']}; }}
        </style>
        """,
        unsafe_allow_html=True
    )