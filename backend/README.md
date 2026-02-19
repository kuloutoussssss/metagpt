# 智能软件工厂 - 后端架构说明

## 📁 目录结构

```
backend/
├── main.py              # 主程序入口（简洁版）
├── agents/              # AI Agent 模块
│   ├── __init__.py     # 模块初始化
│   ├── base_agent.py   # Agent 基类
│   ├── product_manager_v2.py  # 产品经理 Agent (v2)
│   ├── architect_v2.py        # 架构师 Agent (v2)
│   ├── engineer_v2.py         # 工程师 Agent (v2)
│   ├── code_reviewer.py      # 代码审查 Agent
│   ├── project_manager_v2.py # 项目经理 Agent (v2)
│   ├── agent_registry.py      # Agent 注册表
│   ├── message.py             # 消息类
│   ├── conflict_detector.py   # 冲突检测器
│   ├── conflict_resolver.py   # 冲突解决器
│   ├── conversation_manager.py # 对话管理器
│   ├── meeting_manager.py    # 会议管理器
│   ├── memory.py              # 记忆系统
│   └── memory_enhanced.py     # 增强记忆系统
├── database/            # 数据库模块
│   ├── database.py     # 统一入口
│   ├── schema.py       # 表结构定义
│   ├── connection.py   # 数据库连接
│   ├── statistics_repo.py # 统计数据仓库
│   └── repositories/   # 数据仓库
│       ├── project_repo.py
│       ├── task_repo.py
│       ├── log_repo.py
│       ├── artifact_repo.py
│       ├── audit_repo.py
│       ├── memory_repo.py
│       ├── conversation_repo.py
│       ├── learning_repo.py
│       ├── checkpoint_repo.py
│       └── shared_context_repo.py
├── routes/              # API 路由
│   ├── projects.py     # 项目管理
│   ├── tasks.py        # 任务管理
│   ├── audit.py        # 审计日志
│   ├── collaboration.py # 协作管理
│   ├── conflicts.py    # 冲突管理
│   ├── knowledge.py    # 知识库
│   ├── conversation.py  # 对话管理
│   ├── recommendation.py # 智能推荐
│   ├── search.py       # 搜索功能
│   ├── templates.py    # 模板管理
│   ├── cache.py        # 缓存管理
│   ├── config.py       # 配置管理
│   ├── security.py     # 安全管理
│   └── performance.py  # 性能监控
├── websocket/           # WebSocket 模块
│   └── connection.py   # WebSocket 连接管理
├── auth/               # 认证授权
│   ├── models.py
│   ├── security.py
│   ├── crud.py
│   └── routes.py
├── config.py           # 统一配置管理
├── security.py         # 安全增强模块
├── middleware.py      # 中间件系统
├── llm/                # LLM 服务
│   └── llm_service.py
├── tests/              # 测试文件
└── README.md           # 本文档
```

## 🏗️ 架构设计

### 核心原则

1. **单一职责**: 每个 Agent 负责特定的角色和功能
2. **开闭原则**: 对扩展开放，对修改关闭
3. **依赖倒置**: 依赖抽象而非具体实现
4. **模块化**: 每个角色独立模块，便于维护和扩展

### 类图

```
BaseAgent (抽象基类)
    ├── ProductManagerV2 (产品经理 v2)
    ├── ArchitectV2 (架构师 v2)
    ├── EngineerV2 (工程师 v2)
    ├── CodeReviewerV2 (代码审查)
    └── ProjectManagerV2 (项目经理 v2)
```

## 📋 各模块说明

### 1. main.py

**职责**: 应用入口、API 路由、WebSocket 连接管理

**主要功能**:
- FastAPI 应用初始化
- HTTP API 端点定义
- WebSocket 实时通信
- 项目管理协调
- 文件输出管理

**代码行数**: ~200 行（相比之前减少 50%）

### 2. agents/base_agent.py

**职责**: Agent 基类，定义通用接口

**主要功能**:
- 定义 Agent 基础属性 (name, role, status, progress)
- 抽象方法 `work()` - 子类必须实现
- 辅助方法: `_update_progress()`, `_mark_completed()`

**代码行数**: ~60 行

### 3. agents/product_manager_v2.py

**职责**: 产品需求分析和产品规划

