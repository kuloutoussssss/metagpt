# 智能软件工厂 🚀

基于多 Agent 的 AI 自动化软件开发系统，一句话需求即可生成完整项目代码。

## ✨ 核心功能

- 🤖 **多角色协作**: 产品经理、架构师、工程师、项目经理 AI 团队
- 📝 **需求转换**: 一句话需求自动转换为用户故事、架构设计、API 文档
- 💻 **代码生成**: 自动生成项目框架、核心代码、测试用例
- 📊 **实时监控**: WebSocket 实时展示 AI 团队工作进度
- 🎨 **现代界面**: React + Ant Design 构建的精美 UI
- 🔧 **多技术栈**: 支持 Python、Node.js、Go、Java 等

## 🏗️ 系统架构

```
┌─────────────┐
│   前端 UI    │ React + Ant Design
├─────────────┤
│   API 层     │ FastAPI
├─────────────┤
│  Agent 层    │ 多 Agent 协作引擎
├─────────────┤
│  消息层      │ WebSocket 实时通信
└─────────────┘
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

1. 打开浏览器访问 `http://localhost:3000`
2. 在"创建新项目"表单中输入需求描述
3. 选择技术栈和项目类型
4. 点击"启动 AI 开发团队"
5. 实时查看 AI 团队工作进度
6. 项目完成后查看生成的文档和代码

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

## 📁 项目结构

```
smart-software-factory/
├── backend/              # 后端代码
│   └── main.py          # FastAPI 主程序
├── frontend/            # 前端代码
│   ├── src/
│   │   ├── App.jsx      # 主应用组件
│   │   ├── main.jsx     # 入口文件
│   │   └── index.css    # 样式文件
│   ├── index.html       # HTML 模板
│   ├── package.json     # 前端依赖
│   └── vite.config.js   # Vite 配置
├── requirements.txt     # 后端依赖
└── README.md           # 项目说明
```

## 🛠️ 技术栈

### 后端
- **FastAPI**: 高性能 Web 框架
- **WebSocket**: 实时通信
- **Pydantic**: 数据验证
- **Uvicorn**: ASGI 服务器

### 前端
- **React 18**: UI 框架
- **Ant Design**: UI 组件库
- **Monaco Editor**: 代码编辑器
- **Vite**: 构建工具

## 🔧 配置说明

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

### 创建项目
```
POST /api/projects
Content-Type: application/json

{
  "requirement": "项目需求",
  "tech_stack": "Python",
  "project_type": "Web应用"
}
```

### 获取项目
```
GET /api/projects/{project_id}
```

### WebSocket 连接
```
WS /ws/{project_id}
```

## 🎨 界面预览

- 🎯 项目创建表单
- 📊 AI 团队实时状态
- 📝 运行日志控制台
- 📄 项目成果展示
- 💾 历史项目列表

## 🔮 未来计划

- [ ] 集成真实的 LLM API (OpenAI/DeepSeek)
- [ ] 支持导出为 Git 仓库
- [ ] 添加更多技术栈选项
- [ ] 支持多轮对话优化需求
- [ ] 项目模板库
- [ ] 代码审查 Agent
- [ ] 部署自动化

## 📄 许可证

MIT License

## 🙏 致谢

基于 MetaGPT 项目灵感开发，采用多 Agent 协作理念。

---

**智能软件工厂** - 让 AI 帮你写代码！
