# 创业陪跑 Agent - 项目宪法

## 一、技术栈
- 前端：Streamlit (Python) + 自定义 CSS，设计风格 AI 科技风
- 后端：Python FastAPI（骨架阶段）
- 数据库：SQLite (开发阶段) → 预留 MySQL 迁移接口
- 向量库：Chroma
- 大模型：DeepSeek (chat) + 通义千问 (embedding)
- 部署：Streamlit Cloud + GitHub

## 二、前端规则 (Streamlit)
1. 设计 Token（theme.py 统一定义）：
   - 背景色 #0B0F19，卡片背景半透明 rgba(255,255,255,0.05)
   - 主渐变 #7C3AED -> #A78BFA，成功色 #10B981，警告色 #F59E0B，错误色 #EF4444
   - 圆角 12px，字体 Inter，字号 14px/16px/20px/24px
2. 组件复用：
   - 所有可复用 UI 片段必须放入 `components.py` 并写成函数
   - 消息气泡、思考链步骤、加载指示器、空状态提示等必须复用
3. 移动端适配：
   - 使用 st.columns 实现响应式，宽度 < 768px 时自动隐藏侧边栏
4. 交互状态：
   - 每个可能等待的操作必须有 loading 状态
   - 每个可能失败的操作必须有 try/except 并通过 st.error 显示友好提示
   - 表单提交前必须做前端验证（输入非空、格式等）
5. PWA 支持：注入 manifest.json 和苹果 meta 标签

## 三、后端规则 (FastAPI)
1. 统一响应格式：{code: int, msg: str, data: Any}，code=0 成功
2. 错误码编号：1001 参数错误、1002 资源不存在、1003 权限不足、2001 模型调用失败
3. 数据校验：所有接口入参使用 Pydantic 模型校验类型、长度、格式
4. 权限：JWT Token 校验，中间件实现
5. 日志：使用 logging，记录到文件和控制台，关键操作必须记录
6. 目录结构：backend/ 内分 routers/、middleware/、utils/，分层清晰

## 四、数据库规则
- 使用 SQLite，所有查询参数化防注入
- 表：users, sessions, messages, knowledge_docs
- 核心操作必须使用事务

## 五、安全规则
- 密钥：从 .env 文件读取，config.py 统一加载，不硬编码
- 密码：sha256 加盐存储
- 前端不输出真实 Key，生产环境禁用 debug 日志

## 六、代码风格
- 函数命名：动词_名词
- 类命名：大驼峰
- 常量：全大写下划线
- 所有函数必须有 docstring