**主要功能**:
- 需求分析流程
- 用户故事编写
- 产品需求文档 (PRD) 生成
- 记忆系统集成
- Agent 间通信

**生成文档**:
- 用户故事.md
- 产品需求文档.md

**代码行数**: ~150 行

### 4. agents/architect_v2.py

**职责**: 系统架构设计和技术选型

**主要功能**:
- 系统架构设计
- 技术栈选型
- 数据库设计
- API 接口设计
- 架构文档生成
- 决策冲突检测

**生成文档**:
- 技术架构.md
- API文档.md

**代码行数**: ~180 行

### 5. agents/engineer_v2.py

**职责**: 代码实现和测试

**主要功能**:
- 项目框架搭建
- 核心代码实现
- 测试代码编写
- 代码质量检查
- 自动修复生成

**生成代码**:
- main.py
- models.py
- utils.py
- requirements.txt
- README.md

**代码行数**: ~360 行

### 6. agents/code_reviewer.py

**职责**: 代码审查和质量保证

**主要功能**:
- 代码规范检查
- 安全问题识别
- 性能优化建议
- 可维护性评估
- 最佳实践推荐

**生成文档**:
- 代码审查报告.md

**代码行数**: ~240 行

### 7. agents/project_manager_v2.py

**职责**: 项目管理和协调

**主要功能**:
- 项目计划制定
- 进度跟踪
- 资源管理
- 风险控制
- Agent 协作协调
- 冲突解决

**生成文档**:
- 项目计划.md
- 项目状态报告.md

**代码行数**: ~180 行

## 🔄 工作流程

### 项目生成流程

```
1. 用户提交需求 (HTTP POST /api/projects)
   ↓
2. 创建项目记录 (存储在内存)
   ↓
3. 建立 WebSocket 连接 (WS /ws/{project_id})
   ↓
4. 多 Agent 并行协作
   ├─→ ProductManager.work()
   ├─→ Architect.work()
   ├─→ Engineer.work()
   └─→ ProjectManager.work()
   ↓
5. 生成文档和代码
   ├─→ 调用各 Agent 的生成方法
   └─→ 保存到文件系统
   ↓
6. 返回完成通知 (WebSocket broadcast)
   ↓
7. 前端展示结果
```

### Agent 协作流程

```
ProductManagerV2 (张明)
  ├── 分析需求
  ├── 编写用户故事
  ├── 生成 PRD 文档
  ├── 应用历史记忆
  └─→ 生成: 用户故事.md, 产品需求文档.md

ArchitectV2 (李华)
  ├── 设计架构
  ├── 选型技术
  ├── 检测技术栈冲突
  ├── 应用上下文共享
  └─→ 生成: 技术架构.md, API文档.md

EngineerV2 (王伟)
  ├── 搭建框架
  ├── 编写代码
  ├── 代码质量检查
  ├── 自动修复错误
  └─→ 生成: main.py, models.py, utils.py 等

CodeReviewerV2 (赵敏)
  ├── 分析代码规范
  ├── 检查安全问题
  ├── 性能优化建议
  ├── 可维护性评估
  └─→ 生成: 代码审查报告.md

ProjectManagerV2 (刘芳)
  ├── 制定计划
  ├── 跟踪进度
  ├── 协调 Agent 通信
  ├── 解决冲突
  └─→ 生成: 项目计划.md, 项目状态报告.md
```

## 🎯 扩展指南

### 添加新 Agent

1. 创建新文件 `agents/new_agent.py`:

```python
from .base_agent import BaseAgent

class NewAgentV2(BaseAgent):
    def __init__(self, name: str = "新角色"):
        super().__init__(name, "新角色")

    async def work(self, requirement: str, update_callback):
        self.status = "working"
        self.progress = 0.0

        # 任务流程
        tasks = [
            ("任务1", 0.25),
            ("任务2", 0.5),
            ("任务3", 0.75),
            ("任务4", 1.0)
        ]

        for task_name, progress in tasks:
            await self._update_progress(update_callback, task_name, progress)

        await self._mark_completed(update_callback)

    def generate_document(self, requirement: str) -> str:
        return "# 新文档\\n内容..."
```

2. 更新 `agents/__init__.py`:

