# 智能软件工厂 🚀

基于多 Agent 的 AI 自动化软件开发系统，一句话需求即可生成完整项目代码。

## ✨ 核心功能

- 🤖 **多角色协作**: 产品经理、架构师、工程师、项目经理 AI 团队
- 📝 **需求转换**: 一句话需求自动转换为用户故事、架构设计、API 文档
- 💻 **代码生成**: 自动生成项目框架、核心代码、测试用例
- 📊 **实时监控**: WebSocket 实时展示 AI 团队工作进度
- 🎨 **现代界面**: React + Ant Design 构建的精美 UI
- 🔧 **多技术栈**: 支持 Python、Node.js、Go、Java 等
- 🤝 **智能会议系统**: 按项目阶段自动召开检查点会议
- 💾 **缓存优化**: 智能缓存减少 token 消耗
- 🔄 **项目恢复**: 支持项目中断后恢复执行

## 🏗️ 系统架构

```
┌─────────────────────────────────────────────────────────┐
│                     前端 UI (React)                     │
│              Ant Design + Monaco Editor                 │
└─────────────────────┬───────────────────────────────────┘
                      │ WebSocket
                      ▼
┌─────────────────────────────────────────────────────────┐
│                   API 层 (FastAPI)                      │
│          RESTful API + WebSocket + CORS                 │
└─────────────────────┬───────────────────────────────────┘
                      │
        ┌─────────────┴─────────────┐
        ▼                           ▼
┌──────────────┐          ┌──────────────────┐
│  Agent 层    │          │   会议系统       │
│  - PM        │          │   - 检查点会议   │
│  - Architect │          │   - 缓存机制     │
│  - Engineer  │          │   - 补开机制     │
│  - QA        │          └──────────────────┘
└──────┬───────┘
       │
       ▼
┌──────────────────┐
│    基础设施      │
│  - 数据库        │
│  - 缓存(Redis)   │
│  - 日志系统      │
└──────────────────┘
```

## 🚀 快速开始

### 方式一：一键启动（推荐）

**Windows:**
```bash
# 启动所有服务
start.bat

# 停止所有服务
stop.bat
```

**Linux/Mac:**
```bash
# 赋予执行权限（首次）
chmod +x start.sh stop.sh

# 启动所有服务
./start.sh

# 停止所有服务
./stop.sh
```

### 方式二：使用 npm 脚本

```bash
# 启动所有服务（Windows）
npm run start

# 停止所有服务（Windows）
npm run stop

# 使用 concurrently 同时启动前后端（跨平台）
npm run dev
```

### 方式三：手动启动

#### 1. 安装后端依赖

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux/Mac
source .venv/bin/activate

pip install -r requirements.txt
```

#### 2. 安装前端依赖

```bash
cd frontend
npm install
# 或使用 pnpm
pnpm install
```

#### 3. 启动后端服务

```bash
cd backend
python main.py
```

后端将在 `http://localhost:8000` 启动

#### 4. 启动前端服务

```bash
cd frontend
npm run dev
```

前端将在 `http://localhost:3000` 启动

### Docker 部署

**Windows:**
```bash
docker-deploy.bat
```

**Linux/Mac:**
```bash
chmod +x docker-deploy.sh
./docker-deploy.sh
```

## 📖 使用说明

### 本地开发

1. **启动服务**
   ```bash
   # Windows
   start.bat

   # Linux/Mac
   ./start.sh
   ```

2. **访问应用**
   - 前端界面: http://localhost:3000
   - 后端 API: http://localhost:8000
   - API 文档: http://localhost:8000/docs

3. **创建项目**
   - 在"创建新项目"表单中输入需求描述
   - 选择技术栈（Python/Node.js/Go/Java）
   - 选择项目类型（Web应用/API服务/CLI工具）
   - 点击"启动 AI 开发团队"

4. **实时监控**
   - 查看 AI 团队实时状态
   - 观察运行日志输出
   - 追踪任务进度

