import streamlit as st

# ═══════════════════════════════════════════════
#  深色科技风 · 赛博轻科幻 · 设计 Token
#  PC端创业综合服务平台
# ═══════════════════════════════════════════════

THEME_COLORS = {
    "primary_bg": "#0F1722",          # 深色背景
    "card_bg": "rgba(255,255,255,0.03)",  # 卡片底色
    "frost_bg": "rgba(15,23,34,0.85)",    # 磨砂玻璃底色
    "primary_gradient_start": "#7C3AED",  # 电光紫
    "primary_gradient_end": "#A78BFA",    # 浅紫
    "accent_blue": "#38BDF8",             # 荧光蓝
    "success_color": "#10B981",
    "warning_color": "#F59E0B",
    "error_color": "#EF4444",
    "glow_purple": "rgba(124,58,237,0.5)",
    "glow_blue": "rgba(56,189,248,0.4)",
    "text_primary": "#FFFFFF",
    "text_secondary": "rgba(255,255,255,0.6)",
    "text_muted": "rgba(255,255,255,0.3)",
    "border_subtle": "rgba(255,255,255,0.06)",
    "border_glow": "rgba(124,58,237,0.3)",
}

THEME_FONTS = {
    "font_family": "'Inter', -apple-system, BlinkMacSystemFont, sans-serif",
    "font_size_xs": "11px",
    "font_size_sm": "12px",
    "font_size_base": "13px",
    "font_size_md": "14px",
    "font_size_lg": "16px",
    "font_size_xl": "20px",
    "font_size_xxl": "24px",
    "font_size_hero": "36px",
}

THEME_MISC = {
    "border_radius_sm": "6px",
    "border_radius_md": "8px",
    "border_radius_lg": "10px",
    "border_radius_xl": "12px",
    "card_padding": "16px 20px",
    "card_gap": "10px",
    "container_padding": "24px 32px",
    "transition_base": "all 0.3s ease",
}


