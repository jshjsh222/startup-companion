import streamlit as st
import time
from theme import apply_theme
from components import *
from backend.frontend_api import (
    call_agent_api, login_user, register_user,
    list_projects, create_project, delete_project,
    list_notifications, mark_notification_read, mark_all_notifications_read,
    get_project_detail, update_project_detail,
    create_milestone, update_milestone, delete_milestone,
    add_financial, delete_financial,
    upload_attachment, delete_attachment,
    export_project,
    generate_tasks, list_tasks, update_task, submit_checkin, request_extension, task_history,
    list_courses, get_course_detail, purchase_course, update_lesson_progress, get_user_learning,
    list_posts, create_post, delete_post, list_comments, create_comment, toggle_like,
    list_events, register_event, list_messages, send_message,
    list_sessions, create_session, delete_session, rename_session,
    admin_stats, admin_list_users, admin_create_course, admin_update_course, admin_delete_course,
    admin_add_lesson, admin_delete_post, admin_delete_event, admin_send_notification,
    admin_knowledge_stats, admin_knowledge_add, admin_knowledge_list,
    admin_knowledge_delete, admin_knowledge_search,
    list_session_messages, save_session_message,
)

# 应用主题
apply_theme()

# PWA 支持
st.markdown("""
<link rel="manifest" href="data:application/json;base64,ewogICJuYW1lIjogIuWbvueJhSIsCiAgInNob3J0X25hbWUiOiAi5Zu+54mHIiwKICAic3RhcnRfdXJsIjogIi4iLAogICJkaXNwbGF5IjogInN0YW5kb25lIiwKICAiYmFja2dyb3VuZF9jb2xvciI6ICIjMEIwRjE5IiwKICAidGhlbWVfY29sb3IiOiAiIzdDM0FFRCIsCiAibmFtZSI6ICLlm77niYUiLAogICJzaG9ydF9uYW1lIjogIuWbvueJhyIKfQ==">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
""", unsafe_allow_html=True)

# ─── 初始化会话状态 ───
if "messages" not in st.session_state:
    st.session_state.messages = []
if "current_session" not in st.session_state:
    st.session_state.current_session = "新对话"
if "current_session_id" not in st.session_state:
    st.session_state.current_session_id = None
if "sessions_list" not in st.session_state:
    st.session_state.sessions_list = []
if "sessions_loaded" not in st.session_state:
    st.session_state.sessions_loaded = False
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "user_id" not in st.session_state:
    st.session_state.user_id = None
if "auth_page" not in st.session_state:
    st.session_state.auth_page = "login"  # "login" or "register"
if "preset_prompt" not in st.session_state:
    st.session_state.preset_prompt = None
if "preset_label" not in st.session_state:
    st.session_state.preset_label = None
if "ai_role" not in st.session_state:
    st.session_state.ai_role = "general"
if "custom_instruction" not in st.session_state:
    st.session_state.custom_instruction = ""
if "token" not in st.session_state:
    st.session_state.token = None
if "user_role" not in st.session_state:
    st.session_state.user_role = "user"
if "admin_page" not in st.session_state:
    st.session_state.admin_page = "dashboard"
if "page" not in st.session_state:
    st.session_state.page = "dashboard"  # "dashboard" or "chat"
if "projects" not in st.session_state:
    st.session_state.projects = []
if "notifications" not in st.session_state:
    st.session_state.notifications = []
if "unread_count" not in st.session_state:
    st.session_state.unread_count = 0
if "show_notifications" not in st.session_state:
    st.session_state.show_notifications = False
if "show_create_project" not in st.session_state:
    st.session_state.show_create_project = False
if "current_project" not in st.session_state:
    st.session_state.current_project = None
if "current_project_detail" not in st.session_state:
    st.session_state.current_project_detail = None
if "_pending_save" not in st.session_state:
    st.session_state._pending_save = None
if "_pending_milestone" not in st.session_state:
    st.session_state._pending_milestone = None
if "_pending_milestone_status" not in st.session_state:
    st.session_state._pending_milestone_status = None
if "_pending_milestone_delete" not in st.session_state:
    st.session_state._pending_milestone_delete = None
if "_pending_financial" not in st.session_state:
    st.session_state._pending_financial = None
if "_pending_financial_delete" not in st.session_state:
    st.session_state._pending_financial_delete = None
if "_pending_upload" not in st.session_state:
    st.session_state._pending_upload = None
if "_pending_attachment_delete" not in st.session_state:
    st.session_state._pending_attachment_delete = None
if "_pending_export" not in st.session_state:
    st.session_state._pending_export = None
if "_pending_task_generate" not in st.session_state:
    st.session_state._pending_task_generate = None
if "_pending_task_checkin" not in st.session_state:
    st.session_state._pending_task_checkin = None
if "_pending_task_checkin_submit" not in st.session_state:
    st.session_state._pending_task_checkin_submit = None
if "_pending_task_extend" not in st.session_state:
    st.session_state._pending_task_extend = None
if "_pending_task_extend_submit" not in st.session_state:
    st.session_state._pending_task_extend_submit = None
if "_pending_task_status" not in st.session_state:
    st.session_state._pending_task_status = None
if "_pending_task_history" not in st.session_state:
    st.session_state._pending_task_history = None
if "_pending_task_history_data" not in st.session_state:
    st.session_state._pending_task_history_data = None
if "_pending_course_id" not in st.session_state:
    st.session_state._pending_course_id = None
if "_pending_course_detail" not in st.session_state:
    st.session_state._pending_course_detail = None
if "_pending_lesson_view" not in st.session_state:
    st.session_state._pending_lesson_view = None