5. **项目完成**
   - 查看生成的文档和代码
   - 下载项目文件
   - 导出代码到 Git 仓库

### Docker 部署

详细部署指南请参考 [DOCKER_DEPLOY.md](./DOCKER_DEPLOY.md)

**快速启动**:
```bash
# Windows
docker-deploy.bat

# Linux/Mac
chmod +x docker-deploy.sh
./docker-deploy.sh
```

**访问应用**:
- 前端界面: http://localhost:8000/static/
- 后端 API: http://localhost:8000/api/
- 健康检查: http://localhost:8000/api/health

## 🎯 AI 团队角色

### 张明 - 产品经理
- 分析用户需求
- 编写用户故事
- 竞品分析
- 产品文档

### 李华 - 架构师
- 设计系统架构
- 选择技术栈
- 数据模型设计
- API 设计

### 王伟 - 工程师
- 搭建项目框架
- 实现核心功能
- 编写测试用例
- 代码优化

### 刘芳 - 项目经理
- 制定开发计划
- 进度跟踪
- 资源协调
- 项目交付

## 🤝 智能会议系统

项目引入了智能化的检查点会议系统，确保各阶段任务顺利推进：

### 会议类型

| 会议类型 | 阶段 | 冷却时间 | 说明 |
|---------|------|---------|------|
| requirement_review | 需求阶段 | 120秒 | 需求确认与对齐 |
| architecture_review | 架构阶段 | 120秒 | 技术架构评审 |
| development_sync | 开发阶段 | 120秒 | 开发进度同步 |
| testing_review | 测试阶段 | 120秒 | 测试结果评审 |
| final | 项目结束 | - | 项目最终复盘 |

### 缓存机制

- **状态摘要缓存**: 减少重复的状态生成，降低 token 消耗
- **产物缓存**: 缓存已生成的文档和代码片段
- **TTL 设置**: 默认 120 秒，可通过环境变量 `MEETING_CACHE_TTL` 调整

### 补开会议功能

- 在项目结束前自动检查各阶段会议是否已召开
- 遗漏的会议会被强制补开，确保项目完整性
- 可通过 `ENABLE_MEETING_MAKEUP` 环境变量控制

详细说明请参考 [AUTOMATED_MEETINGS.md](./AUTOMATED_MEETINGS.md)

## 📁 项目目录结构