def apply_theme():
    """应用深色科技风主题（赛博轻科幻）"""
    C = THEME_COLORS
    F = THEME_FONTS
    M = THEME_MISC

    st.markdown(f"""
    <style>
    /* ══════════════════════════════════
       全局变量
       ══════════════════════════════════ */
    :root {{
        --bg: {C["primary_bg"]};
        --card: {C["card_bg"]};
        --frost: {C["frost_bg"]};
        --purple: {C["primary_gradient_start"]};
        --purple-light: {C["primary_gradient_end"]};
        --blue: {C["accent_blue"]};
        --success: {C["success_color"]};
        --warning: {C["warning_color"]};
        --error: {C["error_color"]};
        --glow-p: {C["glow_purple"]};
        --glow-b: {C["glow_blue"]};
        --text: {C["text_primary"]};
        --text2: {C["text_secondary"]};
        --text3: {C["text_muted"]};
        --border: {C["border_subtle"]};
        --border-glow: {C["border_glow"]};
        --radius: {M["border_radius_lg"]};
    }}

    /* ══════════════════════════════════
       整体背景
       ══════════════════════════════════ */
    .stApp {{
        background-color: var(--bg);
        font-family: {F["font_family"]};
    }}

    .stApp::before {{
        content: '';
        position: fixed;
        top: 0; left: 0; right: 0; bottom: 0;
        background:
            radial-gradient(ellipse at 20% 50%, rgba(124,58,237,0.06) 0%, transparent 50%),
            radial-gradient(ellipse at 80% 20%, rgba(56,189,248,0.04) 0%, transparent 50%);
        pointer-events: none;
        z-index: 0;
    }}

    /* ══════════════════════════════════
       侧边导航栏 - 磨砂玻璃+发光边框
       ══════════════════════════════════ */
    section[data-testid="stSidebar"] {{
        background: var(--frost) !important;
        backdrop-filter: blur(16px) !important;
        -webkit-backdrop-filter: blur(16px) !important;
        border-right: 1px solid var(--border-glow) !important;
        box-shadow: 4px 0 30px rgba(124,58,237,0.12) !important;
        width: 240px !important;
    }}

    section[data-testid="stSidebar"] .stButton button {{
        background: transparent !important;
        border: 1px solid transparent !important;
        color: {C["text_secondary"]} !important;
        border-radius: {M["border_radius_md"]} !important;
        padding: 7px 14px !important;
        font-size: {F["font_size_base"]} !important;
        transition: {M["transition_base"]} !important;
    }}

    section[data-testid="stSidebar"] .stButton button:hover {{
        border-color: var(--border-glow) !important;
        box-shadow: 0 0 10px rgba(124,58,237,0.2) !important;
        color: var(--text) !important;
    }}

    /* 侧栏主按钮（激活态） */
    section[data-testid="stSidebar"] button[kind="primary"] {{
        background: linear-gradient(135deg, {C["primary_gradient_start"]}, {C["primary_gradient_end"]}) !important;
        color: white !important;
        border: none !important;
        box-shadow: 0 0 12px rgba(124,58,237,0.3) !important;
    }}

    section[data-testid="stSidebar"] button[kind="primary"]:hover {{
        box-shadow: 0 0 24px rgba(124,58,237,0.5) !important;
        transform: translateY(-1px);
    }}

    /* 侧栏分组标题 */
    section[data-testid="stSidebar"] p strong {{
        font-size: {F["font_size_xs"]} !important;
        color: {C["text_muted"]} !important;
        letter-spacing: 1px !important;
        text-transform: uppercase !important;
        display: block;
        padding: 4px 0;
    }}

    /* 侧栏用户卡片 */
    section[data-testid="stSidebar"] div[data-testid="stVerticalBlock"] div[data-testid="stVerticalBlock"]:has(div:contains("用户 ID")) {{
        background: rgba(124,58,237,0.08) !important;
        border: 1px solid var(--border-glow) !important;
        border-radius: {M["border_radius_lg"]} !important;
    }}

    /* ══════════════════════════════════
       滚动条 - 科技风格
       ══════════════════════════════════ */
    ::-webkit-scrollbar {{ width: 6px; }}
    ::-webkit-scrollbar-track {{ background: rgba(255,255,255,0.03); border-radius: 3px; }}
    ::-webkit-scrollbar-thumb {{
        background: linear-gradient(180deg, {C["primary_gradient_start"]}, {C["accent_blue"]});
        border-radius: 3px;
    }}

    /* ══════════════════════════════════
       卡片通用 - 荧光描边+微弱外辉光
       ══════════════════════════════════ */
    div[data-testid="stVerticalBlock"] > div > div[data-testid="stVerticalBlock"] > div[data-testid="column"] > div[data-testid="stVerticalBlock"] > div:not([data-testid="stSidebar"]) {{
        background: var(--card) !important;
        border: 1px solid var(--border) !important;
        border-radius: {M["border_radius_lg"]} !important;
        padding: {M["card_padding"]} !important;
        margin-bottom: {M["card_gap"]} !important;
        transition: {M["transition_base"]} !important;
    }}

    div[data-testid="stVerticalBlock"] > div > div[data-testid="stVerticalBlock"] > div[data-testid="column"] > div[data-testid="stVerticalBlock"] > div:not([data-testid="stSidebar"]):hover {{
        border-color: var(--border-glow) !important;
        box-shadow: 0 0 18px rgba(124,58,237,0.12) !important;
    }}

    /* ══════════════════════════════════
       按钮系统
       ══════════════════════════════════ */

    /* 主按钮 - 电光紫实心填充+外发光 */
    .stButton > button[kind="primary"], 
    button[data-testid="stBaseButton-primary"],
    button[data-testid="stBaseButton-primaryFormSubmit"] {{
        background: linear-gradient(135deg, {C["primary_gradient_start"]}, {C["primary_gradient_end"]}) !important;
        color: white !important;
        border: none !important;
        border-radius: {M["border_radius_md"]} !important;
        padding: 8px 20px !important;
        font-size: {F["font_size_md"]} !important;
        transition: {M["transition_base"]} !important;
        box-shadow: 0 0 0 rgba(124,58,237,0) !important;
    }}

    .stButton > button[kind="primary"]:hover,
    button[data-testid="stBaseButton-primary"]:hover {{
        box-shadow: 0 0 24px rgba(124,58,237,0.45) !important;
        transform: translateY(-1px);
    }}

    /* 次按钮 - 透明+电光紫细边框 */
    .stButton > button[kind="secondary"],
    button[data-testid="stBaseButton-secondary"],
    button[data-testid="stBaseButton-secondaryFormSubmit"] {{
        background: transparent !important;
        color: {C["text_secondary"]} !important;
        border: 1px solid rgba(124,58,237,0.35) !important;
        border-radius: {M["border_radius_md"]} !important;
        padding: 7px 18px !important;
        font-size: {F["font_size_base"]} !important;
        transition: {M["transition_base"]} !important;
    }}

    .stButton > button[kind="secondary"]:hover {{
        border-color: #7C3AED !important;
        box-shadow: 0 0 12px rgba(124,58,237,0.25) !important;
        color: white !important;
    }}

    /* 文字按钮 - 无背景hover发光 */
    button[data-testid="stBaseButton-header"] {{
        background: transparent !important;
        color: {C["text_secondary"]} !important;
        border: none !important;
        font-size: {F["font_size_base"]} !important;
        transition: {M["transition_base"]} !important;
    }}

    button[data-testid="stBaseButton-header"]:hover {{
        color: {C["primary_gradient_end"]} !important;
        text-shadow: 0 0 8px rgba(124,58,237,0.5) !important;
    }}

    /* ══════════════════════════════════
       输入框 - 聚焦荧光边框
       ══════════════════════════════════ */
    input, textarea, .stTextInput input, .stTextArea textarea {{
        background-color: rgba(255,255,255,0.04) !important;
        color: #000000 !important;
        border: 1px solid rgba(255,255,255,0.08) !important;
        border-radius: {M["border_radius_md"]} !important;
        padding: 10px 14px !important;
        font-size: {F["font_size_md"]} !important;
        transition: {M["transition_base"]} !important;
    }}

    input:focus, textarea:focus {{
        border-color: {C["primary_gradient_start"]} !important;
        box-shadow: 0 0 10px rgba(124,58,237,0.25) !important;
        outline: none !important;
    }}

    /* ══════════════════════════════════
       选中控件 (selectbox, segmented)
       ══════════════════════════════════ */
    div[data-testid="stSelectbox"] > div {{
        background-color: rgba(255,255,255,0.04) !important;
        border: 1px solid rgba(255,255,255,0.08) !important;
        border-radius: {M["border_radius_md"]} !important;
    }}

    div[role="radiogroup"] button {{
        background: transparent !important;
        color: {C["text_secondary"]} !important;
        border: 1px solid transparent !important;
        border-bottom: 2px solid transparent !important;
        border-radius: 0 !important;
        padding: 6px 14px !important;
        font-size: {F["font_size_base"]} !important;
        transition: {M["transition_base"]} !important;
    }}

    div[role="radiogroup"] button[aria-checked="true"] {{
        color: {C["primary_gradient_end"]} !important;
        border-bottom: 2px solid {C["primary_gradient_start"]} !important;
        box-shadow: 0 2px 10px rgba(124,58,237,0.2) !important;
    }}

    /* ══════════════════════════════════
       分隔线 - 渐变荧光
       ══════════════════════════════════ */
    hr {{
        border: none !important;
        height: 1px !important;
        background: linear-gradient(90deg, transparent, {C["primary_gradient_start"]}, {C["accent_blue"]}, transparent) !important;
        margin: 16px 0 !important;
    }}

    /* ══════════════════════════════════
       Tab页签 - 荧光下划线
       ══════════════════════════════════ */
    button[data-testid="stTab"] {{
        background: transparent !important;
        color: {C["text_muted"]} !important;
        border: none !important;
        border-bottom: 2px solid transparent !important;
        padding: 8px 16px !important;
        font-size: {F["font_size_md"]} !important;
        transition: {M["transition_base"]} !important;
    }}

    button[data-testid="stTab"][aria-selected="true"] {{
        color: {C["primary_gradient_end"]} !important;
        border-bottom: 2px solid {C["primary_gradient_start"]} !important;
        box-shadow: 0 2px 12px rgba(124,58,237,0.25) !important;
    }}

    /* ══════════════════════════════════
       表格
       ══════════════════════════════════ */
    div[data-testid="stDataFrame"] {{
        border: 1px solid rgba(255,255,255,0.06) !important;
        border-radius: {M["border_radius_lg"]} !important;
        overflow: hidden;
    }}

    div[data-testid="stDataFrame"] thead tr {{
        background: rgba(124,58,237,0.08) !important;
    }}

    div[data-testid="stDataFrame"] tbody tr:nth-child(even) {{
        background: rgba(255,255,255,0.02) !important;
    }}

    /* ══════════════════════════════════
       提示框
       ══════════════════════════════════ */
    div[data-testid="stAlert"] {{
        border: 1px solid var(--border-glow) !important;
        border-radius: {M["border_radius_lg"]} !important;
        background: rgba(124,58,237,0.06) !important;
    }}

    div[data-testid="stAlert"] div[data-testid="stMarkdownContainer"] {{
        color: {C["text_secondary"]} !important;
    }}

    /* st.success */
    div[data-testid="stAlert"][kind="success"] {{
        border-color: rgba(16,185,129,0.3) !important;
        background: rgba(16,185,129,0.06) !important;
    }}

    /* st.error */
    div[data-testid="stAlert"][kind="error"] {{
        border-color: rgba(239,68,68,0.3) !important;
        background: rgba(239,68,68,0.06) !important;
    }}

    /* st.warning */
    div[data-testid="stAlert"][kind="warning"] {{
        border-color: rgba(245,158,11,0.3) !important;
        background: rgba(245,158,11,0.06) !important;
    }}

    /* ══════════════════════════════════
       展开器 (Expander)
       ══════════════════════════════════ */
    details {{
        border: 1px solid rgba(255,255,255,0.06) !important;
        border-radius: {M["border_radius_lg"]} !important;
        background: rgba(255,255,255,0.02) !important;
    }}

    details[open] {{
        border-color: var(--border-glow) !important;
    }}

    summary {{
        color: {C["text_secondary"]} !important;
        font-size: {F["font_size_md"]} !important;
        padding: 10px 14px !important;
    }}

    /* ══════════════════════════════════
       文本颜色
       ══════════════════════════════════ */
    .stMarkdown, .stText, p, li, span {{
        color: {C["text_primary"]} !important;
    }}

    h1, h2, h3, h4, h5, h6 {{
        color: var(--text) !important;
    }}

    /* 渐变标题 */
    h1:first-of-type, h2:first-of-type {{
        background: linear-gradient(135deg, {C["primary_gradient_start"]}, {C["primary_gradient_end"]});
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }}

    /* ══════════════════════════════════
       数据标签 (DataFrame)
       ══════════════════════════════════ */
    .stDataFrame [data-testid="StyledDataFrameDataCell"] {{
        color: {C["text_secondary"]} !important;
        font-size: {F["font_size_base"]} !important;
    }}

    /* ══════════════════════════════════
       文件上传器
       ══════════════════════════════════ */
    div[data-testid="stFileUploader"] {{
        border: 1px dashed var(--border-glow) !important;
        border-radius: {M["border_radius_lg"]} !important;
        padding: 16px !important;
        background: rgba(124,58,237,0.04) !important;
    }}

    div[data-testid="stFileUploader"]:hover {{
        border-color: {C["primary_gradient_start"]} !important;
        box-shadow: 0 0 12px rgba(124,58,237,0.15) !important;
    }}

    /* ══════════════════════════════════
       进度条
       ══════════════════════════════════ */
    div[role="progressbar"] {{
        background: rgba(255,255,255,0.06) !important;
        border-radius: 4px !important;
        height: 6px !important;
    }}

    div[role="progressbar"] > div {{
        background: linear-gradient(90deg, {C["primary_gradient_start"]}, {C["accent_blue"]}) !important;
        border-radius: 4px !important;
    }}

    /* ══════════════════════════════════
       消息气泡（chat）
       ══════════════════════════════════ */
    .chat-user-bubble {{
        background-color: rgba(124,58,237,0.2) !important;
        border-left: 3px solid #7C3AED !important;
        border-radius: 12px 12px 4px 12px !important;
        padding: 14px 18px !important;
        margin: 8px 0 !important;
        max-width: 80% !important;
        float: right !important;
        clear: both !important;
    }}

    .chat-ai-bubble {{
        background-color: rgba(255,255,255,0.04) !important;
        border-left: 3px solid #38BDF8 !important;
        border-radius: 12px 12px 12px 4px !important;
        padding: 14px 18px !important;
        margin: 8px 0 !important;
        max-width: 80% !important;
        float: left !important;
        clear: both !important;
    }}

    /* ─── Loading 环形脉冲 ─── */
    @keyframes pulse-ring {{
        0% {{ transform: scale(0.95); opacity: 0.7; }}
        50% {{ transform: scale(1.05); opacity: 1; }}
        100% {{ transform: scale(0.95); opacity: 0.7; }}
    }}

    .loading-pulse {{
        animation: pulse-ring 1.5s ease-in-out infinite;
    }}

    /* ─── 阶段进度条节点 ─── */
    .stage-container {{
        display: flex;
        align-items: center;
        justify-content: space-between;
        margin: 16px 0;
        padding: 0 8px;
    }}

    .stage-dot {{
        width: 32px; height: 32px;
        border-radius: 50%;
        display: flex; align-items: center; justify-content: center;
        font-size: 14px; font-weight: bold;
        flex-shrink: 0;
        transition: all 0.3s ease;
    }}

    .stage-dot.active {{
        background: linear-gradient(135deg, #7C3AED, #A78BFA);
        color: white;
        box-shadow: 0 0 16px rgba(124,58,237,0.4);
    }}

    .stage-dot.done {{
        background: #10B981;
        color: white;
        box-shadow: 0 0 10px rgba(16,185,129,0.3);
    }}

    .stage-dot.pending {{
        background: rgba(255,255,255,0.06);
        color: rgba(255,255,255,0.3);
    }}

    .stage-line {{
        flex: 1; height: 3px;
        margin: 0 4px; border-radius: 2px;
        transition: all 0.3s ease;
    }}

    .stage-line.done {{
        background: linear-gradient(90deg, #7C3AED, #38BDF8);
    }}

    .stage-line.pending {{
        background: rgba(255,255,255,0.06);
    }}

    /* ─── 状态标签 (pill) ─── */
    .status-pill {{
        display: inline-block;
        padding: 2px 12px;
        border-radius: 20px;
        font-size: 12px;
        line-height: 1.6;
    }}

    /* ─── 步骤条 (thinking chain) ─── */
    .thinking-step {{
        padding: 8px 12px;
        margin: 4px 0;
        border-radius: 6px;
        border-left: 3px solid;
        font-size: 13px;
    }}

    .thinking-step.think {{ border-color: #A78BFA; background: rgba(124,58,237,0.06); }}
    .thinking-step.action {{ border-color: #F59E0B; background: rgba(245,158,11,0.06); }}
    .thinking-step.observation {{ border-color: #10B981; background: rgba(16,185,129,0.06); }}
    .thinking-step.deliver {{ border-color: #38BDF8; background: rgba(56,189,248,0.06); }}

    </style>
    """, unsafe_allow_html=True)