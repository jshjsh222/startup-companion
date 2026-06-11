import json
from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional
from utils.response import success_response, error_response
from utils.logger import get_logger
from database import get_db
from routers.auth import verify_token

router = APIRouter()
logger = get_logger(__name__)


def _validate(token: str) -> int | None:
    if not token:
        return None
    return verify_token(token)


# ─── 预设课程数据 ───

SEED_COURSES = [
    {
        "title": "股权架构设计与期权激励",
        "description": "从0到1搭建合理的股权架构，掌握期权激励的核心方法论",
        "category": "股权设计", "cover_emoji": "🏛", "price": 199, "author": "张律师",
        "lessons": [
            ("股权分配的核心原则", "了解创始人、合伙人、员工之间的股权分配比例", "15:00", 1),
            ("期权池设计与动态调整", "期权池的大小、来源、授予节奏与行权机制", "20:00", 0),
            ("股权融资中的对赌条款", "对赌协议的类型、风险与谈判策略", "18:00", 0),
            ("公司章程的关键条款", "如何通过章程保护创始人控制权", "12:00", 0),
        ]
    },
    {
        "title": "创业公司财税合规全攻略",
        "description": "从小规模纳税人到上市公司的财税合规路径",
        "category": "财税合规", "cover_emoji": "📊", "price": 299, "author": "王会计",
        "lessons": [
            ("公司注册与税务登记", "不同企业类型的税种差异及申报流程", "14:00", 1),
            ("增值税与所得税实务", "一般纳税人与小规模纳税人的选择策略", "22:00", 0),
            ("研发费用加计扣除", "如何合法合规享受税收优惠政策", "16:00", 0),
            ("财务报表分析入门", "读懂三大报表，掌握公司健康状况", "20:00", 0),
        ]
    },
    {
        "title": "工商注册与资质办理指南",
        "description": "公司注册、变更、注销全流程实操指南",
        "category": "工商注册", "cover_emoji": "📄", "price": 99, "author": "李顾问",
        "lessons": [
            ("公司类型选择与名称核准", "有限公司、股份公司、个体户的区别与选择", "10:00", 1),
            ("注册地址与经营范围", "虚拟地址、孵化器入驻、经营范围规范", "12:00", 0),
            ("特殊行业资质办理", "食品经营、ICP、医疗器械等资质申请", "18:00", 0),
        ]
    },
    {
        "title": "短视频起号与流量变现",
        "description": "从账号定位到百万粉丝的短视频运营全攻略",
        "category": "短视频起号", "cover_emoji": "🎬", "price": 399, "author": "抖音实战派",
        "lessons": [
            ("账号定位与人设打造", "找到你的差异化定位，打造个人IP", "16:00", 1),
            ("爆款内容创作公式", "脚本结构、拍摄技巧、剪辑节奏", "25:00", 0),
            ("投流策略与ROI优化", "DOU+、千川投放的策略与数据分析", "20:00", 0),
            ("直播带货从0到1", "直播间搭建、话术设计、选品策略", "30:00", 0),
        ]
    },
    {
        "title": "招商加盟体系搭建",
        "description": "打造可复制的加盟模型，实现规模化扩张",
        "category": "招商加盟", "cover_emoji": "🤝", "price": 499, "author": "陈总",
        "lessons": [
            ("加盟模式设计与单店模型", "直营、加盟、合伙等模式的选择与设计", "20:00", 1),
            ("加盟手册与培训体系", "标准化运营手册的撰写与培训系统搭建", "18:00", 0),
            ("招商渠道与话术", "线上招商会、线下说明会的流程与转化技巧", "22:00", 0),
        ]
    },
    {
        "title": "定价策略与利润最大化",
        "description": "基于价值定价、竞品定价的实战方法论",
        "category": "定价策略", "cover_emoji": "💰", "price": 199, "author": "刘营销",
        "lessons": [
            ("定价的底层逻辑", "成本导向、价值导向、竞争导向定价法", "14:00", 1),
            ("产品矩阵与价格锚点", "引流品、利润品、形象品的定价策略", "16:00", 0),
            ("促销定价与心理定价", "满减、折扣、限时优惠的心理战术", "12:00", 0),
        ]
    },
]