```
metagpt/
├── backend/                      # 后端服务目录
│   ├── agents/                  # AI Agent 模块
│   │   ├── agent_registry.py    # Agent 注册中心
│   │   ├── base_agent.py        # Agent 基类
│   │   ├── product_manager_v2.py    # 产品经理 Agent
│   │   ├── architect_v2.py          # 架构师 Agent
│   │   ├── engineer_v2.py           # 工程师 Agent
│   │   ├── project_manager_v2.py    # 项目经理 Agent
│   │   ├── code_reviewer.py         # 代码审查 Agent
│   │   ├── meeting_manager.py       # 会议管理器
│   │   ├── automated_meeting.py     # 自动化会议
│   │   └── conflict_resolver.py     # 冲突解决
│   ├── auth/                    # 认证授权模块
│   │   ├── routes.py            # 认证路由
│   │   ├── models.py            # 用户模型
│   │   ├── crud.py              # 数据库操作
│   │   ├── rbac.py              # 权限控制
│   │   └── security.py          # 安全相关
│   ├── database/                # 数据库模块
│   │   └── database.py          # 数据库连接
│   ├── llm/                     # LLM 接口模块
│   │   └── llm_service.py       # LLM 服务
│   ├── routes/                  # API 路由
│   │   ├── projects.py          # 项目管理 API
│   │   ├── tasks.py             # 任务管理 API
│   │   ├── config.py            # 配置管理 API
│   │   ├── meetings.py          # 会议管理 API
│   │   └── ...
│   ├── websocket/               # WebSocket 模块
│   │   └── connection.py        # WebSocket 连接管理
│   ├── middleware/              # 中间件
│   │   └── auth.py              # 认证中间件
│   ├── monitoring/              # 监控模块
│   ├── cache.py                 # 缓存管理
│   ├── redis_cache.py           # Redis 缓存
│   ├── config.py                # 配置文件
│   ├── logger_config.py         # 日志配置
│   ├── security.py              # 安全配置
│   ├── retry_manager.py         # 项目恢复管理器
│   ├── templates.py             # 模板引擎
│   ├── requirements.txt         # Python 依赖
│   └── main.py                  # 后端入口文件
├── frontend/                    # 前端服务目录
│   ├── src/
│   │   ├── components/          # React 组件
│   │   │   ├── ProjectForm/     # 项目创建表单
│   │   │   ├── TaskList/        # 任务列表
│   │   │   ├── ProjectView/     # 项目详情
│   │   │   └── ...
│   │   ├── pages/               # 页面组件
│   │   ├── services/           # API 服务
│   │   ├── store/               # 状态管理
│   │   ├── hooks/               # 自定义 Hooks
│   │   ├── utils/               # 工具函数
│   │   ├── types/               # TypeScript 类型
│   │   ├── App.jsx              # 主应用组件
│   │   └── main.jsx             # 前端入口
│   ├── .storybook/              # Storybook 配置
│   ├── package.json             # Node.js 依赖
│   ├── vite.config.js           # Vite 配置
│   └── index.html               # HTML 模板
├── tests/                       # 测试目录
│   ├── conftest.py              # 测试配置
│   ├── test_base.py             # 基础测试
│   ├── test_integration.py      # 集成测试
│   └── run_tests.py             # 测试运行器
├── monitoring/                  # 监控配置
│   ├── prometheus.yml           # Prometheus 配置
│   └── alert.rules              # 告警规则
├── nginx/                       # Nginx 配置
│   └── nginx.conf               # Nginx 配置文件
├── data/                        # 数据目录（运行时生成）
│   ├── auth.db                  # 认证数据库
│   ├── cache/                   # 缓存文件
│   └── temp_chunks/             # 临时分块文件
├── .env                         # 环境变量配置
├── .env.example                 # 环境变量示例
├── .gitignore                   # Git 忽略配置
├── .dockerignore                # Docker 忽略配置
├── Dockerfile                   # Docker 镜像构建文件
├── docker-compose.yml           # Docker Compose 配置
├── nginx.conf                   # Nginx 配置
├── requirements.txt              # Python 依赖
├── package.json                 # Node.js 脚本配置
├── start.bat / start.sh         # 启动脚本
├── stop.bat / stop.sh           # 停止脚本
├── docker-deploy.bat            # Docker 部署脚本
├── README.md                    # 项目说明文档
├── README-EN.md                 # 英文说明文档
├── DOCKER_DEPLOY.md             # Docker 部署指南
└── AUTOMATED_MEETINGS.md        # 会议系统说明
```

## 🛠️ 技术栈

### 后端技术
- **FastAPI**: 高性能 Web 框架
- **WebSocket**: 实时双向通信
- **Pydantic**: 数据验证和序列化
- **Uvicorn**: ASGI 服务器
- **Redis**: 缓存和会话管理
- **SQLite**: 本地数据库
- **Python 3.11+**: 编程语言

### 前端技术
- **React 18**: UI 框架
- **Ant Design**: UI 组件库
- **Monaco Editor**: 代码编辑器
- **Vite**: 快速构建工具
- **Axios**: HTTP 客户端
- **WebSocket**: 实时通信
- **React Router**: 路由管理

### DevOps
- **Docker**: 容器化部署
- **Docker Compose**: 多容器编排
- **Nginx**: 反向代理和静态文件服务
- **Prometheus**: 监控和告警

## 🔧 配置说明

### 环境变量配置

复制 `.env.example` 为 `.env` 并配置以下变量：

