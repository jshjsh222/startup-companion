import streamlit as st
import html
import json
from datetime import datetime

def _escape(text: str) -> str:
    """HTML 转义，防止 XSS"""
    return html.escape(text)

def message_bubble(role, content, thinking_chain=None):
    """
    消息气泡组件
    
    Args:
        role: 'user' 或 'assistant'
        content: 消息内容
        thinking_chain: 思考链列表，每个元素包含 type 和 content
    """
    safe_content = _escape(content)
    safe_content = safe_content.replace("\n", "<br>")
    raw_content = content  # 用于复制

    if role == 'user':
        with st.container():
            st.markdown(
                f'<div class="chat-user-bubble"><div style="color:white;font-size:15px;">{safe_content}</div></div><div style="clear:both;"></div>',
                unsafe_allow_html=True
            )
    else:
        with st.container():
            msg_key = f"msg_{hash(content) % 10000000}_{len(content)}"
            st.markdown(
                f'<div class="chat-ai-bubble"><div style="color:white;font-size:15px;">{safe_content}</div></div><div style="clear:both;"></div>',
                unsafe_allow_html=True
            )
            
            # 操作按钮行：复制 + 重新生成
            col_c1, col_c2 = st.columns([1, 1])
            with col_c1:
                if st.button("📋 复制", key=f"copy_{msg_key}", use_container_width=True):
                    st.code(raw_content, language="text")
                    st.toast("✅ 内容已显示，请手动复制")
            with col_c2:
                if st.button("🔄 重新生成", key=f"regen_{msg_key}", use_container_width=True):
                    st.session_state._regenerate_query = raw_content
                    st.rerun()
            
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
    safe_content = _escape(content)
    cls = type_info['class'].replace('-step', '')
    
    st.markdown(
        f'<div class="thinking-step {cls}"><strong>{type_info["label"]}:</strong> <span style="color:rgba(255,255,255,0.8);">{safe_content}</span></div>',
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


def auth_form(mode="login"):
    """
    登录/注册表单组件
    
    Args:
        mode: "login" 或 "register"
    
    Returns:
        (submitted, phone, password)
    """
    title = "登录" if mode == "login" else "注册"
    st.markdown(
        f"""
        <div style="
            background: linear-gradient(135deg, #7C3AED, #A78BFA);
            border-radius: 12px;
            padding: 24px;
            text-align: center;
            margin-bottom: 20px;
        ">
            <h2 style="color: white; margin: 0;">👤 {title}</h2>
            <p style="color: rgba(255,255,255,0.8); margin: 8px 0 0 0;">
                {("已有账号？去登录" if mode == "register" else "欢迎回来")}
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.form(key=f"auth_form_{mode}", clear_on_submit=False):
        phone = st.text_input("📱 手机号", placeholder="请输入手机号", max_chars=11)
        password = st.text_input("🔑 密码", placeholder="请输入密码", type="password")
        submitted = st.form_submit_button(title, use_container_width=True)

        if submitted:
            if not phone or not password:
                st.error("手机号和密码不能为空")
                return False, "", ""
            if mode == "register" and len(password) < 6:
                st.error("密码长度不能少于6位")
                return False, "", ""
            return True, phone.strip(), password

    return False, "", ""


def user_info_card(user_id, on_logout):
    """
    用户信息卡片组件
    
    Args:
        user_id: 用户 ID
        on_logout: 退出登录回调函数
    """
    st.markdown(
        f"""
        <div style="
            background: rgba(255,255,255,0.05);
            border-radius: 12px;
            padding: 16px;
            text-align: center;
            margin: 10px 0;
            border: 1px solid rgba(124, 58, 237, 0.3);
        ">
            <div style="font-size: 40px; margin-bottom: 8px;">👤</div>
            <div style="font-size: 14px; color: rgba(255,255,255,0.6);">用户 ID</div>
            <div style="font-size: 16px; color: white; font-weight: bold;">{user_id}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if st.button("🚪 退出登录", use_container_width=True):
        on_logout()


# ─── 创业工具箱 ───

TOOLBOX_ITEMS = [
    {
        "id": "business_canvas",
        "icon": "📊",
        "label": "商业画布",
        "prompt": "请为我生成一份详细的商业画布（Business Model Canvas）分析模板，涵盖以下九个模块：价值主张、客户细分、渠道通路、客户关系、收入来源、核心资源、关键业务、重要伙伴、成本结构。以我正在考虑的创业项目为例进行分析。"
    },
    {
        "id": "swot",
        "icon": "📋",
        "label": "SWOT 分析",
        "prompt": "请帮我进行一份完整的 SWOT 分析，从优势（Strengths）、劣势（Weaknesses）、机会（Opportunities）、威胁（Threats）四个维度深入剖析。请提供具体的分析框架和示例。"
    },
    {
        "id": "budget",
        "icon": "💰",
        "label": "预算估算",
        "prompt": "请帮我估算一份创业启动预算，包括：场地租赁、装修设备、人力成本、营销推广、运营资金、法律注册等各项费用。请按不同行业类型给出参考范围。"
    },
    {
        "id": "legal",
        "icon": "⚖️",
        "label": "法律风险",
        "prompt": "请帮我扫描创业过程中常见的法律风险点，包括：公司注册类型选择、股权架构设计、知识产权保护、劳动合同、商业合同审查、行业资质许可等方面。"
    },
    {
        "id": "market",
        "icon": "📈",
        "label": "市场分析",
        "prompt": "请为我做一份详细的市场分析报告，包括：行业现状与趋势、目标市场规模（TAM/SAM/SOM）、竞争格局分析、用户画像、PEST分析（政治/经济/社会/技术）。请用具体的数据和框架进行分析。"
    },
    {
        "id": "fundraising",
        "icon": "💎",
        "label": "融资策略",
        "prompt": "请为我制定一份融资策略方案，涵盖：各轮融资（种子/天使/A轮/B轮）的特点与策略、估值方法、投资人选择标准、商业计划书核心要素、路演技巧。"
    },
]


def toolbox_section():
    """
    创业工具箱侧边栏组件
    显示快捷指令按钮，点击后自动填入预设提示词
    """
    st.subheader("🛠 创业工具箱")

    # 两列布局显示按钮
    cols = st.columns(2)
    for idx, item in enumerate(TOOLBOX_ITEMS):
        with cols[idx % 2]:
            if st.button(
                f"{item['icon']} {item['label']}",
                key=f"toolbox_{item['id']}",
                use_container_width=True,
            ):
                st.session_state.preset_prompt = item["prompt"]
                st.session_state.preset_label = item["label"]
                st.rerun()


# ─── 项目总看板 ───

# 项目阶段定义
STAGES = ["构思", "公司注册", "产品落地", "运营推广", "融资"]
STAGE_EMOJIS = {"构思": "💡", "公司注册": "📄", "产品落地": "🛠", "运营推广": "📢", "融资": "💰"}


def stage_progress_bar(current_stage: str):
    """
    项目阶段进度条组件
    
    Args:
        current_stage: 当前阶段名称
    """
    current_idx = STAGES.index(current_stage) if current_stage in STAGES else 0

    # Stage styles are defined in theme.py

    html = '<div class="stage-container">'
    for i, stage in enumerate(STAGES):
        if i < current_idx:
            cls = "done"
        elif i == current_idx:
            cls = "active"
        else:
            cls = "pending"
        html += f'<div class="stage-dot {cls}">{STAGE_EMOJIS[stage]}</div>'
        if i < len(STAGES) - 1:
            line_cls = "done" if i < current_idx else "pending"
            html += f'<div class="stage-line {line_cls}"></div>'
    html += "</div>"

    html += '<div style="display: flex; justify-content: space-between;">'
    for i, stage in enumerate(STAGES):
        cls = "active" if i == current_idx else ""
        html += f'<div class="stage-label {cls}" style="width:{100/len(STAGES)}%">{stage}</div>'
    html += "</div>"

    st.markdown(html, unsafe_allow_html=True)


def project_card(project: dict, on_click=None, on_delete=None):
    """
    项目卡片组件
    
    Args:
        project: 项目字典，包含 id, name, description, stage, stage_progress 等
        on_click: 点击进入详情的回调
        on_delete: 删除项目的回调
    """
    stage = project.get("stage", "构思")
    emoji = STAGE_EMOJIS.get(stage, "💡")
    stage_idx = STAGES.index(stage) + 1 if stage in STAGES else 1
    progress_pct = int((stage_idx / len(STAGES)) * 100)

    stage_colors = {
        "构思": {"bg": "rgba(124,58,237,0.15)", "text": "#A78BFA"},
        "公司注册": {"bg": "rgba(16,185,129,0.15)", "text": "#10B981"},
        "产品落地": {"bg": "rgba(245,158,11,0.15)", "text": "#F59E0B"},
        "运营推广": {"bg": "rgba(59,130,246,0.15)", "text": "#3B82F6"},
        "融资": {"bg": "rgba(239,68,68,0.15)", "text": "#EF4444"},
    }
    sc = stage_colors.get(stage, stage_colors["构思"])

    with st.container():
        st.markdown(
            f"""
            <div style="
                background: rgba(255,255,255,0.04);
                border-radius: 12px;
                padding: 20px;
                margin: 10px 0;
                border: 1px solid rgba(255,255,255,0.06);
                transition: all 0.2s;
            ">
                <div style="display: flex; justify-content: space-between; align-items: flex-start;">
                    <div>
                        <span style="font-size: 20px; font-weight: bold; color: white;">{_escape(project.get("name",""))}</span>
                        <span style="
                            display: inline-block;
                            margin-left: 10px;
                            padding: 2px 10px;
                            border-radius: 20px;
                            font-size: 12px;
                            background: {sc["bg"]};
                            color: {sc["text"]};
                        ">{emoji} {_escape(stage)}</span>
                    </div>
                </div>
                <div style="margin: 10px 0; color: rgba(255,255,255,0.5); font-size: 14px;
                            overflow: hidden; text-overflow: ellipsis; white-space: nowrap;
                            max-height: 20px;">
                    {_escape(project.get("description","暂无描述"))}
                </div>
                <div style="margin: 12px 0;">
                    <div style="display: flex; justify-content: space-between; font-size: 12px; color: rgba(255,255,255,0.4); margin-bottom: 4px;">
                        <span>项目进度</span>
                        <span>{progress_pct}%</span>
                    </div>
                    <div style="height: 6px; background: rgba(255,255,255,0.08); border-radius: 3px; overflow: hidden;">
                        <div style="height: 100%; width: {progress_pct}%; background: linear-gradient(90deg, #7C3AED, #A78BFA); border-radius: 3px; transition: width 0.5s;"></div>
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        col1, col2 = st.columns([3, 1])
        with col1:
            if st.button(f"📂 进入项目", key=f"enter_{project['id']}", use_container_width=True):
                if on_click:
                    on_click(project)
        with col2:
            if st.button(f"🗑", key=f"del_{project['id']}", use_container_width=True):
                if on_delete:
                    on_delete(project["id"])


def dashboard_top_bar(on_search=None):
    """
    看板顶部栏：搜索框 + 横向功能图标导航
    
    Args:
        on_search: 搜索回调函数
    """
    col1, col2, col3 = st.columns([3, 1, 1])
    with col1:
        search_query = st.text_input("🔍", placeholder="搜索项目...", label_visibility="collapsed")
        if search_query and on_search:
            on_search(search_query)
    with col2:
        st.button("📊 总览", use_container_width=True, type="primary")
    with col3:
        st.button("📋 列表", use_container_width=True)


def notification_modal(notifications: list, unread_count: int, on_close=None, on_mark_read=None, on_mark_all_read=None):
    """
    通知公告弹窗组件
    
    Args:
        notifications: 通知列表
        unread_count: 未读数
        on_close: 关闭回调
        on_mark_read: 标记已读回调
        on_mark_all_read: 全部已读回调
    """
    with st.container():
        st.markdown(
            f"""
            <div style="
                background: rgba(255,255,255,0.04);
                border-radius: 12px;
                padding: 20px;
                margin: 10px 0;
                border: 1px solid rgba(255,255,255,0.06);
            ">
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px;">
                    <span style="font-size: 18px; font-weight: bold; color: white;">
                        📢 通知公告 {f'<span style="background:#EF4444;color:white;font-size:12px;padding:1px 8px;border-radius:10px;margin-left:6px;">{unread_count}</span>' if unread_count else ''}
                    </span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        if unread_count > 0:
            if st.button("✅ 全部标记已读", use_container_width=True):
                if on_mark_all_read:
                    on_mark_all_read()

        if not notifications:
            st.info("暂无通知")
        else:
            for n in notifications:
                bg = "rgba(124,58,237,0.05)" if not n.get("is_read") else "transparent"
                st.markdown(
                    f"""
                    <div style="background:{bg}; border-radius:8px; padding:12px; margin:8px 0; border-left:3px solid {'#7C3AED' if not n.get('is_read') else 'transparent'};">
                        <div style="display:flex; justify-content:space-between; align-items:center;">
                            <span style="color:white; font-weight:{'bold' if not n.get('is_read') else 'normal'};">{_escape(n.get('title',''))}</span>
                            <span style="color:rgba(255,255,255,0.3); font-size:12px;">{n.get('created_at','')[:10]}</span>
                        </div>
                        <div style="color:rgba(255,255,255,0.5); font-size:13px; margin-top:4px;">{_escape(n.get('content',''))}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                if not n.get("is_read") and on_mark_read:
                    if st.button(f"标记已读", key=f"read_{n['id']}"):
                        on_mark_read(n["id"])


def project_create_modal(on_create=None):
    """
    新建项目弹窗组件
    
    Args:
        on_create: 创建回调 (name, description)
    """
    st.markdown("""
        <div style="
            background: linear-gradient(135deg, #7C3AED, #A78BFA);
            border-radius: 12px;
            padding: 24px;
            text-align: center;
            margin-bottom: 20px;
        ">
            <h2 style="color: white; margin: 0;">🚀 新建创业项目</h2>
            <p style="color: rgba(255,255,255,0.8); margin: 8px 0 0 0;">开启您的创业之旅</p>
        </div>
    """, unsafe_allow_html=True)

    with st.form("create_project_form", clear_on_submit=True):
        name = st.text_input("项目名称", placeholder="例如：智能宠物咖啡馆")
        description = st.text_area("项目描述", placeholder="简单描述您的创业项目...", max_chars=200)
        submitted = st.form_submit_button("✨ 创建项目", use_container_width=True)

        if submitted:
            if not name or not name.strip():
                st.error("请输入项目名称")
                return
            if on_create:
                on_create(name.strip(), description.strip())


# ─── 单项目精细化管理 ───

def milestone_timeline(milestones: list, on_add=None, on_status_change=None, on_delete=None):
    """
    里程碑时间轴组件
    
    Args:
        milestones: 里程碑列表
        on_add: 新增回调
        on_status_change: 状态变更回调 (id, new_status)
        on_delete: 删除回调 (id)
    """
    st.subheader("🏆 里程碑")

    # 新增表单
    with st.expander("➕ 新增里程碑", expanded=False):
        with st.form("milestone_form", clear_on_submit=True):
            col1, col2 = st.columns([3, 1])
            with col1:
                title = st.text_input("里程碑名称", placeholder="例如：完成MVP开发")
            with col2:
                due_date = st.date_input("截止日期", value=None)
            desc = st.text_area("描述", placeholder="详细说明...", max_chars=200)
            if st.form_submit_button("✅ 添加", use_container_width=True):
                if title and on_add:
                    on_add(title.strip(), desc.strip(), str(due_date) if due_date else "")
                    st.rerun()

    if not milestones:
        st.info("暂无里程碑，点击上方添加")
        return

    # 时间轴展示
    status_emojis = {"pending": "⏳", "in_progress": "🔄", "done": "✅", "cancelled": "❌"}
    for m in milestones:
        status = m.get("status", "pending")
        emoji = status_emojis.get(status, "⏳")
        due = m.get("due_date", "")
        due_str = f" 📅 {due[:10]}" if due else ""

        st.markdown(
            f"""
            <div style="
                background: rgba(255,255,255,0.04);
                border-radius: 10px;
                padding: 14px;
                margin: 8px 0;
                border-left: 3px solid {'#10B981' if status == 'done' else '#F59E0B' if status == 'in_progress' else '#7C3AED' if status == 'pending' else '#6B7280'};
            ">
                <div style="display:flex; justify-content:space-between; align-items:center;">
                    <span style="font-size:16px; font-weight:bold; color:white;">{emoji} {_escape(m.get('title',''))}</span>
                    <span style="font-size:12px; color:rgba(255,255,255,0.4);">{_escape(m.get('created_at',''))[:10]}{due_str}</span>
                </div>
                <div style="color:rgba(255,255,255,0.5); font-size:13px; margin-top:4px;">{_escape(m.get('description',''))}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        cols = st.columns([1, 1, 1, 1])
        status_options = {"pending": "⏳ 待办", "in_progress": "🔄 进行中", "done": "✅ 已完成", "cancelled": "❌ 取消"}
        current_label = status_options.get(status, "⏳ 待办")
        with cols[0]:
            if st.button(f"状态: {current_label}", key=f"ms_{m['id']}", use_container_width=True):
                pass
        with cols[1]:
            if status == "pending" and st.button("🔄 开始", key=f"start_{m['id']}", use_container_width=True):
                if on_status_change: on_status_change(m["id"], "in_progress")
        with cols[2]:
            if status != "done" and st.button("✅ 完成", key=f"done_{m['id']}", use_container_width=True):
                if on_status_change: on_status_change(m["id"], "done")
        with cols[3]:
            if st.button("🗑", key=f"del_ms_{m['id']}", use_container_width=True):
                if on_delete: on_delete(m["id"])


def financial_table(financials: list, on_add=None, on_delete=None):
    """
    营收数据表格组件
    
    Args:
        financials: 财务数据列表
        on_add: 新增回调
        on_delete: 删除回调
    """
    st.subheader("💰 营收数据")

    with st.expander("➕ 添加数据", expanded=False):
        with st.form("financial_form", clear_on_submit=True):
            col1, col2, col3 = st.columns(3)
            with col1:
                period = st.text_input("期间", placeholder="如：2025Q1")
            with col2:
                revenue = st.number_input("营收 (元)", min_value=0.0, step=1000.0, format="%.2f")
            with col3:
                cost = st.number_input("成本 (元)", min_value=0.0, step=1000.0, format="%.2f")
            if st.form_submit_button("✅ 添加", use_container_width=True):
                if period and on_add:
                    profit = revenue - cost
                    on_add(period.strip(), revenue, cost, profit)
                    st.rerun()

    if not financials:
        st.info("暂无数据，点击上方添加")
        return

    # 统计
    total_revenue = sum(f.get("revenue", 0) for f in financials)
    total_cost = sum(f.get("cost", 0) for f in financials)
    total_profit = total_revenue - total_cost

    col1, col2, col3 = st.columns(3)
    with col1: stat_card("总营收", f"¥{total_revenue:,.0f}")
    with col2: stat_card("总成本", f"¥{total_cost:,.0f}")
    with col3: stat_card("总利润", f"¥{total_profit:,.0f}")

    # 表格
    data = []
    for f in financials:
        data.append({
            "期间": f.get("period", ""),
            "营收": f"¥{f.get('revenue',0):,.2f}",
            "成本": f"¥{f.get('cost',0):,.2f}",
            "利润": f"¥{f.get('profit',0):,.2f}",
        })
    st.dataframe(data, use_container_width=True, hide_index=True)

    for f in financials:
        if st.button(f"🗑 删除 {f.get('period','')}", key=f"del_fin_{f['id']}"):
            if on_delete: on_delete(f["id"])


def attachment_list(attachments: list, on_upload=None, on_delete=None):
    """
    附件列表组件
    
    Args:
        attachments: 附件列表
        on_upload: 上传回调 (file, category)
        on_delete: 删除回调 (id)
    """
    st.subheader("📎 附件管理")

    with st.expander("📤 上传附件", expanded=False):
        uploaded = st.file_uploader(
            "选择文件", type=["pdf", "docx", "doc", "xlsx", "pptx", "txt", "zip"],
            key="file_uploader")
        category = st.selectbox("分类", ["商业计划书", "合同协议", "资质证件", "方案文档", "其他"])
        if uploaded and st.button("📤 上传", use_container_width=True):
            if on_upload:
                on_upload(uploaded, category)
                st.rerun()

    if not attachments:
        st.info("暂无附件")
        return

    for a in attachments:
        name = a.get("name", "未知文件")
        size = a.get("file_size", 0)
        cat = a.get("category", "")
        size_str = f"{size/1024:.1f} KB" if size < 1024*1024 else f"{size/1024/1024:.1f} MB"
        st.markdown(
            f"""
            <div style="
                background: rgba(255,255,255,0.04);
                border-radius: 8px;
                padding: 10px 14px;
                margin: 6px 0;
                display: flex; justify-content: space-between; align-items: center;
            ">
                <div>
                    <span style="color:white;">📄 {_escape(name)}</span>
                    <span style="color:rgba(255,255,255,0.3); font-size:12px; margin-left:8px;">{size_str}</span>
                    <span style="color:#A78BFA; font-size:12px; margin-left:8px;">{_escape(cat)}</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button(f"🗑 删除", key=f"del_att_{a['id']}"):
            if on_delete: on_delete(a["id"])


def project_info_form(detail: dict, on_save=None):
    """
    项目信息编辑表单（商业模式/团队/赛道/BP）
    
    Args:
        detail: 项目详情字典
        on_save: 保存回调 (data_dict)
    """
    st.subheader("📝 项目信息")

    with st.form("project_info_form"):
        business_model = st.text_area(
            "🏗️ 商业模式",
            value=detail.get("business_model", ""),
            placeholder="描述您的商业模式、收入来源、价值主张...",
            height=120,
        )
        team_info = st.text_area(
            "👥 团队信息",
            value=detail.get("team_info", ""),
            placeholder="核心团队成员介绍、分工、背景...",
            height=120,
        )
        market_position = st.text_area(
            "🎯 赛道定位",
            value=detail.get("market_position", ""),
            placeholder="目标市场、竞争定位、差异化优势...",
            height=120,
        )
        bp_content = st.text_area(
            "📄 BP 商业计划书（在线编辑）",
            value=detail.get("bp_content", ""),
            placeholder="在此编写或粘贴您的商业计划书内容...",
            height=200,
        )

        col1, col2 = st.columns(2)
        with col1:
            saved = st.form_submit_button("💾 保存草稿", use_container_width=True)
        with col2:
            submitted_bp = st.form_submit_button("🔍 提交BP诊断", use_container_width=True)

        if saved and on_save:
            on_save({
                "business_model": business_model,
                "team_info": team_info,
                "market_position": market_position,
                "bp_content": bp_content,
            })
        if submitted_bp and on_save:
            on_save({
                "business_model": business_model,
                "team_info": team_info,
                "market_position": market_position,
                "bp_content": bp_content,
            })
            st.session_state.preset_prompt = (
                f"请对以下商业计划书进行专业诊断分析，从市场前景、商业模式可行性、"
                f"团队能力、财务预测、风险评估等维度给出评分和改进建议：\n\n{bp_content[:2000]}"
            )
            st.session_state.preset_label = "BP诊断"
            st.rerun()


def project_detail_page(project: dict, on_back=None, on_refresh=None):
    """
    单项目精细化管理完整页面
    
    Args:
        project: 项目完整数据
        on_back: 返回看板回调
        on_refresh: 刷新数据回调
    """
    detail = project.get("detail", {})
    milestones = project.get("milestones", [])
    financials = project.get("financials", [])
    attachments = project.get("attachments", [])
    stage = project.get("stage", "构思")

    # 顶部导航
    col1, col2 = st.columns([1, 5])
    with col1:
        if st.button("‹ 返回看板", use_container_width=True):
            if on_back: on_back()
    with col2:
        st.header(f"🚀 {_escape(project.get('name',''))}")

    # 阶段进度条
    stage_progress_bar(stage)

    # 标签页
    tab1, tab2, tab3, tab4, tab5 = st.tabs(
        ["📝 项目信息", "🏆 里程碑", "💰 财务数据", "📎 附件", "🎯 任务打卡"])

    with tab1:
        project_info_form(detail, on_save=lambda d: (
            st.session_state.update(_pending_save={"project_id": project["id"], "data": d}),
            st.rerun()
        ))

    with tab2:
        milestone_timeline(
            milestones,
            on_add=lambda t, d, dd: st.session_state.update(
                _pending_milestone={"project_id": project["id"], "title": t, "desc": d, "due": dd}),
            on_status_change=lambda mid, s: st.session_state.update(
                _pending_milestone_status={"id": mid, "status": s}),
            on_delete=lambda mid: st.session_state.update(
                _pending_milestone_delete={"id": mid}),
        )

    with tab3:
        financial_table(
            financials,
            on_add=lambda p, r, c, pr: st.session_state.update(
                _pending_financial={"project_id": project["id"], "period": p, "revenue": r, "cost": c, "profit": pr}),
            on_delete=lambda fid: st.session_state.update(
                _pending_financial_delete={"id": fid}),
        )

    with tab4:
        attachment_list(
            attachments,
            on_upload=lambda f, c: st.session_state.update(
                _pending_upload={"project_id": project["id"], "file": f, "category": c}),
            on_delete=lambda aid: st.session_state.update(
                _pending_attachment_delete={"id": aid}),
        )

    with tab5:
        task_panel(
            project.get("tasks_data", {"tasks": [], "stats": {}}),
            on_generate=lambda: st.session_state.update(
                _pending_task_generate=project["id"]),
            on_checkin=lambda tid: st.session_state.update(
                _pending_task_checkin={"task_id": tid, "project_id": project["id"]}),
            on_extend=lambda tid: st.session_state.update(
                _pending_task_extend={"task_id": tid, "project_id": project["id"]}),
            on_status_change=lambda tid, s: st.session_state.update(
                _pending_task_status={"id": tid, "status": s, "project_id": project["id"]}),
            on_history=lambda tid: st.session_state.update(
                _pending_task_history=tid),
        )

    # 导出按钮
    st.divider()
    if st.button("📦 导出项目资料 (JSON)", use_container_width=True):
        st.session_state.update(_pending_export=project["id"])
        st.rerun()


# ─── 任务打卡组件 ───

def task_panel(tasks_data: dict, on_generate=None, on_checkin=None, on_extend=None, on_status_change=None, on_history=None):
    """
    陪跑任务打卡面板
    
    Args:
        tasks_data: {"tasks": [...], "stats": {...}}
        on_generate: 生成任务回调
        on_checkin: 提交打卡回调 (task_id, content, files)
        on_extend: 申请延期回调 (task_id, reason, new_deadline)
        on_status_change: 状态变更回调 (task_id, status)
        on_history: 查看历史回调 (task_id)
    """
    tasks = tasks_data.get("tasks", [])
    stats = tasks_data.get("stats", {})

    # ─── 顶部统计 ───
    st.subheader("🎯 创业任务打卡")
    rate = stats.get("completion_rate", 0)
    total = stats.get("total", 0)
    completed = stats.get("completed", 0)
    overdue = stats.get("overdue", 0)

    col1, col2, col3, col4 = st.columns(4)
    with col1: stat_card("总任务", str(total))
    with col2: stat_card("✅ 完成", str(completed))
    with col3: stat_card("⏳ 进行中", str(stats.get("pending", 0)))
    with col4:
        color = "#EF4444" if overdue > 0 else "rgba(255,255,255,0.6)"
        st.markdown(
            f"""
            <div style="background:rgba(255,255,255,0.05);border-radius:12px;padding:16px;text-align:center;margin:10px 0;">
                <div style="font-size:24px;font-weight:bold;color:{color};">{overdue}</div>
                <div style="font-size:14px;color:rgba(255,255,255,0.8);margin-top:4px;">❌ 逾期</div>
            </div>
            """, unsafe_allow_html=True)

    # 完成率环形图（简易实现）
    st.markdown(
        f"""
        <div style="text-align:center;margin:16px 0;">
            <div style="
                display:inline-flex;align-items:center;justify-content:center;
                width:100px;height:100px;border-radius:50%;
                background: conic-gradient(#10B981 {rate}%, rgba(255,255,255,0.08) {rate}%);
                position:relative;
            ">
                <div style="
                    width:70px;height:70px;border-radius:50%;
                    background:#0B0F19;
                    display:flex;align-items:center;justify-content:center;
                    font-size:20px;font-weight:bold;color:#10B981;
                ">{rate}%</div>
            </div>
            <div style="color:rgba(255,255,255,0.5);font-size:14px;margin-top:8px;">总体完成率</div>
        </div>
        """, unsafe_allow_html=True)

    # ─── 生成任务按钮 ───
    if st.button("🔄 自动生成周/月度任务", use_container_width=True, type="primary"):
        if on_generate: on_generate()
    st.divider()

    # ─── 任务分组 ───
    weekly = [t for t in tasks if t.get("category") == "weekly"]
    monthly = [t for t in tasks if t.get("category") == "monthly"]

    status_emoji = {"pending": "⭕", "in_progress": "🔄", "completed": "✅", "overdue": "❌", "extended": "⏰"}

    for group_name, group_tasks in [("📅 本周任务", weekly), ("📆 本月任务", monthly)]:
        if not group_tasks:
            continue
        with st.expander(f"{group_name} ({len(group_tasks)})", expanded=True):
            for task in group_tasks:
                tid = task["id"]
                sts = task["status"]
                emoji = status_emoji.get(sts, "⭕")
                checkin = task.get("latest_checkin")
                ext = task.get("latest_extension")

                # 状态标签颜色
                sc = {"pending": "#6B7280", "in_progress": "#F59E0B",
                       "completed": "#10B981", "overdue": "#EF4444", "extended": "#3B82F6"}
                color = sc.get(sts, "#6B7280")

                status_label = {"pending":"待办","in_progress":"进行中","completed":"已完成","overdue":"逾期","extended":"已延期"}.get(sts, sts)
                st.markdown(
                    f"""
                    <div style="
                        background: rgba(255,255,255,0.04);
                        border-radius: 10px; padding: 14px; margin: 8px 0;
                        border-left: 3px solid {color};
                    ">
                        <div style="display:flex;justify-content:space-between;align-items:center;">
                            <span style="font-size:15px;font-weight:bold;color:white;">
                                {emoji} {_escape(task.get('title',''))}
                            </span>
                            <span style="font-size:12px;padding:2px 8px;border-radius:10px;background:{color}22;color:{color};">
                                {status_label}
                            </span>
                        </div>
                        <div style="color:rgba(255,255,255,0.4);font-size:12px;margin-top:4px;">
                            {_escape(task.get('period_start',''))} ~ {_escape(task.get('period_end',''))}
                        </div>
                    </div>
                    """, unsafe_allow_html=True)

                # 操作按钮
                if sts == "pending":
                    cc1, cc2, cc3 = st.columns([1, 1, 1])
                    with cc1:
                        if st.button("📝 打卡", key=f"chk_{tid}", use_container_width=True):
                            on_checkin and on_checkin(tid)
                    with cc2:
                        if st.button("⏰ 延期", key=f"ext_{tid}", use_container_width=True):
                            on_extend and on_extend(tid)
                    with cc3:
                        if st.button("📋 历史", key=f"hist_{tid}", use_container_width=True):
                            on_history and on_history(tid)
                elif sts == "in_progress" or sts == "extended":
                    cc1, cc2 = st.columns([1, 1])
                    with cc1:
                        if st.button("✅ 标记完成", key=f"done_{tid}", use_container_width=True):
                            on_status_change and on_status_change(tid, "completed")
                    with cc2:
                        if st.button("📋 历史", key=f"hist_{tid}", use_container_width=True):
                            on_history and on_history(tid)
                elif sts == "overdue":
                    cc1, cc2 = st.columns([1, 1])
                    with cc1:
                        st.markdown(f"<span style='color:#EF4444;font-size:13px;'>⚠️ 已逾期</span>", unsafe_allow_html=True)
                    with cc2:
                        if st.button("📋 历史", key=f"hist_{tid}", use_container_width=True):
                            on_history and on_history(tid)
                else:  # completed
                    if checkin:
                        rs = checkin.get("review_status", "")
                        rsc = {"pending_review": "#F59E0B", "approved": "#10B981", "rejected": "#EF4444"}
                        rsl = {"pending_review": "⏳待审核", "approved": "✅已通过", "rejected": "❌未通过"}
                        _c = rsc.get(rs, "#6B7280")
                        _l = rsl.get(rs, rs)
                        st.markdown(f"<span style='font-size:12px;color:{_c};'>{_l}</span>", unsafe_allow_html=True)
                    if st.button("📋 历史", key=f"hist_{tid}", use_container_width=True):
                        on_history and on_history(tid)

                st.divider()


def checkin_form(on_submit=None, on_cancel=None):
    """任务打卡表单"""
    st.subheader("📝 提交打卡")
    with st.form("checkin_form"):
        content = st.text_area("打卡内容", placeholder="描述您完成的工作...", height=120)
        uploaded_files = st.file_uploader(
            "📸 上传截图佐证（可多选）", type=["jpg", "jpeg", "png", "pdf"],
            accept_multiple_files=True, key="checkin_upload")
        col1, col2 = st.columns(2)
        with col1:
            submitted = st.form_submit_button("📤 提交打卡", use_container_width=True, type="primary")
        with col2:
            cancelled = st.form_submit_button("取消", use_container_width=True)
        if submitted and on_submit:
            if not content.strip():
                st.error("请填写打卡内容")
            else:
                on_submit(content.strip(), uploaded_files)
        if cancelled and on_cancel:
            on_cancel()


def extension_form(on_submit=None, on_cancel=None):
    """延期申请表单"""
    st.subheader("⏰ 申请延期")
    with st.form("extension_form"):
        reason = st.text_area("延期原因", placeholder="请说明为什么需要延期...", height=100)
        new_deadline = st.date_input("新截止日期", value=None)
        col1, col2 = st.columns(2)
        with col1:
            submitted = st.form_submit_button("📤 提交申请", use_container_width=True, type="primary")
        with col2:
            cancelled = st.form_submit_button("取消", use_container_width=True)
        if submitted and on_submit:
            if not reason.strip():
                st.error("请填写延期原因")
            else:
                on_submit(reason.strip(), str(new_deadline) if new_deadline else "")
        if cancelled and on_cancel:
            on_cancel()


def task_history_view(task_id: int, history_data: dict, on_back=None):
    """过往任务记录查看"""
    st.subheader(f"📋 任务记录 #{task_id}")
    if st.button("‹ 返回任务列表"):
        if on_back: on_back()
    st.divider()

    checkins = history_data.get("checkins", [])
    extensions = history_data.get("extensions", [])

    if checkins:
        st.markdown("**📝 打卡记录**")
        for c in checkins:
            rs = c.get("review_status", "")
            rsl = {"pending_review": "⏳待审核", "approved": "✅已通过", "rejected": "❌未通过"}
            st.markdown(
                f"""
                <div style="background:rgba(255,255,255,0.04);border-radius:8px;padding:12px;margin:8px 0;">
                    <div style="color:rgba(255,255,255,0.6);font-size:12px;">{c.get('created_at','')[:19]} | {rsl.get(rs,rs)}</div>
                    <div style="color:white;margin-top:4px;">{_escape(c.get('content',''))}</div>
                    <div style="color:rgba(255,255,255,0.4);font-size:12px;margin-top:4px;">
                        📎 {len(json.loads(c.get('image_paths','[]')))} 张图片
                    </div>
                    {f'<div style="color:#EF4444;font-size:12px;margin-top:4px;">💬 审核意见: {_escape(c.get("reviewer_comment",""))}</div>' if c.get("reviewer_comment") else ''}
                </div>
                """, unsafe_allow_html=True)
    else:
        st.info("暂无打卡记录")

    if extensions:
        st.markdown("**⏰ 延期申请**")
        for e in extensions:
            stl = {"pending": "⏳审核中", "approved": "✅已批准", "rejected": "❌已拒绝"}
            st.markdown(
                f"""
                <div style="background:rgba(255,255,255,0.04);border-radius:8px;padding:12px;margin:8px 0;">
                    <div style="color:rgba(255,255,255,0.6);font-size:12px;">{e.get('created_at','')[:19]} | {stl.get(e.get('status',''),'')}</div>
                    <div style="color:white;margin-top:4px;">原因: {_escape(e.get('reason',''))}</div>
                    <div style="color:rgba(255,255,255,0.4);font-size:12px;">新截止: {e.get('new_deadline','')}</div>
                </div>
                """, unsafe_allow_html=True)


# ─── 知识库 & 体系课程 ───

COURSE_CATEGORIES = ["股权设计", "财税合规", "工商注册", "短视频起号", "招商加盟", "定价策略"]


def course_card(course: dict, on_click=None):
    """课程封面卡片组件"""
    title = course.get("title", "")
    desc = course.get("description", "")
    emoji = course.get("cover_emoji", "📚")
    price = course.get("price", 0)
    author = course.get("author", "")
    lesson_count = course.get("lesson_count", 0)
    free_count = course.get("free_count", 0)
    purchased = course.get("purchased", False)
    progress = course.get("progress", 0)

    st.markdown(
        f"""
        <div style="background:rgba(255,255,255,0.04);border-radius:12px;padding:0;margin:10px 0;border:1px solid rgba(255,255,255,0.06);overflow:hidden;">
            <div style="background:linear-gradient(135deg,#7C3AED22,#A78BFA11);padding:24px 20px;text-align:center;">
                <div style="font-size:48px;">{emoji}</div>
                <div style="font-size:18px;font-weight:bold;color:white;margin-top:8px;">{_escape(title)}</div>
                <div style="font-size:13px;color:rgba(255,255,255,0.5);margin-top:4px;">{_escape(author)} · {lesson_count}课时</div>
            </div>
            <div style="padding:16px 20px;">
                <div style="font-size:14px;color:rgba(255,255,255,0.6);min-height:40px;">{_escape(desc)}</div>
                <div style="display:flex;justify-content:space-between;align-items:center;margin-top:12px;">
                    <div>
                        <span style="font-size:20px;font-weight:bold;color:#A78BFA;">
                            {'✅ 已购' if purchased else f'¥{price}'}
                        </span>
                        <span style="font-size:12px;color:rgba(255,255,255,0.3);margin-left:8px;">{free_count}节免费</span>
                    </div>
                    <span style="font-size:12px;color:{'#10B981' if purchased else '#7C3AED'};">
                        {f'进度 {progress}%' if purchased and progress > 0 else ('继续学习' if purchased else '了解详情')}
                    </span>
                </div>
                {f'<div style="margin-top:8px;height:4px;background:rgba(255,255,255,0.08);border-radius:2px;overflow:hidden;"><div style="height:100%;width:{progress}%;background:linear-gradient(90deg,#10B981,#34D399);border-radius:2px;"></div></div>' if purchased and progress > 0 else ''}
            </div>
        </div>
        """, unsafe_allow_html=True)

    label = "📖 继续学习" if purchased else "📖 了解详情"
    if st.button(label, key=f"course_{course['id']}", use_container_width=True):
        if on_click: on_click(course)


def course_detail_view(course: dict, on_back=None, on_purchase=None, on_lesson_click=None):
    """课程详情页（含课时列表）"""
    col1, col2 = st.columns([1, 5])
    with col1:
        if st.button("‹ 返回课程列表", use_container_width=True):
            if on_back: on_back()
    with col2:
        st.header(f"{course.get('cover_emoji','📚')} {_escape(course.get('title',''))}")

    st.markdown(f"""
        <div style="background:rgba(255,255,255,0.04);border-radius:12px;padding:20px;margin:10px 0;">
            <div style="color:rgba(255,255,255,0.6);font-size:14px;">{_escape(course.get('description',''))}</div>
            <div style="display:flex;gap:16px;margin-top:12px;flex-wrap:wrap;">
                <span style="font-size:13px;color:rgba(255,255,255,0.4);">👤 {_escape(course.get('author',''))}</span>
                <span style="font-size:13px;color:rgba(255,255,255,0.4);">📚 {course.get('lesson_count',0)} 课时</span>
                <span style="font-size:13px;color:rgba(255,255,255,0.4);">🏷 {_escape(course.get('category',''))}</span>
            </div>
        </div>
    """, unsafe_allow_html=True)

    purchased = course.get("purchased", False)
    progress = course.get("progress", 0)

    if not purchased:
        price = course.get("price", 0)
        if st.button(f"🔓 解锁全部课程 ¥{price}", use_container_width=True, type="primary"):
            if on_purchase: on_purchase(course["id"])
    else:
        st.success(f"✅ 已购买 · 学习进度 {progress}%")
        if progress > 0: st.progress(progress / 100)

    st.divider()
    st.subheader("📋 课时列表")
    for i, lesson in enumerate(course.get("lessons", [])):
        is_free = lesson.get("is_free", False)
        can_view = purchased or is_free
        lock = "" if can_view else "🔒"
        completed = "✅" if lesson.get("completed") else ""
        st.markdown(f"""
            <div style="background:rgba(255,255,255,{'0.04' if can_view else '0.02'});border-radius:8px;padding:14px;margin:6px 0;border-left:3px solid {'#10B981' if lesson.get('completed') else '#7C3AED' if can_view else '#6B7280'};">
                <div style="display:flex;justify-content:space-between;align-items:center;">
                    <div>
                        <span style="font-size:14px;font-weight:bold;color:{'white' if can_view else 'rgba(255,255,255,0.3)'};">{completed}{lock} 第{i+1}课 {_escape(lesson.get('title',''))}</span>
                        <span style="font-size:12px;color:rgba(255,255,255,0.3);margin-left:8px;">{lesson.get('duration','')}</span>
                    </div>
                    <span style="font-size:12px;color:{'#10B981' if is_free else '#A78BFA'};">{'🆓 免费' if is_free else ('🔓 已解锁' if purchased else '🔒')}</span>
                </div>
                <div style="font-size:13px;color:rgba(255,255,255,0.4);margin-top:4px;">{_escape(lesson.get('content',''))[:80]}{'...' if len(lesson.get('content','')) > 80 else ''}</div>
            </div>
        """, unsafe_allow_html=True)
        if can_view:
            btn = "📖 继续学习" if lesson.get("completed") else "▶ 开始学习"
            if st.button(btn, key=f"lesson_{lesson['id']}", use_container_width=True):
                if on_lesson_click: on_lesson_click(lesson)


def lesson_view(lesson: dict, course_title: str, on_complete=None, on_back=None):
    """课时学习视图"""
    if st.button(f"‹ 返回 {_escape(course_title)}"):
        if on_back: on_back()
    st.divider()
    st.markdown(f"### 📖 {_escape(lesson.get('title',''))}")
    st.markdown(f"**时长:** {lesson.get('duration','')}")
    st.divider()
    st.markdown(f"""
        <div style="background:rgba(255,255,255,0.04);border-radius:12px;padding:24px;margin:10px 0;line-height:1.8;">
            <div style="color:rgba(255,255,255,0.85);font-size:15px;">{_escape(lesson.get('content',''))}</div>
        </div>
    """, unsafe_allow_html=True)
    if not lesson.get("completed"):
        if st.button("✅ 标记为已完成", use_container_width=True, type="primary"):
            if on_complete: on_complete(lesson["id"])


def user_learning_section(learning_data: dict, on_course_click=None):
    """用户学习进度概览"""
    courses = learning_data.get("courses", [])
    if not courses:
        st.info("💡 您还没有购买课程，前往「知识库」选购吧")
        return
    for c in courses:
        prog = c.get("progress", 0)
        st.markdown(f"""
            <div style="background:rgba(255,255,255,0.04);border-radius:10px;padding:14px;margin:8px 0;border-left:3px solid {'#10B981' if prog >= 100 else '#F59E0B'};">
                <div style="display:flex;justify-content:space-between;align-items:center;">
                    <div>
                        <span style="font-size:15px;font-weight:bold;color:white;">{_escape(c.get('cover_emoji','📚'))} {_escape(c.get('title',''))}</span>
                        <span style="font-size:12px;color:rgba(255,255,255,0.3);margin-left:8px;">{c.get('completed_lessons',0)}/{c.get('total_lessons',0)}课时</span>
                    </div>
                    <span style="font-size:14px;font-weight:bold;color:{'#10B981' if prog >= 100 else '#F59E0B'};">{prog}%</span>
                </div>
                <div style="margin-top:8px;height:4px;background:rgba(255,255,255,0.08);border-radius:2px;overflow:hidden;"><div style="height:100%;width:{prog}%;background:linear-gradient(90deg,#7C3AED,#A78BFA);border-radius:2px;"></div></div>
            </div>
        """, unsafe_allow_html=True)
        if st.button(f"📖 继续学习", key=f"learn_{c['id']}", use_container_width=True):
            if on_course_click: on_course_click(c)


# ─── 创业小工具 ───

TOOL_NAMES = {
    "equity_dilution": "📉 股权稀释计算器",
    "valuation": "💰 公司估值测算",
    "equity_split": "📋 股权分配模板",
    "business_scope": "🏢 经营范围推荐",
    "checklist": "📝 注册材料清单",
    "bookkeeping": "📊 简易记账表格",
}


def equity_dilution_calculator():
    """股权稀释计算器"""
    st.subheader("📉 股权稀释计算器")
    st.caption("计算多轮融资后的股权稀释比例")

    with st.form("equity_dilution_form"):
        col1, col2 = st.columns(2)
        with col1:
            founder_share = st.number_input("创始人初始持股 (%)", value=100.0, min_value=0.0, max_value=100.0, step=5.0)
        with col2:
            rounds = st.number_input("融资轮数", value=1, min_value=1, max_value=5, step=1)

        dilutions = []
        for i in range(int(rounds)):
            d = st.number_input(f"第 {i+1} 轮出让比例 (%)", value=10.0, min_value=0.0, max_value=100.0, step=1.0, key=f"dil_{i}")
            dilutions.append(d)

        submitted = st.form_submit_button("📊 开始测算", use_container_width=True, type="primary")

    if submitted:
        remaining = founder_share
        results = []
        for i, d in enumerate(dilutions):
            given = remaining * d / 100
            remaining -= given
            results.append((i + 1, d, given, remaining))

        st.divider()
        st.success(f"### 最终创始人持股: **{remaining:.2f}%**")

        data = []
        for rnd, pct, given, remain in results:
            data.append({"轮次": f"第{rnd}轮", "出让比例": f"{pct}%", "出让股份": f"{given:.2f}%", "剩余持股": f"{remain:.2f}%"})
        st.dataframe(data, use_container_width=True, hide_index=True)

        if st.button("📋 复制结果", key="copy_dilution"):
            text = f"股权稀释测算结果\n创始人初始持股: {founder_share}%\n"
            for rnd, pct, given, remain in results:
                text += f"第{rnd}轮: 出让{pct}%, 剩余{remain:.2f}%\n"
            text += f"\n最终创始人持股: {remaining:.2f}%"
            st.code(text, language="text")
            st.toast("✅ 已复制，请手动选中复制")


def valuation_estimator():
    """公司估值测算"""
    st.subheader("💰 公司估值测算")
    st.caption("基于营收和行业倍数的估值估算")

    with st.form("valuation_form"):
        col1, col2 = st.columns(2)
        with col1:
            revenue = st.number_input("上年营收 (万元)", value=100.0, min_value=0.0, step=10.0)
        with col2:
            growth_rate = st.number_input("年增长率 (%)", value=30.0, min_value=0.0, max_value=1000.0, step=5.0)

        industry = st.selectbox("行业", ["互联网/科技", "消费品", "企业服务", "医疗健康", "教育", "其他"], index=0)
        industry_multiple = {"互联网/科技": 8, "消费品": 3, "企业服务": 5, "医疗健康": 6, "教育": 4, "其他": 3}
        base_multiple = industry_multiple.get(industry, 3)

        st.caption(f"建议估值倍数: {base_multiple}x (基于{industry}行业)")

        if st.form_submit_button("📊 开始测算", use_container_width=True, type="primary"):
            projected_revenue = revenue * (1 + growth_rate / 100)
            valuation_low = projected_revenue * base_multiple * 0.8
            valuation_mid = projected_revenue * base_multiple
            valuation_high = projected_revenue * base_multiple * 1.2

            st.divider()
            col1, col2, col3 = st.columns(3)
            with col1: stat_card("保守估值", f"¥{valuation_low:.0f}万")
            with col2: stat_card("合理估值", f"¥{valuation_mid:.0f}万")
            with col3: stat_card("乐观估值", f"¥{valuation_high:.0f}万")

            st.info(f"📌 基于 {revenue:.0f}万营收 × {growth_rate:.0f}%增长率 → 预测营收 {projected_revenue:.0f}万 × {base_multiple}x 行业倍数")


def equity_split_template():
    """股权分配模板"""
    st.subheader("📋 股权分配模板")
    st.caption("创业团队股权分配参考方案")

    with st.form("equity_split_form"):
        founders = st.number_input("联合创始人人数", value=3, min_value=1, max_value=10, step=1)
        has_investor = st.checkbox("预留投资人期权池", value=True)
        pool_pct = st.number_input("期权池比例 (%)", value=15.0, min_value=0.0, max_value=50.0, step=5.0) if has_investor else 0

        if st.form_submit_button("📋 生成模板", use_container_width=True, type="primary"):
            remaining = 100 - pool_pct
            if founders > 0:
                # 创始人分配：CEO 通常较多
                shares = []
                ceo_pct = remaining * 0.35
                shares.append(("CEO (创始人)", f"{ceo_pct:.1f}%"))
                remaining_after_ceo = remaining - ceo_pct
                for i in range(founders - 1):
                    pct = remaining_after_ceo / (founders - 1) if founders > 1 else 0
                    shares.append((f"联合创始人 {i+2}", f"{pct:.1f}%"))

                st.divider()
                st.success("### 建议股权分配方案")
                for role, pct in shares:
                    st.markdown(f"- **{role}**: {pct}")
                if pool_pct > 0:
                    st.markdown(f"- **期权池**: {pool_pct:.1f}%")

                st.divider()
                if st.button("📋 复制结果", key="copy_equity"):
                    text = "股权分配方案\n"
                    for role, pct in shares:
                        text += f"{role}: {pct}\n"
                    if pool_pct > 0:
                        text += f"期权池: {pool_pct}%\n"
                    st.code(text, language="text")
                    st.toast("✅ 已生成，请手动复制")


def business_scope_recommender():
    """经营范围智能推荐"""
    st.subheader("🏢 经营范围推荐")
    st.caption("根据行业自动推荐经营范围表述")

    industry_templates = {
        "科技/互联网": {
            "desc": "适用于软件开发、互联网服务",
            "items": [
                "计算机软硬件的技术开发、技术咨询、技术服务",
                "网络技术开发；互联网信息服务",
                "数据处理和存储服务",
                "计算机系统集成",
            ]
        },
        "餐饮/食品": {
            "desc": "适用于餐饮门店、食品加工",
            "items": [
                "餐饮服务；餐饮管理",
                "食品生产、加工、销售",
                "预包装食品的销售",
                "餐饮项目策划及咨询",
            ]
        },
        "零售/电商": {
            "desc": "适用于线上/线下零售",
            "items": [
                "日用百货、电子产品、服装的销售",
                "互联网零售",
                "品牌管理；市场营销策划",
                "供应链管理服务",
            ]
        },
        "教育/培训": {
            "desc": "适用于教育培训机构",
            "items": [
                "教育科技领域内的技术开发",
                "教育信息咨询",
                "文化艺术交流活动策划",
                "教学设备和软件的开发与销售",
            ]
        },
        "咨询/服务": {
            "desc": "适用于管理咨询、企业服务",
            "items": [
                "企业管理咨询；商务信息咨询",
                "市场调研；市场营销策划",
                "会务服务；展览展示服务",
                "企业形象策划",
            ]
        },
    }

    with st.form("business_scope_form"):
        industry = st.selectbox("选择行业", list(industry_templates.keys()))
        if st.form_submit_button("🏢 生成经营范围", use_container_width=True, type="primary"):
            tmpl = industry_templates[industry]
            st.divider()
            st.info(f"📌 {tmpl['desc']}")
            st.markdown("**推荐的经营范围表述：**")
            for item in tmpl["items"]:
                st.markdown(f"- {item}")

            text = "经营范围:\n" + "\n".join(f"- {i}" for i in tmpl["items"])
            if st.button("📋 复制结果", key="copy_scope"):
                st.code(text, language="text")
                st.toast("✅ 已生成，请手动复制")


def registration_checklist():
    """注册材料清单自动生成"""
    st.subheader("📝 注册材料清单")
    st.caption("根据企业类型自动生成注册所需材料清单")

    company_types = {
        "有限责任公司": {
            "desc": "最适合创业者的公司形式",
            "materials": [
                "公司名称预先核准通知书",
                "法定代表人身份证明（身份证复印件）",
                "股东身份证明及出资证明",
                "公司章程（需全体股东签字）",
                "注册地址证明（房产证/租赁合同）",
                "经营范围说明",
                "董事、监事、经理任职文件",
                "企业设立登记申请书",
            ]
        },
        "股份有限公司": {
            "desc": "适合规模较大、有上市计划的企业",
            "materials": [
                "公司名称预先核准通知书",
                "发起人身份证明",
                "公司章程",
                "注册地址证明",
                "验资报告",
                "创立大会会议记录",
                "董事会、监事会决议文件",
                "企业设立登记申请书",
            ]
        },
        "个体工商户": {
            "desc": "适合个人小本经营",
            "materials": [
                "经营者身份证明（身份证复印件）",
                "经营场所证明",
                "经营范围说明",
                "个体工商户开业登记申请书",
                "名称预先核准通知书（如有）",
            ]
        },
    }

    with st.form("checklist_form"):
        ctype = st.selectbox("企业类型", list(company_types.keys()))
        if st.form_submit_button("📝 生成清单", use_container_width=True, type="primary"):
            info = company_types[ctype]
            st.divider()
            st.info(f"📌 {info['desc']}")
            st.markdown(f"**{ctype} 注册所需材料：**")
            for i, m in enumerate(info["materials"], 1):
                st.markdown(f"{'✅' if i <= 3 else '⬜'} {i}. {m}")

            st.divider()
            st.warning("⚠️ 以上材料清单仅供参考，具体要求以当地市场监管局为准")
            text = f"{ctype}注册材料清单:\n" + "\n".join(f"{i}. {m}" for i, m in enumerate(info["materials"], 1))
            if st.button("📋 复制清单", key="copy_checklist"):
                st.code(text, language="text")
                st.toast("✅ 已生成，请手动复制")


def simple_bookkeeping():
    """简易记账表格"""
    st.subheader("📊 简易记账表格")
    st.caption("快速记录日常收支")

    if "bookkeeping_entries" not in st.session_state:
        st.session_state.bookkeeping_entries = []

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        bk_type = st.selectbox("类型", ["收入", "支出"], key="bk_type")
    with col2:
        bk_cat = st.selectbox("分类", {
            "收入": ["营业收入", "投资款", "借款", "其他收入"],
            "支出": ["房租", "工资", "采购", "营销", "办公", "税费", "其他支出"],
        }[bk_type], key="bk_cat")
    with col3:
        bk_amount = st.number_input("金额 (元)", value=0.0, min_value=0.0, step=100.0, key="bk_amount")
    with col4:
        bk_note = st.text_input("备注", key="bk_note")

    if st.button("➕ 添加记录", use_container_width=True):
        if bk_amount > 0:
            st.session_state.bookkeeping_entries.append({
                "type": bk_type, "category": bk_cat,
                "amount": bk_amount if bk_type == "收入" else -bk_amount,
                "note": bk_note,
            })
            st.rerun()

    st.divider()
    entries = st.session_state.bookkeeping_entries

    if entries:
        total_income = sum(e["amount"] for e in entries if e["amount"] > 0)
        total_expense = sum(abs(e["amount"]) for e in entries if e["amount"] < 0)
        balance = total_income - total_expense

        col1, col2, col3 = st.columns(3)
        with col1: stat_card("总收入", f"¥{total_income:,.0f}")
        with col2: stat_card("总支出", f"¥{total_expense:,.0f}")
        col3_colored = f"¥{balance:,.0f}" if balance >= 0 else f"¥{balance:,.0f}"
        with col3:
            st.markdown(
                f"""
                <div style="background:rgba(255,255,255,0.05);border-radius:12px;padding:16px;text-align:center;margin:10px 0;">
                    <div style="font-size:24px;font-weight:bold;color:{'#10B981' if balance >= 0 else '#EF4444'};">{col3_colored}</div>
                    <div style="font-size:14px;color:rgba(255,255,255,0.8);margin-top:4px;">结余</div>
                </div>
                """, unsafe_allow_html=True)

        data = []
        for e in entries:
            data.append({"类型": e["type"], "分类": e["category"],
                         "金额": f"¥{abs(e['amount']):,.0f}", "备注": e["note"]})
        st.dataframe(data, use_container_width=True, hide_index=True)

        if st.button("🗑 清空记录"):
            st.session_state.bookkeeping_entries = []
            st.rerun()

        if st.button("📋 导出记录"):
            text = "收支记录\n"
            for e in entries:
                text += f"{e['type']} | {e['category']} | ¥{abs(e['amount']):,.0f} | {e['note']}\n"
            text += f"\n总收入: ¥{total_income:,.0f} | 总支出: ¥{total_expense:,.0f} | 结余: ¥{balance:,.0f}"
            st.code(text, language="text")
            st.toast("✅ 已生成，请手动复制")
    else:
        st.info("暂无记录，请添加收支")


TOOL_FUNCTIONS = {
    "equity_dilution": equity_dilution_calculator,
    "valuation": valuation_estimator,
    "equity_split": equity_split_template,
    "business_scope": business_scope_recommender,
    "checklist": registration_checklist,
    "bookkeeping": simple_bookkeeping,
}


# ─── 创业者社群 ───

COMMUNITY_TOPICS = ["全部", "行业交流", "经验分享", "问答求助", "资源对接", "线下活动", "融资对接"]


def post_card(post: dict, on_like=None, on_comment=None, on_delete=None, current_user_id=None):
    """帖子卡片组件"""
    pid = post["id"]
    uid = post.get("user_id")
    phone = post.get("phone_masked", "匿名")
    content = post.get("content", "")
    title = post.get("title", "")
    topic = post.get("topic_tag", "")
    likes = post.get("likes", 0)
    created = post.get("created_at", "")[:10]
    is_own = current_user_id and uid == current_user_id

    st.markdown(f"""
        <div style="background:rgba(255,255,255,0.04);border-radius:12px;padding:18px;margin:10px 0;border:1px solid rgba(255,255,255,0.06);">
            <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;">
                <div>
                    <span style="font-size:14px;font-weight:bold;color:#A78BFA;">{_escape(phone)}</span>
                    <span style="font-size:12px;color:rgba(255,255,255,0.3);margin-left:8px;">{created}</span>
                </div>
                {f'<span style="font-size:11px;padding:2px 8px;border-radius:10px;background:#7C3AED33;color:#A78BFA;">{_escape(topic)}</span>' if topic else ''}
            </div>
            {f'<div style="font-size:16px;font-weight:bold;color:white;margin-bottom:6px;">{_escape(title)}</div>' if title else ''}
            <div style="font-size:14px;color:rgba(255,255,255,0.8);line-height:1.6;">{_escape(content)}</div>
            <div style="display:flex;gap:12px;margin-top:12px;font-size:13px;color:rgba(255,255,255,0.4);">
                <span>❤️ {likes}</span>
                <span>💬 评论</span>
            </div>
        </div>
    """, unsafe_allow_html=True)

    col1, col2, col3, col4 = st.columns([1, 1, 1, 1])
    with col1:
        if st.button("❤️ 点赞", key=f"like_{pid}", use_container_width=True):
            if on_like: on_like(pid)
    with col2:
        if st.button("💬 评论", key=f"cmt_{pid}", use_container_width=True):
            if on_comment: on_comment(pid)
    with col3:
        if st.button("📩 私信", key=f"msg_{pid}", use_container_width=True):
            st.session_state._pending_msg_to = uid
    with col4:
        if is_own and st.button("🗑", key=f"del_{pid}", use_container_width=True):
            if on_delete: on_delete(pid)


def post_create_form(on_submit=None):
    """发布帖子表单"""
    with st.form("post_form", clear_on_submit=True):
        title = st.text_input("标题（选填）", placeholder="给你的帖子起个标题")
        content = st.text_area("内容", placeholder="分享你的创业经验、困惑、资源...", height=150)
        topic = st.selectbox("话题分类", COMMUNITY_TOPICS[1:])
        if st.form_submit_button("📤 发布帖子", use_container_width=True, type="primary"):
            if content.strip():
                if on_submit: on_submit(content.strip(), title.strip(), topic)
            else:
                st.error("内容不能为空")


def comment_section(post_id: int, comments: list, on_add=None, current_user_id=None):
    """评论区组件"""
    st.markdown("**💬 评论**")
    with st.form(key=f"comment_form_{post_id}", clear_on_submit=True):
        comment_text = st.text_input("写评论...", label_visibility="collapsed", key=f"ci_{post_id}")
        if st.form_submit_button("发送", use_container_width=True):
            if comment_text.strip() and on_add:
                on_add(post_id, comment_text.strip())

    for c in comments:
        phone = c.get("phone_masked", "匿名")
        st.markdown(f"""
            <div style="background:rgba(255,255,255,0.03);border-radius:8px;padding:10px;margin:4px 0;">
                <span style="font-size:12px;color:#A78BFA;">{_escape(phone)}</span>
                <span style="font-size:12px;color:rgba(255,255,255,0.3);margin-left:6px;">{c.get('created_at','')[:16]}</span>
                <div style="font-size:14px;color:rgba(255,255,255,0.8);margin-top:2px;">{_escape(c.get('content',''))}</div>
            </div>
        """, unsafe_allow_html=True)


def event_card(event: dict, on_register=None):
    """活动海报卡片"""
    eid = event["id"]
    title = event.get("title", "")
    desc = event.get("description", "")
    loc = event.get("location", "")
    date = event.get("event_date", "")
    max_p = event.get("max_participants", 0)
    cur_p = event.get("current_participants", 0)
    registered = event.get("registered", False)
    full = cur_p >= max_p

    status_color = "#10B981" if not full else "#EF4444"
    status_text = f"{cur_p}/{max_p}人 {'✅ 已报名' if registered else '📌 余位充足' if not full else '❌ 已满'}"

    st.markdown(f"""
        <div style="background:linear-gradient(135deg,#7C3AED22,#A78BFA11);border-radius:12px;padding:20px;margin:10px 0;border:1px solid rgba(124,58,237,0.2);">
            <div style="font-size:18px;font-weight:bold;color:white;">📅 {_escape(title)}</div>
            <div style="font-size:14px;color:rgba(255,255,255,0.6);margin-top:6px;">{_escape(desc)}</div>
            <div style="display:flex;gap:16px;margin-top:10px;flex-wrap:wrap;font-size:13px;color:rgba(255,255,255,0.4);">
                <span>📍 {_escape(loc)}</span>
                <span>🗓 {date}</span>
                <span style="color:{status_color};">{status_text}</span>
            </div>
        </div>
    """, unsafe_allow_html=True)

    if not registered and not full:
        if st.button("📝 报名参加", key=f"evt_{eid}", use_container_width=True, type="primary"):
            if on_register: on_register(eid)
    elif registered:
        st.success("✅ 已报名")
    else:
        st.warning("❌ 名额已满")


def message_box(messages: list, on_send=None, current_user_id=None):
    """私信盒子"""
    st.subheader("💬 我的私信")
    for m in messages:
        is_from_me = m.get("from_user_id") == current_user_id
        align = "right" if is_from_me else "left"
        color = "#7C3AED" if is_from_me else "rgba(255,255,255,0.08)"
        st.markdown(f"""
            <div style="text-align:{align};margin:4px 0;">
                <div style="display:inline-block;background:{color};border-radius:10px;padding:8px 14px;max-width:70%;">
                    <div style="font-size:14px;color:white;">{_escape(m.get('content',''))}</div>
                    <div style="font-size:10px;color:rgba(255,255,255,0.3);margin-top:2px;">{m.get('created_at','')[:16]}</div>
                </div>
            </div>
        """, unsafe_allow_html=True)