def seed_courses():
    """初始化时写入预设课程数据"""
    try:
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM courses")
            if cursor.fetchone()[0] > 0:
                return
            for i, c in enumerate(SEED_COURSES):
                lessons = c.pop("lessons")
                cursor.execute(
                    "INSERT INTO courses (title, description, category, cover_emoji, price, author, sort_order) "
                    "VALUES (?, ?, ?, ?, ?, ?, ?)",
                    (c["title"], c["description"], c["category"], c["cover_emoji"], c["price"], c["author"], i))
                course_id = cursor.lastrowid
                for j, (title, content, duration, is_free) in enumerate(lessons):
                    cursor.execute(
                        "INSERT INTO course_lessons (course_id, title, content, duration, is_free, sort_order) "
                        "VALUES (?, ?, ?, ?, ?, ?)",
                        (course_id, title, content, duration, is_free, j))
            conn.commit()
            logger.info("预设课程数据初始化完成: %d 门课程", len(SEED_COURSES))
    except Exception as e:
        logger.error("初始化课程数据失败: %s", str(e))


# ─── API ───

@router.get("/courses/categories")
async def get_categories():
    """获取课程分类列表"""
    try:
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT DISTINCT category FROM courses ORDER BY sort_order")
            categories = [r["category"] for r in cursor.fetchall()]
        return success_response({"categories": categories})
    except Exception as e:
        logger.error("获取分类失败: %s", str(e))
        return error_response(2001, "获取失败")


@router.get("/courses")
async def list_courses(category: str = "", token: str = ""):
    """获取课程列表（按分类筛选）"""
    uid = _validate(token)

    try:
        with get_db() as conn:
            cursor = conn.cursor()
            if category:
                cursor.execute(
                    "SELECT id, title, description, category, cover_emoji, price, author, sort_order, created_at "
                    "FROM courses WHERE category = ? ORDER BY sort_order", (category,))
            else:
                cursor.execute(
                    "SELECT id, title, description, category, cover_emoji, price, author, sort_order, created_at "
                    "FROM courses ORDER BY sort_order")
            rows = cursor.fetchall()

        courses = []
        for r in rows:
            course = dict(r)
            # 统计课时数
            with get_db() as conn2:
                c2 = conn2.cursor()
                c2.execute("SELECT COUNT(*) FROM course_lessons WHERE course_id = ?", (r["id"],))
                course["lesson_count"] = c2.fetchone()[0]
                c2.execute("SELECT COUNT(*) FROM course_lessons WHERE course_id = ? AND is_free = 1", (r["id"],))
                course["free_count"] = c2.fetchone()[0]

            # 用户是否已购买
            if uid:
                with get_db() as conn3:
                    c3 = conn3.cursor()
                    c3.execute("SELECT id FROM user_courses WHERE user_id = ? AND course_id = ?",
                               (uid, r["id"]))
                    course["purchased"] = c3.fetchone() is not None
            else:
                course["purchased"] = False

            courses.append(course)

        return success_response({"courses": courses})
    except Exception as e:
        logger.error("获取课程列表失败: %s", str(e))
        return error_response(2001, "获取失败")


@router.get("/courses/{course_id}")
async def get_course_detail(course_id: int, token: str = ""):
    """获取课程详情（含课时列表）"""
    uid = _validate(token)

    try:
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id, title, description, category, cover_emoji, price, author, sort_order, created_at "
                "FROM courses WHERE id = ?", (course_id,))
            course = cursor.fetchone()
            if not course:
                return error_response(1002, "课程不存在")

            cursor.execute(
                "SELECT id, title, content, duration, is_free, sort_order FROM course_lessons "
                "WHERE course_id = ? ORDER BY sort_order", (course_id,))
            lessons = [dict(r) for r in cursor.fetchall()]

        result = dict(course)

        # 用户购买状态和学习进度
        purchased = False
        if uid:
            with get_db() as conn2:
                c2 = conn2.cursor()
                c2.execute("SELECT id FROM user_courses WHERE user_id = ? AND course_id = ?",
                           (uid, course_id))
                purchased = c2.fetchone() is not None

                # 获取每节课的学习进度
                for lesson in lessons:
                    c2.execute(
                        "SELECT completed, progress FROM user_lesson_progress WHERE user_id = ? AND lesson_id = ?",
                        (uid, lesson["id"]))
                    prog = c2.fetchone()
                    lesson["completed"] = bool(prog["completed"]) if prog else False
                    lesson["progress"] = prog["progress"] if prog else 0.0

        result["purchased"] = purchased
        result["lessons"] = lessons
        result["lesson_count"] = len(lessons)
        result["free_count"] = sum(1 for l in lessons if l["is_free"])

        # 计算总进度
        if uid and lessons:
            completed = sum(1 for l in lessons if l.get("completed"))
            result["progress"] = round(completed / len(lessons) * 100, 1)
        else:
            result["progress"] = 0

        return success_response(result)
    except Exception as e:
        logger.error("获取课程详情失败: %s", str(e))
        return error_response(2001, "获取失败")