```bash
# LLM 配置
PROVIDER_OPENAI_API_KEY=your-openai-api-key
PROVIDER_OPENAI_API_BASE=https://api.openai.com/v1
PROVIDER_OPENAI_MODELS=gpt-3.5-turbo,gpt-4

# DeepSeek 配置（备用）
PROVIDER_DEEPSEEK_API_KEY=your-deepseek-api-key
PROVIDER_DEEPSEEK_API_BASE=https://api.deepseek.com/v1
PROVIDER_DEEPSEEK_MODELS=deepseek-chat

# Redis 配置
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_PASSWORD=

# CORS 配置
ALLOWED_ORIGINS=http://localhost:3000,http://localhost:8000

# 会议系统配置
MEETING_INTERVAL=180              # 会议检查间隔（秒）
MEETING_CACHE_TTL=120            # 会议缓存有效期（秒）
ENABLE_MEETING_MAKEUP=true       # 是否启用补开会议
```

### API 配置

后端默认运行在 `localhost:8000`，如需修改，编辑 `backend/main.py`:

```python
uvicorn.run(app, host="0.0.0.0", port=8000)
```

### 前端代理配置

如需修改后端地址，编辑 `frontend/vite.config.js`:

```javascript
server: {
  port: 3000,
  proxy: {
    '/api': {
      target: 'http://localhost:8000',
      changeOrigin: true
    }
  }
}
```

## 📝 API 文档

### 核心接口

| 方法 | 路径 | 说明 |
|-----|------|------|
| POST | `/api/projects` | 创建新项目 |
| GET | `/api/projects/{project_id}` | 获取项目详情 |
| GET | `/api/projects` | 获取项目列表 |
| POST | `/api/projects/{project_id}/pause` | 暂停项目 |
| POST | `/api/projects/{project_id}/resume` | 恢复项目 |
| POST | `/api/tasks/{task_id}/retry` | 重试失败任务 |
| GET | `/api/config` | 获取配置 |
| PUT | `/api/config` | 更新配置 |
| GET | `/api/meetings/{project_id}` | 获取会议记录 |
| WS | `/ws/{project_id}` | WebSocket 连接 |

### 创建项目示例

```bash
curl -X POST http://localhost:8000/api/projects \
  -H "Content-Type: application/json" \
  -d '{
    "requirement": "开发一个待办事项管理系统",
    "tech_stack": "Python",
    "project_type": "Web应用"
  }'
```

### WebSocket 连接示例

```javascript
const ws = new WebSocket('ws://localhost:8000/ws/{project_id}');

ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  console.log('Project update:', data);
};
```

详细 API 文档请访问: http://localhost:8000/docs

## 🎨 界面预览

- 🎯 **项目创建表单** - 输入需求，选择技术栈
- 📊 **AI 团队实时状态** - 显示各 Agent 工作进度
- 📝 **运行日志控制台** - 实时查看执行日志
- 📄 **项目成果展示** - 查看生成的文档和代码
- 💾 **历史项目列表** - 管理和查看历史项目
- 🤝 **会议记录** - 查看各阶段会议内容

## 🧪 测试

```bash
# 运行所有测试
cd tests
python run_tests.py

# 运行单元测试
python -m pytest tests/test_unit/

# 运行集成测试
python -m pytest tests/test_integration.py
```

## 🔮 未来计划

- [ ] 支持更多 LLM 提供商（Claude、Gemini）
- [ ] 集成代码自动部署到云平台
- [ ] 项目模板库和案例库
- [ ] 多轮对话优化需求
- [ ] 支持团队协作模式
- [ ] 代码质量分析和重构建议
- [ ] 自动生成单元测试
- [ ] 支持微服务架构生成

## 📄 许可证

MIT License

## 🙏 致谢

基于 MetaGPT 项目灵感开发，采用多 Agent 协作理念。

---

**智能软件工厂** - 让 AI 帮你写代码！