if "_cached_courses" not in st.session_state:
    st.session_state._cached_courses = []
if "_cached_learning" not in st.session_state:
    st.session_state._cached_learning = None
if "_active_tool" not in st.session_state:
    st.session_state._active_tool = None
if "_community_posts" not in st.session_state:
    st.session_state._community_posts = []
if "_community_comments" not in st.session_state:
    st.session_state._community_comments = {}
if "_community_subpage" not in st.session_state:
    st.session_state._community_subpage = "feed"
if "_pending_msg_to" not in st.session_state:
    st.session_state._pending_msg_to = None
if "_regenerate_query" not in st.session_state:
    st.session_state._regenerate_query = None

# ─── 退出登录 ───
def do_logout():
    st.session_state.logged_in = False
    st.session_state.user_id = None
    st.session_state.token = None
    st.session_state.messages = []
    st.session_state.current_session = "新对话"
    st.rerun()

# ═══════════════════════════════════════════
#  未登录 → 显示登录/注册页
# ═══════════════════════════════════════════
if not st.session_state.logged_in:
    st.markdown(
        """
        <div style="text-align: center; padding: 40px 20px;">
            <h1 style="
                background: linear-gradient(135deg, #7C3AED, #A78BFA);
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
                font-size: 48px;
                margin-bottom: 8px;
            ">🤖 创业陪跑 Agent</h1>
            <p style="color: rgba(255,255,255,0.6); font-size: 16px; margin-bottom: 32px;">
                您的 AI 创业智能助手
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # 登录/注册切换标签
    col1, col2 = st.columns(2)
    with col1:
        if st.button("🔑 登录", use_container_width=True,
                     type="primary" if st.session_state.auth_page == "login" else "secondary"):
            st.session_state.auth_page = "login"
            st.rerun()
    with col2:
        if st.button("📝 注册", use_container_width=True,
                     type="primary" if st.session_state.auth_page == "register" else "secondary"):
            st.session_state.auth_page = "register"
            st.rerun()

    st.divider()

    mode = st.session_state.auth_page
    submitted, phone, password = auth_form(mode)

    if submitted:
        if mode == "login":
            result = login_user(phone, password)
        else:
            result = register_user(phone, password)

        if result.get("success"):
            if mode == "login":
                st.session_state.logged_in = True
                st.session_state.user_id = result.get("user_id")
                st.session_state.token = result.get("token", "")
                st.session_state.user_role = result.get("role", "user")
                st.success("🎉 登录成功！")
                time.sleep(0.5)
                st.rerun()
            else:
                st.success("🎉 注册成功！请登录")
                st.session_state.auth_page = "login"
                time.sleep(0.5)
                st.rerun()
        else:
            st.error(f"❌ {result.get('msg', '操作失败')}")

    st.stop()  # 未登录不显示主界面

# ═══════════════════════════════════════════
#  已登录 → 页面导航 + 主界面
# ═══════════════════════════════════════════

# ─── 侧边栏导航（层级结构） ───
with st.sidebar:
    st.title("🤖 创业陪跑 Agent")
    user_info_card(st.session_state.user_id, do_logout)
    st.divider()

    # ─── 一级：创业项目管理 ───
    st.markdown("**📁 创业项目管理**")
    col_p1, col_p2 = st.columns(2)
    with col_p1:
        if st.button("📊 看板", use_container_width=True,
                     type="primary" if st.session_state.page == "dashboard" else "secondary"):
            st.session_state.page = "dashboard"
            st.rerun()
    with col_p2:
        if st.button("🚀 新建", use_container_width=True,
                     type="primary" if st.session_state.show_create_project else "secondary"):
            st.session_state.show_create_project = True
            st.session_state.page = "dashboard"
            st.rerun()

    # ─── 一级：AI 创业助手 ───
    st.markdown("**🧠 AI 创业助手**")
    col_a1, col_a2 = st.columns(2)
    with col_a1:
        if st.button("💬 对话", use_container_width=True,
                     type="primary" if st.session_state.page == "chat" else "secondary"):
            st.session_state.page = "chat"
            st.rerun()
    with col_a2:
        if st.button("📚 知识库", use_container_width=True,
                     type="primary" if st.session_state.page == "courses" else "secondary"):
            st.session_state.page = "courses"
            st.session_state._cached_courses = []
            st.rerun()

    # ─── 一级：工具箱 ───
    st.markdown("**🛠 创业工具箱**")
    if st.button("🧰 全部工具", use_container_width=True,
                 type="primary" if st.session_state.page == "tools" else "secondary"):
        st.session_state.page = "tools"
        st.rerun()

    # ─── 一级：社群 ───
    st.markdown("**👥 创业者社群**")
    if st.button("🌐 进入社群", use_container_width=True,
                 type="primary" if st.session_state.page == "community" else "secondary"):
        st.session_state.page = "community"
        st.session_state._community_posts = []
        st.rerun()

    st.divider()

    # 通知入口（带红点）
    notif_label = "🔔 通知公告"
    if st.session_state.unread_count > 0:
        notif_label += f"  🔴{st.session_state.unread_count}"
    if st.button(notif_label, use_container_width=True):
        st.session_state.show_notifications = True

    # 管理员入口（仅 admin 角色可见）
    if st.session_state.get("user_role") == "admin":
        st.divider()
        st.markdown("🔐 **管理后台**")
        admin_pages = [
            ("📊 仪表盘", "dashboard"),
            ("👥 用户管理", "users"),
            ("📚 课程管理", "courses"),
            ("🌐 社群管理", "community"),
            ("📢 通知管理", "notifications"),
            ("📚 知识库", "knowledge"),
        ]
        for label, key in admin_pages:
            if st.button(label, key=f"admin_{key}",
                         type="primary" if st.session_state.admin_page == key else "secondary",
                         use_container_width=True):
                st.session_state.admin_page = key
                st.session_state.page = "admin"
                st.rerun()


# ═══════════════════════════════════════════
#  项目总看板页面
# ═══════════════════════════════════════════
if st.session_state.page == "dashboard":
    st.header("📊 创业项目总看板")

    # 加载项目数据
    if not st.session_state.projects:
        result = list_projects(st.session_state.token or "")
        if result.get("success"):
            st.session_state.projects = result["data"].get("projects", [])

    # 加载通知数据
    if not st.session_state.notifications:
        n_result = list_notifications(st.session_state.token or "")
        if n_result.get("success"):
            nd = n_result["data"]
            st.session_state.notifications = nd.get("notifications", [])
            st.session_state.unread_count = nd.get("unread_count", 0)

    # ─── 通知公告弹窗 ───
    if st.session_state.show_notifications:
        st.subheader("📢 通知公告")
        def _mark_read(nid):
            mark_notification_read(nid, st.session_state.token or "")
            st.session_state.notifications = []
            st.rerun()
        def _mark_all():
            mark_all_notifications_read(st.session_state.token or "")
            st.session_state.notifications = []
            st.rerun()
        def _close_notif():
            st.session_state.show_notifications = False
            st.rerun()

        notification_modal(
            st.session_state.notifications,
            st.session_state.unread_count,
            on_close=_close_notif,
            on_mark_read=_mark_read,
            on_mark_all_read=_mark_all,
        )
        if st.button("🔙 返回看板", use_container_width=True):
            _close_notif()

    # ─── 新建项目弹窗 ───
    elif st.session_state.show_create_project:
        st.subheader("🚀 新建创业项目")
        def _create(name, desc):
            result = create_project(name, desc, st.session_state.token or "")
            if result.get("success"):
                st.success("🎉 项目创建成功！")
                st.session_state.projects = []
                st.session_state.show_create_project = False
                time.sleep(0.5)
                st.rerun()
            else:
                st.error(f"❌ {result.get('msg', '创建失败')}")
        project_create_modal(on_create=_create)
        if st.button("🔙 返回看板", use_container_width=True):
            st.session_state.show_create_project = False
            st.rerun()

    # ─── 项目列表 ───
    else:
        projects = st.session_state.projects
        total = len(projects)

        # 统计卡片行
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            stat_card("总项目", str(total))
        with col2:
            active = sum(1 for p in projects if p.get("stage") in ("构思", "公司注册"))
            stat_card("进行中", str(active))
        with col3:
            advanced = sum(1 for p in projects if p.get("stage") in ("产品落地", "运营推广", "融资"))
            stat_card("已推进", str(advanced))
        with col4:
            stat_card("待办提醒", str(st.session_state.unread_count))

        st.divider()

        if total == 0:
            st.info("💡 还没有创业项目，点击左侧「🚀 新建项目」开始吧！")
        else:
            for proj in projects:
                # 使用默认参数捕获闭包变量
                def _make_handlers(p=proj):
                    def on_click(proj_data):
                        st.session_state.current_project = proj_data
                        st.session_state.current_project_detail = None
                        st.session_state.page = "project_detail"
                        st.rerun()

                    def on_delete(pid):
                        delete_project(pid, st.session_state.token or "")
                        st.session_state.projects = []
                        st.rerun()

                    return on_click, on_delete

                click_handler, delete_handler = _make_handlers()
                project_card(proj, on_click=click_handler, on_delete=delete_handler)


# ═══════════════════════════════════════════
#  创业者社群页面
# ═══════════════════════════════════════════
elif st.session_state.page == "community":
    token = st.session_state.token or ""
    uid = st.session_state.user_id

    sub = st.session_state._community_subpage
    tabs = st.tabs(["📱 动态", "📝 发布", "📅 活动", "💬 私信"])

    # ─── Tab1: 动态 ───
    with tabs[0]:
        st.header("👥 创业者社群")
        topic_filter = st.segmented_control("话题", COMMUNITY_TOPICS, default="全部", key="com_topic", label_visibility="collapsed")

        if not st.session_state._community_posts:
            result = list_posts(topic_filter if topic_filter != "全部" else "", token)
            if result.get("success"):
                st.session_state._community_posts = result["data"].get("posts", [])

        posts = st.session_state._community_posts
        if topic_filter and topic_filter != "全部":
            posts = [p for p in posts if p.get("topic_tag") == topic_filter]

        if not posts:
            st.info("暂无帖子，快来发布第一条吧！")
        for p in posts:
            post_card(p, on_like=lambda pid: (toggle_like(pid, token), st.session_state.update(_community_posts=[]), st.rerun()),
                      on_comment=lambda pid: st.session_state.update(_community_focus_comment=pid),
                      on_delete=lambda pid: (delete_post(pid, token), st.session_state.update(_community_posts=[]), st.rerun()),
                      current_user_id=uid)

            if st.session_state.get("_community_focus_comment") == p["id"]:
                cresult = list_comments(p["id"], token)
                comments = cresult.get("data", {}).get("comments", []) if cresult.get("success") else []
                comment_section(p["id"], comments,
                                on_add=lambda pid, ct: (create_comment(pid, ct, token), st.session_state.update(_community_posts=[]), st.rerun()),
                                current_user_id=uid)

    # ─── Tab2: 发布 ───
    with tabs[1]:
        st.header("📝 发布帖子")
        post_create_form(on_submit=lambda ct, ti, tp: (
            create_post(ct, ti, tp, token),
            st.session_state.update(_community_posts=[]),
            st.success("🎉 发布成功！"),
            time.sleep(0.3),
            st.rerun()
        ))

    # ─── Tab3: 活动 ───
    with tabs[2]:
        st.header("📅 线下活动")
        eresult = list_events(token)
        if eresult.get("success"):
            events = eresult["data"].get("events", [])
            if not events:
                st.info("暂无活动")
            for e in events:
                event_card(e, on_register=lambda eid: (
                    register_event(eid, token), st.rerun()
                ))

    # ─── Tab4: 私信 ───
    with tabs[3]:
        st.header("💬 私信")
        if st.session_state._pending_msg_to:
            to_uid = st.session_state._pending_msg_to
            st.info(f"正在向用户 #{to_uid} 发送私信")
            with st.form("msg_form", clear_on_submit=True):
                msg_content = st.text_input("输入消息...", label_visibility="collapsed")
                if st.form_submit_button("发送"):
                    if msg_content.strip():
                        send_message(to_uid, msg_content.strip(), token)
                        st.session_state._pending_msg_to = None
                        st.rerun()
            if st.button("取消"):
                st.session_state._pending_msg_to = None
                st.rerun()
        else:
            mresult = list_messages(token)
            if mresult.get("success"):
                msgs = mresult["data"].get("messages", [])
                message_box(msgs, current_user_id=uid)

# ═══════════════════════════════════════════
#  创业小工具页面
# ═══════════════════════════════════════════
elif st.session_state.page == "tools":
    st.header("🛠 创业小工具")
    st.caption("实用工具，助力创业决策")

    tab_a, tab_b = st.tabs(["📐 测算工具", "🤖 AI 分析工具"])

    with tab_a:
        tools_list = list(TOOL_NAMES.items())
        cols = st.columns(3)
        for i, (key, name) in enumerate(tools_list):
            with cols[i % 3]:
                if st.button(name, key=f"tool_{key}", use_container_width=True,
                             type="primary" if st.session_state.get("_active_tool") == key else "secondary"):
                    st.session_state._active_tool = key
                    st.rerun()
        st.divider()
        active = st.session_state.get("_active_tool", "")
        if active and active in TOOL_FUNCTIONS:
            TOOL_FUNCTIONS[active]()
        else:
            st.info("💡 请选择一个工具开始使用")

    with tab_b:
        st.subheader("🤖 AI 分析工具")
        st.caption("点击后自动跳转 AI 对话，填入专业提示词")
        cols = st.columns(2)
        for i, item in enumerate(TOOLBOX_ITEMS):
            with cols[i % 2]:
                if st.button(f"{item['icon']} {item['label']}", key=f"ai_tool_{item['id']}",
                             use_container_width=True, type="secondary"):
                    st.session_state.preset_prompt = item["prompt"]
                    st.session_state.preset_label = item["label"]
                    st.session_state.page = "chat"
                    st.rerun()

# ═══════════════════════════════════════════
#  管理员后台页面
# ═══════════════════════════════════════════
elif st.session_state.page == "admin":
    token = st.session_state.token or ""
    admin_page = st.session_state.admin_page

    st.header("🔐 管理员后台")

    if admin_page == "dashboard":
        # ─── 仪表盘 ───
        result = admin_stats(token)
        if result.get("success"):
            data = result["data"]
            cols = st.columns(4)
            with cols[0]: stat_card("👥 用户总数", data.get("total_users", 0))
            with cols[1]: stat_card("📚 课程数", data.get("total_courses", 0))
            with cols[2]: stat_card("📝 帖子数", data.get("total_posts", 0))
            with cols[3]: stat_card("📅 活动数", data.get("total_events", 0))
            cols2 = st.columns(3)
            with cols2[0]: stat_card("📊 项目数", data.get("total_projects", 0))
            with cols2[1]: stat_card("🔔 未读通知", data.get("unread_notices", 0))
            with cols2[2]: stat_card("👑 管理员", data.get("admin_count", 1))
        else:
            st.error("获取统计数据失败")

    elif admin_page == "users":
        # ─── 用户管理 ───
        result = admin_list_users(token)
        if result.get("success"):
            users = result["data"].get("users", [])
            st.subheader(f"👥 用户列表 ({len(users)}人)")
            for u in users:
                role_badge = "🟣 管理员" if u["role"] == "admin" else "⚪ 普通用户"
                st.markdown(f"""
                    <div style="background:rgba(255,255,255,0.04);border-radius:8px;padding:12px;margin:6px 0;">
                        <strong>#{u['id']}</strong> 📱 {u['phone']} {role_badge}
                        <span style="color:rgba(255,255,255,0.3);margin-left:12px;">{u.get('created_at','')}</span>
                    </div>
                """, unsafe_allow_html=True)
        else:
            st.error("获取用户列表失败")

    elif admin_page == "courses":
        # ─── 课程管理 ───
        st.subheader("📚 课程管理")
        with st.expander("➕ 新增课程", expanded=False):
            with st.form("admin_new_course"):
                c_title = st.text_input("课程名称")
                c_desc = st.text_area("课程简介")
                c_cat = st.selectbox("分类", ["股权设计", "财税合规", "工商注册", "短视频起号", "招商加盟", "定价策略"])
                c_emoji = st.text_input("Emoji 图标", value="📚")
                c_author = st.text_input("作者")
                if st.form_submit_button("创建课程", use_container_width=True, type="primary"):
                    r = admin_create_course(token, c_title, c_desc, c_cat, c_emoji, c_author)
                    if r.get("success"):
                        st.success("✅ 课程创建成功")
                        st.rerun()
                    else:
                        st.error(r.get("msg", "创建失败"))

        # 列出现有课程
        result = list_courses("", token)
        if result.get("success"):
            for c in result["data"].get("courses", []):
                with st.expander(f"{c.get('cover_emoji','📚')} {c['title']} ({c.get('lesson_count',0)}课时)"):
                    st.caption(c.get("description", ""))
                    col1, col2, col3 = st.columns([2, 1, 1])
                    with col2:
                        if st.button("🗑 删除", key=f"del_course_{c['id']}"):
                            admin_delete_course(token, c["id"])
                            st.rerun()
                    with col3:
                        if st.button("📖 管理课时", key=f"lessons_{c['id']}"):
                            st.session_state._pending_course_id = c["id"]
                            st.session_state._pending_course_detail = None
                            st.session_state.admin_page = "lessons"
                            st.rerun()
                    with col1:
                        with st.form(f"edit_course_{c['id']}"):
                            nc_title = st.text_input("标题", value=c["title"], key=f"et_{c['id']}")
                            nc_desc = st.text_area("简介", value=c.get("description",""), key=f"ed_{c['id']}")
                            if st.form_submit_button("更新"):
                                admin_update_course(token, c["id"], title=nc_title, description=nc_desc)
                                st.rerun()

    elif admin_page == "lessons":
        # ─── 课时管理 ───
        cid = st.session_state._pending_course_id
        if cid:
            result = get_course_detail(cid, token)
            if result.get("success"):
                cd = result["data"]
                st.subheader(f"📖 {cd['title']} - 课时管理")
                if st.button("‹ 返回课程管理"):
                    st.session_state.admin_page = "courses"
                    st.rerun()
                with st.form("add_lesson"):
                    l_title = st.text_input("课时标题")
                    l_content = st.text_area("课时内容")
                    l_duration = st.text_input("时长", value="10:00")
                    if st.form_submit_button("➕ 添加课时", type="primary"):
                        admin_add_lesson(token, cid, l_title, l_content, l_duration)
                        st.rerun()
                st.divider()
                for i, lesson in enumerate(cd.get("lessons", [])):
                    st.markdown(f"""
                        <div style="background:rgba(255,255,255,0.04);border-radius:8px;padding:12px;margin:6px 0;">
                            <strong>第{i+1}课</strong> {lesson['title']}
                            <span style="color:rgba(255,255,255,0.3);margin-left:8px;">{lesson.get('duration','')}</span>
                        </div>
                    """, unsafe_allow_html=True)

    elif admin_page == "community":
        # ─── 社群管理 ───
        st.subheader("🌐 社群内容审核")
        result = list_posts("", token)
        if result.get("success"):
            posts = result["data"].get("posts", [])
            if not posts:
                st.info("暂无帖子")
            for p in posts:
                st.markdown(f"""
                    <div style="background:rgba(255,255,255,0.04);border-radius:8px;padding:12px;margin:6px 0;">
                        <strong>#{p['id']}</strong> 👤 {p.get('user_id','?')}
                        <span style="color:rgba(255,255,255,0.6);margin-left:8px;">{_escape(p.get('content','')[:100])}</span>
                        <span style="color:rgba(255,255,255,0.3);font-size:12px;margin-left:8px;">{p.get('created_at','')}</span>
                    </div>
                """, unsafe_allow_html=True)
                if st.button("🗑 删除", key=f"admin_del_post_{p['id']}"):
                    admin_delete_post(token, p["id"])
                    st.rerun()

    elif admin_page == "notifications":
        # ─── 通知管理 ───
        st.subheader("📢 发送系统通知")
        with st.form("admin_notification"):
            n_title = st.text_input("通知标题")
            n_content = st.text_area("通知内容")
            n_target = st.selectbox("发送目标", ["all", "user"])
            if st.form_submit_button("📤 发送通知", use_container_width=True, type="primary"):
                r = admin_send_notification(token, n_title, n_content, n_target)
                if r.get("success"):
                    st.success("✅ 通知已发送")
                else:
                    st.error(r.get("msg", "发送失败"))

    elif admin_page == "knowledge":
        # ─── RAG 知识库管理 ───
        st.subheader("📚 知识库管理")
        st.caption("上传创业资料到知识库，AI 对话时将自动检索相关资料作为参考")

        # 统计信息
        stats = admin_knowledge_stats(token)
        if stats.get("success"):
            d = stats["data"]
            cols = st.columns(2)
            with cols[0]: stat_card("📄 文档数", d.get("total_docs", 0))
            with cols[1]: stat_card("🧩 片段数", d.get("total_chunks", 0))

        st.divider()

        # 上传新文档
        with st.expander("➕ 上传文档到知识库", expanded=False):
            with st.form("knowledge_add_form"):
                k_title = st.text_input("文档标题")
                k_cat = st.selectbox("分类", ["通用", "股权设计", "财税合规", "工商注册", "短视频起号", "招商加盟", "定价策略"])
                k_content = st.text_area("文档内容（支持粘贴长文本）", height=200)
                if st.form_submit_button("📤 存入知识库", use_container_width=True, type="primary"):
                    import hashlib, time
                    did = hashlib.md5(k_title.encode()).hexdigest()[:12]
                    r = admin_knowledge_add(token, did, k_title, k_content, k_cat)
                    if r.get("success"):
                        st.success(f"✅ 已存入 {r['data']['chunks']} 个片段")
                        st.rerun()
                    else:
                        st.error(r.get("msg", "存入失败"))

        st.divider()

        # 搜索测试
        with st.expander("🔍 检索测试", expanded=False):
            k_query = st.text_input("输入测试关键词")
            if k_query and st.button("搜索", key="kb_search"):
                r = admin_knowledge_search(token, k_query)
                if r.get("success"):
                    results = r["data"].get("results", [])
                    if results:
                        for res in results:
                            st.markdown(f"""
                                <div style="background:rgba(255,255,255,0.04);border-radius:8px;padding:12px;margin:6px 0;">
                                    <strong>{res['title']}</strong> 
                                    <span style="color:rgba(255,255,255,0.4);font-size:12px;">相似度:{res['score']:.3f}</span>
                                    <div style="color:rgba(255,255,255,0.6);font-size:13px;margin-top:4px;">{res['content'][:200]}...</div>
                                </div>
                            """, unsafe_allow_html=True)
                    else:
                        st.info("未找到相关结果")
                else:
                    st.error(r.get("msg", "检索失败"))

        st.divider()

        # 已存入的文档列表
        st.subheader("📋 已存入的文档")
        r = admin_knowledge_list(token)
        if r.get("success"):
            docs = r["data"].get("documents", [])
            if not docs:
                st.info("知识库暂无文档，点击上方「上传文档」添加")
            for doc in docs:
                col1, col2, col3 = st.columns([3, 1, 1])
                with col1:
                    st.markdown(f"**{doc['title']}**  <span style='color:rgba(255,255,255,0.3);font-size:12px;'>{doc['category']} · {doc['chunks']}片段</span>", unsafe_allow_html=True)
                with col3:
                    if st.button("🗑 删除", key=f"del_kb_{doc['doc_id']}"):
                        admin_knowledge_delete(token, doc["doc_id"])
                        st.rerun()
        else:
            st.error("获取文档列表失败")


# ═══════════════════════════════════════════
#  知识库 & 体系课程页面
# ═══════════════════════════════════════════
elif st.session_state.page == "courses":
    token = st.session_state.token or ""

    # ─── 课时学习视图 ───
    if st.session_state._pending_lesson_view:
        lesson_view(
            st.session_state._pending_lesson_view["lesson"],
            st.session_state._pending_lesson_view.get("course_title", ""),
            on_complete=lambda lid: (
                update_lesson_progress(
                    st.session_state._pending_lesson_view["course_id"], lid, token,
                    completed=1, progress=100),
                st.session_state.update(_pending_course_detail=None,
                                         _pending_lesson_view=None),
                st.rerun()
            ),
            on_back=lambda: st.session_state.update(_pending_lesson_view=None),
        )
        st.stop()

    # ─── 课程详情 ───
    if st.session_state._pending_course_id and not st.session_state._pending_course_detail:
        result = get_course_detail(st.session_state._pending_course_id, token)
        if result.get("success"):
            st.session_state._pending_course_detail = result["data"]

    if st.session_state._pending_course_detail:
        cd = st.session_state._pending_course_detail
        course_detail_view(
            cd,
            on_back=lambda: st.session_state.update(
                _pending_course_id=None, _pending_course_detail=None),
            on_lesson_click=lambda lesson: st.session_state.update(
                _pending_lesson_view={
                    "lesson": dict(lesson),
                    "course_id": cd["id"],
                    "course_title": cd["title"],
                }),
        )
        st.stop()

    # ─── 课程列表 ───
    st.header("📚 知识库 & 体系课程")

    # 加载课程数据
    if not st.session_state._cached_courses:
        result = list_courses("", token)
        if result.get("success"):
            st.session_state._cached_courses = result["data"].get("courses", [])

    # 加载学习进度
    if st.session_state._cached_learning is None:
        lr = get_user_learning(token)
        if lr.get("success"):
            st.session_state._cached_learning = lr["data"]

    # 学习进度概览
    if st.session_state._cached_learning:
        with st.expander("📖 我的学习进度", expanded=False):
            user_learning_section(
                st.session_state._cached_learning,
                on_course_click=lambda c: st.session_state.update(
                    _pending_course_id=c["id"], _pending_course_detail=None),
            )

    st.divider()

    # 分类 Tab 栏
    categories = ["全部"] + COURSE_CATEGORIES
    selected_cat = st.segmented_control(
        "课程分类", categories, default="全部",
        key="course_cat", label_visibility="collapsed",
    )

    courses = st.session_state._cached_courses
    if selected_cat and selected_cat != "全部":
        courses = [c for c in courses if c.get("category") == selected_cat]

    if not courses:
        st.info("暂无课程")
    else:
        cols = st.columns(2)
        for i, course in enumerate(courses):
            with cols[i % 2]:
                course_card(
                    course,
                    on_click=lambda c: st.session_state.update(
                        _pending_course_id=c["id"], _pending_course_detail=None),
                )

# ═══════════════════════════════════════════
#  项目详情页面
# ═══════════════════════════════════════════
elif st.session_state.page == "project_detail":
    pid = st.session_state.current_project["id"] if st.session_state.current_project else None

    # 处理待办操作
    if st.session_state._pending_save:
        s = st.session_state._pending_save
        update_project_detail(s["project_id"], st.session_state.token or "", **s["data"])
        st.session_state._pending_save = None
        st.session_state.current_project_detail = None
        st.rerun()

    if st.session_state._pending_milestone:
        m = st.session_state._pending_milestone
        create_milestone(m["project_id"], st.session_state.token or "", m["title"], m["desc"], m["due"])
        st.session_state._pending_milestone = None
        st.session_state.current_project_detail = None
        st.rerun()

    if st.session_state._pending_milestone_status:
        ms = st.session_state._pending_milestone_status
        update_milestone(pid, ms["id"], st.session_state.token or "", status=ms["status"])
        st.session_state._pending_milestone_status = None
        st.session_state.current_project_detail = None
        st.rerun()

    if st.session_state._pending_milestone_delete:
        md = st.session_state._pending_milestone_delete
        delete_milestone(pid, md["id"], st.session_state.token or "")
        st.session_state._pending_milestone_delete = None
        st.session_state.current_project_detail = None
        st.rerun()

    if st.session_state._pending_financial:
        f = st.session_state._pending_financial
        add_financial(f["project_id"], st.session_state.token or "", f["period"], f["revenue"], f["cost"], f["profit"])
        st.session_state._pending_financial = None
        st.session_state.current_project_detail = None
        st.rerun()

    if st.session_state._pending_financial_delete:
        fd = st.session_state._pending_financial_delete
        delete_financial(pid, fd["id"], st.session_state.token or "")
        st.session_state._pending_financial_delete = None
        st.session_state.current_project_detail = None
        st.rerun()

    if st.session_state._pending_upload:
        u = st.session_state._pending_upload
        upload_attachment(u["project_id"], st.session_state.token or "", u["file"], u["category"])
        st.session_state._pending_upload = None
        st.session_state.current_project_detail = None
        st.rerun()

    if st.session_state._pending_attachment_delete:
        ad = st.session_state._pending_attachment_delete
        delete_attachment(pid, ad["id"], st.session_state.token or "")
        st.session_state._pending_attachment_delete = None
        st.session_state.current_project_detail = None
        st.rerun()

    if st.session_state._pending_export:
        result = export_project(st.session_state._pending_export, st.session_state.token or "")
        st.session_state._pending_export = None
        if result.get("success"):
            import json
            data_str = json.dumps(result["data"], ensure_ascii=False, indent=2)
            st.download_button(
                "📥 点击下载 JSON",
                data=data_str,
                file_name=f"project_{pid}_export.json",
                mime="application/json",
            )
        else:
            st.error("导出失败")
        st.rerun()

    # ─── 任务打卡操作处理 ───
    if st.session_state._pending_task_generate:
        generate_tasks(st.session_state._pending_task_generate, st.session_state.token or "")
        st.session_state._pending_task_generate = None
        st.session_state.current_project_detail = None
        st.rerun()

    if st.session_state._pending_task_status:
        ts = st.session_state._pending_task_status
        update_task(ts["project_id"], ts["id"], st.session_state.token or "", status=ts["status"])
        st.session_state._pending_task_status = None
        st.session_state.current_project_detail = None
        st.rerun()

    if st.session_state._pending_task_checkin_submit:
        tcs = st.session_state._pending_task_checkin_submit
        submit_checkin(tcs["task_id"], st.session_state.token or "",
                       content=tcs.get("content", ""), files=tcs.get("files", []))
        st.session_state._pending_task_checkin_submit = None
        st.session_state.current_project_detail = None
        st.rerun()

    if st.session_state._pending_task_extend_submit:
        tes = st.session_state._pending_task_extend_submit
        request_extension(tes["task_id"], st.session_state.token or "",
                          tes["reason"], tes.get("new_deadline", ""))
        st.session_state._pending_task_extend_submit = None
        st.session_state.current_project_detail = None
        st.rerun()

    if st.session_state._pending_task_history:
        hid = st.session_state._pending_task_history
        result = task_history(hid, st.session_state.token or "")
        if result.get("success"):
            st.session_state._pending_task_history_data = result["data"]
        st.rerun()

    # 加载详情数据
    if st.session_state.current_project_detail is None and pid:
        result = get_project_detail(pid, st.session_state.token or "")
        if result.get("success"):
            detail_data = result["data"]
            # 同时加载任务数据
            task_result = list_tasks(pid, st.session_state.token or "")
            if task_result.get("success"):
                detail_data["tasks_data"] = task_result["data"]
            st.session_state.current_project_detail = detail_data

    # ─── 显示任务打卡表单 ───
    if st.session_state._pending_task_checkin:
        tc = st.session_state._pending_task_checkin
        checkin_form(
            on_submit=lambda content, files: (
                st.session_state.update(_pending_task_checkin_submit={
                    "task_id": tc["task_id"], "content": content, "files": files}),
                st.session_state.update(_pending_task_checkin=None),
            ),
            on_cancel=lambda: st.session_state.update(_pending_task_checkin=None),
        )
        st.stop()

    # ─── 显示延期申请表单 ───
    if st.session_state._pending_task_extend:
        te = st.session_state._pending_task_extend
        extension_form(
            on_submit=lambda reason, deadline: (
                st.session_state.update(_pending_task_extend_submit={
                    "task_id": te["task_id"], "reason": reason, "new_deadline": deadline}),
                st.session_state.update(_pending_task_extend=None),
            ),
            on_cancel=lambda: st.session_state.update(_pending_task_extend=None),
        )
        st.stop()

    # ─── 显示任务历史 ───
    if st.session_state._pending_task_history_data:
        task_history_view(
            st.session_state._pending_task_history,
            st.session_state._pending_task_history_data,
            on_back=lambda: (
                st.session_state.update(
                    _pending_task_history=None, _pending_task_history_data=None),
                st.rerun()
            ),
        )
        st.stop()

    if st.session_state.current_project_detail:
        project_detail_page(
            st.session_state.current_project_detail,
            on_back=lambda: (
                setattr(st.session_state, "page", "dashboard"),
                setattr(st.session_state, "current_project", None),
                setattr(st.session_state, "current_project_detail", None),
                st.rerun()
            ),
            on_refresh=lambda: (
                setattr(st.session_state, "current_project_detail", None),
                st.rerun()
            ),
        )
    else:
        st.info("加载中...")

# ═══════════════════════════════════════════
#  AI 对话页面
# ═══════════════════════════════════════════
elif st.session_state.page == "chat":
    # 在已有全局 sidebar 中追加聊天专属内容
    with st.sidebar:
        st.title("💬 AI 对话")

        # AI 角色选择
        st.subheader("🎯 AI 角色")
        role_options = {
            "general": "🧑‍🏫 创业导师",
            "market": "📊 市场专家",
            "finance": "💰 财务顾问",
            "legal": "⚖️ 法律顾问",
            "tech": "💻 技术顾问",
        }
        selected_role = st.selectbox(
            "选择顾问角色",
            options=list(role_options.keys()),
            format_func=lambda x: role_options[x],
            key="role_selector",
            label_visibility="collapsed",
        )
        if selected_role != st.session_state.ai_role:
            st.session_state.ai_role = selected_role
            st.rerun()

        # ─── 自定义指令（用户可编辑区域） ───
        with st.expander("📝 自定义指令", expanded=False):
            st.caption("在此写下你希望 AI 遵循的额外要求或背景信息")
            custom_inst = st.text_area(
                "自定义指令",
                value=st.session_state.get("custom_instruction", ""),
                placeholder="例如：请用简短精炼的语言回答，不超过200字...",
                key="custom_instruction_input",
                label_visibility="collapsed",
                height=100,
            )
            if custom_inst != st.session_state.get("custom_instruction", ""):
                st.session_state.custom_instruction = custom_inst

        st.divider()

        # 加载会话列表
        if not st.session_state.sessions_loaded:
            result = list_sessions(st.session_state.token or "")
            if result.get("success"):
                st.session_state.sessions_list = result["data"].get("sessions", [])
            st.session_state.sessions_loaded = True

        # 新对话按钮
        if st.button("🆕 新对话", use_container_width=True):
            result = create_session(st.session_state.token or "", "新对话")
            if result.get("success"):
                sid = result["data"].get("id")
                st.session_state.current_session_id = sid
                st.session_state.current_session = "新对话"
                st.session_state.messages = []
                st.session_state.sessions_loaded = False
                st.rerun()

        st.divider()

        # 会话历史
        st.subheader("📋 会话历史")
        if not st.session_state.sessions_list:
            st.caption("暂无会话记录")
        for s in st.session_state.sessions_list:
            sid = s["id"]
            title = s.get("title", "新对话")
            is_active = sid == st.session_state.current_session_id
            if st.button(
                f"{'📌' if is_active else '💬'} {title}",
                key=f"session_{sid}", use_container_width=True,
                type="primary" if is_active else "secondary",
            ):
                st.session_state.current_session_id = sid
                st.session_state.current_session = title
                # 加载该会话的历史消息
                msg_result = list_session_messages(sid, st.session_state.token or "")
                if msg_result.get("success"):
                    st.session_state.messages = msg_result["data"].get("messages", [])
                st.rerun()

        st.divider()

        # 创业工具箱
        toolbox_section()

    # 主区域标题
    st.header(f"💬 {st.session_state.current_session}")

    # 对话历史显示
    if not st.session_state.messages:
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
            message_bubble(msg["role"], msg["content"], msg.get("thinking_chain") if msg["role"] == "assistant" else None)
    else:
        for msg in st.session_state.messages:
            message_bubble(msg["role"], msg["content"], msg.get("thinking_chain") if msg["role"] == "assistant" else None)

    # ─── 公共：发送消息并处理回复 ───
    def _save_msg(role, content, tc=None):
        """保存消息到后端"""
        st.session_state.messages.append({"role": role, "content": content, "thinking_chain": tc or []})
        sid = st.session_state.current_session_id
        if sid:
            import json
            save_session_message(sid, role, content, json.dumps(tc or [], ensure_ascii=False), st.session_state.token or "")

    def _send_message(user_text, loading_text="正在思考并生成回答..."):
        _save_msg("user", user_text)
        with st.spinner():
            loading_ph = st.empty()
            with loading_ph.container():
                loading_indicator(loading_text)
            api_result = call_agent_api(user_text, role=st.session_state.ai_role, token=st.session_state.token or "", custom_instruction=st.session_state.get("custom_instruction", ""))
            loading_ph.empty()
            if "error" in api_result:
                st.error(api_result["error"])
                _save_msg("assistant", api_result["error"], [])
            else:
                reply = api_result["reply"]
                tc = api_result["thinking_chain"]
                _save_msg("assistant", reply, tc)

    # ─── 处理重新生成 ───
    if st.session_state.get("_regenerate_query"):
        query = st.session_state._regenerate_query
        st.session_state._regenerate_query = None
        _send_message(query)
        st.rerun()

    # ─── 处理快捷指令预设提示词 ───
    if st.session_state.preset_prompt:
        user_input = st.session_state.preset_prompt
        label = st.session_state.preset_label
        st.session_state.preset_prompt = None
        st.session_state.preset_label = None
        _send_message(user_input, f"🔍 正在生成{label}...")
        st.rerun()

    # 底部输入框
    st.divider()
    with st.form("message_form", clear_on_submit=True):
        user_input = st.text_input("请输入您的问题...", key="user_input")
        submitted = st.form_submit_button("发送")

    if submitted and user_input:
        _send_message(user_input)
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