```python
from .new_agent_v2 import NewAgentV2

__all__ = [
    'BaseAgent',
    'ProductManagerV2',
    'ArchitectV2',
    'EngineerV2',
    'CodeReviewerV2',
    'ProjectManagerV2',
    'NewAgentV2',  # 新增
]
```

3. 在 `main.py` 中使用:

```python
from agents import NewAgentV2

# 在 WebSocket 端点中
agents = [
    ProductManagerV2("张明"),
    ArchitectV2("李华"),
    EngineerV2("王伟"),
    CodeReviewerV2("赵敏"),
    ProjectManagerV2("刘芳"),
    NewAgentV2("新角色"),  # 新增
]
```

### 修改 Agent 工作流程

只需修改对应 Agent 的 `work()` 方法中的 `tasks` 列表。

例如，修改 `ProductManager` 的工作流程:

```python
tasks = [
    ("需求分析", 0.15),      # 修改任务名称
    ("竞品调研", 0.3),      # 新增任务
    ("用户画像", 0.5),      # 新增任务
    ("用户故事", 0.7),
    ("PRD文档", 0.85),
    ("评审确认", 1.0)       # 新增任务
]
```

### 添加新的生成文档

在对应 Agent 类中添加新的生成方法:

```python
def generate_new_doc(self, requirement: str) -> str:
    return f"""# 新文档

## 需求: {requirement}

...内容...
"""

# 在 main.py 中调用
artifacts["新文档.md"] = agent.generate_new_doc(requirement)
```

## 🔧 技术细节

### WebSocket 实时通信

- 使用 FastAPI 的 WebSocket 功能
- ConnectionManager 管理所有连接
- 广播机制同步所有客户端

### 文件输出

- 默认输出目录: `projects/`
- 每个项目独立目录: `projects/proj_YYYYMMDDHHMMSS/`
- 自动创建目录结构

### 数据存储

- 当前使用内存存储 (projects 字典)
- 未来可扩展为数据库存储
- 支持项目持久化

## 📊 代码统计

| 文件 | 行数 | 职责 |
|------|------|------|
| main.py | ~200 | 应用入口、路由 |
| base_agent.py | ~640 | Agent 基类 |
| product_manager_v2.py | ~150 | 产品经理 v2 |
| architect_v2.py | ~180 | 架构师 v2 |
| engineer_v2.py | ~360 | 工程师 v2 |
| code_reviewer.py | ~240 | 代码审查 |
| project_manager_v2.py | ~180 | 项目经理 v2 |
| agent_registry.py | ~70 | Agent 注册表 |
| message.py | ~50 | 消息类 |
| conflict_detector.py | ~270 | 冲突检测器 |
| conflict_resolver.py | ~250 | 冲突解决器 |
| conversation_manager.py | ~340 | 对话管理器 |
| meeting_manager.py | ~340 | 会议管理器 |
| memory.py | ~300 | 记忆系统 |
| memory_enhanced.py | ~320 | 增强记忆系统 |
| **Agent 模块总计** | **~3890** | 模块化、易维护 |

**对比 v1.0**:
- 单文件 main.py: ~490 行
- 修改困难，职责不清
- 扩展性差

**v2.0 优势**:
- 模块化设计，职责清晰
- 完整的 Agent 协作系统
- 冲突检测和解决
- 记忆系统和上下文共享
- 易于维护和扩展

## 🚀 性能优化建议

1. **并发处理**: 使用 asyncio 并发执行 Agent
2. **缓存机制**: 缓存常用文档模板
3. **数据库**: 替换内存存储
4. **队列**: 使用消息队列异步处理

## 🔒 安全考虑

1. **输入验证**: 所有 API 输入验证
2. **路径遍历防护**: 限制输出目录范围
3. **资源限制**: 限制并发项目数量
4. **错误处理**: 完善异常捕获

## 📝 版本历史

### v2.0.0 (当前版本)
- ✅ 模块化架构重构
- ✅ 分离 Agent 到独立文件
- ✅ 引入 Agent 基类
- ✅ 改进代码可维护性
- ✅ 增加更多文档输出

### v1.0.0
- 初始版本
- 单文件 main.py
- 基础功能

## 🤝 贡献指南

1. 遵循现有代码风格
2. 添加必要的注释
3. 更新相关文档
4. 编写测试用例