@router.post("/courses/{course_id}/purchase")
async def purchase_course(course_id: int, token: str = ""):
    """购买课程（解锁全部课时）"""
    uid = _validate(token)
    if uid is None:
        return error_response(1003, "未登录")

    try:
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id, price FROM courses WHERE id = ?", (course_id,))
            course = cursor.fetchone()
            if not course:
                return error_response(1002, "课程不存在")

            cursor.execute("SELECT id FROM user_courses WHERE user_id = ? AND course_id = ?",
                           (uid, course_id))
            if cursor.fetchone():
                return success_response({"message": "已购买，无需重复购买"})

            cursor.execute(
                "INSERT INTO user_courses (user_id, course_id) VALUES (?, ?)",
                (uid, course_id))
            conn.commit()

        logger.info("用户 %s 购买了课程 %s", uid, course_id)
        return success_response({"message": "购买成功"})
    except Exception as e:
        logger.error("购买课程失败: %s", str(e))
        return error_response(2001, "购买失败")


@router.post("/courses/{course_id}/lessons/{lesson_id}/progress")
async def update_lesson_progress(course_id: int, lesson_id: int, token: str = "",
                                  completed: int = 0, progress: float = 0.0):
    """更新课时学习进度"""
    uid = _validate(token)
    if uid is None:
        return error_response(1003, "未登录")

    try:
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO user_lesson_progress (user_id, lesson_id, completed, progress) VALUES (?, ?, ?, ?) "
                "ON CONFLICT(user_id, lesson_id) DO UPDATE SET completed = ?, progress = ?, last_watched_at = CURRENT_TIMESTAMP",
                (uid, lesson_id, completed, progress, completed, progress))
            conn.commit()
        return success_response({"message": "进度已更新"})
    except Exception as e:
        logger.error("更新进度失败: %s", str(e))
        return error_response(2001, "更新失败")


@router.get("/user/learning")
async def get_user_learning(token: str = ""):
    """获取用户学习进度总览"""
    uid = _validate(token)
    if uid is None:
        return error_response(1003, "未登录")

    try:
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT c.id, c.title, c.cover_emoji, c.category, c.author,
                       uc.purchased_at,
                       COUNT(cl.id) as total_lessons,
                       COALESCE(SUM(ulp.completed), 0) as completed_lessons
                FROM user_courses uc
                JOIN courses c ON c.id = uc.course_id
                LEFT JOIN course_lessons cl ON cl.course_id = c.id
                LEFT JOIN user_lesson_progress ulp ON ulp.lesson_id = cl.id AND ulp.user_id = ?
                GROUP BY c.id
                ORDER BY uc.purchased_at DESC
            """, (uid,))
            rows = cursor.fetchall()

        courses = []
        for r in rows:
            total = r["total_lessons"] or 1
            courses.append({
                "id": r["id"],
                "title": r["title"],
                "cover_emoji": r["cover_emoji"],
                "category": r["category"],
                "author": r["author"],
                "purchased_at": r["purchased_at"],
                "total_lessons": total,
                "completed_lessons": r["completed_lessons"],
                "progress": round(r["completed_lessons"] / total * 100, 1),
            })

        return success_response({"courses": courses})
    except Exception as e:
        logger.error("获取学习进度失败: %s", str(e))
        return error_response(2001, "获取失败")
