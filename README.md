<div align="center">

# 🚀 创业陪跑 Agent

**你的 AI 创业智能助手 — 市场分析 · 商业模式 · 融资策略 · 法律咨询**

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688?logo=fastapi&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.40+-FF4B4B?logo=streamlit&logoColor=white)
![DeepSeek](https://img.shields.io/badge/LLM-DeepSeek-4F46E5?logo=deepseek&logoColor=white)
![SQLite](https://img.shields.io/badge/Database-SQLite-003B57?logo=sqlite&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)

</div>

---

## 📋 项目简介

**创业陪跑 Agent** 是一个面向创业者的全栈 AI 咨询平台。它结合了前沿的大语言模型（DeepSeek）与精心设计的交互界面，为创业者提供**市场分析、商业模式设计、融资策略、法律风险排查**等一站式智能咨询服务。

> 💡 **核心理念**：让每一位创业者都拥有一个 7×24 小时在线的专属创业顾问。

---

## ✨ 功能特性

| 特性 | 说明 |
|------|------|
| 🤖 **AI 智能对话** | 基于 DeepSeek 大模型，专业创业顾问角色 |
| 💬 **思考链可视化** | AI 的推理过程分步展示，结果更可信 |
| 📚 **知识库集成** | 对接专业知识库，回答有据可依 |
| 🗂 **会话管理** | 多会话历史，随时回溯之前的咨询记录 |
| 📱 **移动端适配** | 响应式布局，手机端自动隐藏侧边栏 |
| 🎨 **AI 科技风 UI** | 深色主题 + 渐变主色 + 毛玻璃卡片设计 |
| 📊 **统计数据面板** | 实时展示搜索、爬虫、画布使用次数 |
| 🔒 **PWA 支持** | 可添加到手机桌面，类原生应用体验 |

---

## 🏗 技术架构

```
┌─────────────────────────────────────────────────────────┐
│                    Frontend (Streamlit)                   │
│  app.py · components.py · theme.py · config.py           │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐ │
│  │ 消息气泡  │  │ 思考链   │  │ 加载指示器│  │ 统计卡片  │ │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘ │
└──────────────────────┬──────────────────────────────────┘
                       │ HTTP (requests)
┌──────────────────────▼──────────────────────────────────┐
│                   Backend (FastAPI)                       │
│  ┌────────────────────────────────────────────────────┐  │
│  │  main.py · config.py · database.py                  │  │
│  │  ┌──────────┐  ┌──────────┐  ┌──────────────────┐  │  │
│  │  │ routers/ │  │middleware│  │     utils/       │  │  │
│  │  │ agent    │  │ error    │  │ response · logger │  │  │
│  │  │ auth     │  │ handler  │  │                   │  │  │
│  │  │ health   │  │          │  │                   │  │  │
│  │  └──────────┘  └──────────┘  └──────────────────┘  │  │
│  └────────────────────────────────────────────────────┘  │
└──────────────┬──────────────────────────┬────────────────┘
               │                          │
        ┌──────▼──────┐           ┌───────▼───────┐
        │  DeepSeek   │           │    SQLite     │
        │  LLM API    │           │   Database    │
        └─────────────┘           └───────────────┘
```

### 技术栈

| 层级 | 技术 | 用途 |
|------|------|------|
| 🎨 **前端** | Python Streamlit | 交互式 Web UI |
| ⚙️ **后端** | Python FastAPI | RESTful API 服务 |
| 🧠 **大模型** | DeepSeek Chat | AI 对话与推理 |
| 🗄 **数据库** | SQLite → MySQL | 数据持久化（预留迁移） |
| 🔍 **向量库** | Chroma | 知识库语义检索（预留） |
| 🔤 **向量模型** | 通义千问 Embedding | 文本向量化（预留） |

---

## 🚀 快速开始

### 前置要求

- Python >= 3.10
- 有效的 DeepSeek API Key

### 1️⃣ 克隆项目

```bash
git clone https://github.com/<your-username>/startup-companion.git
cd startup-companion
```

### 2️⃣ 配置环境变量

```bash
cp backend/.env.example backend/.env
```

编辑 `backend/.env`，填入你的 DeepSeek API Key：

```env
DEEPSEEK_API_KEY=sk-your_key_here
DATABASE_PATH=../data.db
LOG_LEVEL=INFO
```

### 3️⃣ 启动后端

```bash
cd backend
python -m venv venv
source venv/bin/activate    # Windows: venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

后端默认运行在 **http://localhost:8000** ✅

### 4️⃣ 启动前端（新开终端）

```bash
# 在项目根目录
python -m venv venv
source venv/bin/activate    # Windows: venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

前端默认运行在 **http://localhost:8501** 🎉

---

## 🔌 API 文档

后端启动后，自动生成交互式 API 文档：

| 文档类型 | 地址 |
|---------|------|
| Swagger UI | http://localhost:8000/docs |
| ReDoc | http://localhost:8000/redoc |

### 核心接口

| 方法 | 路径 | 说明 | 状态 |
|------|------|------|------|
| `GET` | `/api/health` | 健康检查 | ✅ |
| `POST` | `/api/chat` | AI 对话 | ✅ |
| `POST` | `/api/login` | 用户登录 | ⚠️ 模拟实现 |
| `POST` | `/api/register` | 用户注册 | ⚠️ 模拟实现 |

#### 示例：AI 对话

```bash
curl -X POST "http://localhost:8000/api/chat" \
  -H "Content-Type: application/json" \
  -d '{"message": "我想在成都开一家宠物咖啡馆", "session_id": "demo"}'
```

**成功响应**：
```json
{
  "code": 0,
  "msg": "success",
  "data": {
    "reply": "根据您的需求，建议您首先进行市场调研...",
    "thinking_chain": [
      {"step": "思考", "content": "正在分析用户问题"},
      {"step": "分析", "content": "收集相关信息"},
      {"step": "总结", "content": "形成专业建议"}
    ]
  }
}
```

---

## 📁 项目结构

```
startup-companion/
├── app.py                     # 前端入口（Streamlit）
├── components.py              # 前端可复用 UI 组件
├── theme.py                   # 设计 Token（颜色、字体、圆角）
├── config.py                  # 前端配置
├── database.py                # 数据库操作（前端侧）
├── requirements.txt           # 前端依赖
├── CONSTITUTION.md            # 项目宪法（开发规范）
├── ARCHITECTURE_AUDIT_REPORT.md  # 架构验收报告
├── .gitignore
├── .env.example               # 环境变量模板
├── backend/
│   ├── main.py                # 后端入口（FastAPI）
│   ├── config.py              # 后端配置（环境变量加载）
│   ├── database.py            # 数据库初始化与连接管理
│   ├── frontend_api.py        # 前端→后端 API 调用封装
│   ├── requirements.txt       # 后端依赖
│   ├── run.sh                 # 启动脚本
│   ├── routers/
│   │   ├── agent.py           # AI 对话接口
│   │   ├── auth.py            # 认证接口
│   │   └── health.py          # 健康检查接口
│   ├── middleware/
│   │   └── error_handler.py   # 全局异常处理中间件
│   └── utils/
│       ├── response.py        # 统一响应格式
│       └── logger.py          # 日志配置
└── README.md                  # 本文件
```

---

## 🧪 测试

### 健康检查

```bash
curl http://localhost:8000/api/health
# 预期: {"code": 0, "msg": "success", "data": {"status": "running"}}
```

### 全链路测试

前端页面加载后，在输入框输入任意创业相关问题，观察：
1. ✅ 加载指示器正常显示
2. ✅ 后端收到请求并调用 DeepSeek
3. ✅ 思考链逐步展示
4. ✅ 最终回答正确显示

---

## 📐 开发规范

本项目的所有代码规范定义在 [`CONSTITUTION.md`](CONSTITUTION.md) 中，包括：

- **代码风格**：函数 `动词_名词`、类 `大驼峰`、常量 `全大写`、所有函数必须写 docstring
- **响应格式**：统一的 `{code, msg, data}` 结构
- **错误码**：`1001` 参数错误 · `1002` 资源不存在 · `1003` 权限不足 · `2001` 模型调用失败
- **安全**：密钥从 `.env` 读取、密码加盐哈希、参数化查询防注入
- **日志**：文件+控制台双输出，关键操作必须记录

---

## 🤝 贡献指南

1. Fork 本仓库
2. 创建特性分支：`git checkout -b feat/your-feature`
3. 提交更改：`git commit -m "feat: add your feature"`
4. 推送分支：`git push origin feat/your-feature`
5. 发起 Pull Request

> 提交前请确保遵守 `CONSTITUTION.md` 中的规范。

---

## 📄 License

[MIT](LICENSE)

---

<div align="center">
  <sub>Built with ❤️ for every entrepreneur</sub>
</div>
