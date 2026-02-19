# 自动化会议系统

## 概述

自动化会议系统为AI Agent团队提供结构化、自动触发、结果驱动的工作协作机制，包含三种类型的自动化会议：

1. **每日站会（Daily Standup）** - 同步阻塞
2. **评审会（Review Meeting）** - 关键决策
3. **复盘会（Retrospective）** - 流程优化

---

## 1. 每日站会（Daily Standup）

### 触发与形式
- **触发**: 每日定时（默认09:00），由"项目经理Agent"自动发起
- **形式**: 各Agent通过API提交状态

### 内容
各Agent提交以下信息：
- **昨日完成**: 完成的任务列表
- **今日计划**: 今天的任务计划
- **阻塞问题**: 当前遇到的阻塞
- **进度**: 当前任务进度（0-100%）
- **当前任务**: 正在执行的任务

### 产出
- 一段清晰的文本简报
- 更新至协作看板
- 自动将阻塞问题创建为待处理任务

### 示例输出
```
📊 每日站会简报 - 2026-02-16 09:00

## 张明
**当前进度**: 80%
**当前任务**: 功能优先级排序
✅ 昨日完成: 完成产品规划文档
📋 今日计划: 完成用户故事文档
⚠️ 阻塞问题: 需要架构师确认技术可行性

## 李华
**当前进度**: 0%
**当前任务**: 无
📋 今日计划: 完成架构设计

## 🚨 需要关注的阻塞问题
- 需要架构师确认技术可行性
```

---

## 2. 评审会（Review Meeting）

### 触发条件
- **架构评审**: 当"架构师Agent"完成系统设计时
- **代码评审**: 当"开发Agent"完成核心模块时
- **设计评审**: 当"产品经理Agent"完成PRD时

### 流程
1. 相关Agent将其产出（设计文档、代码）作为输入
2. 由"项目经理Agent"组织进行交叉评审
3. 基于预设规则检查一致性、完整性
4. 生成评审报告（通过/需修改）

### 评审规则

#### 设计评审
- **必需章节**: 需求分析、架构设计、接口定义
- **评审者**: 李华、张明
- **自动批准**: 否

#### 代码评审
- **必需检查**: 代码规范、安全性、性能
- **评审者**: 赵敏
- **自动批准**: 否

#### 架构评审
- **必需章节**: 技术选型、架构设计、扩展性
- **评审者**: 李华
- **自动批准**: 否

### 产出
一份带结论的评审报告：
```json
{
  "review_id": "review_1234567890",
  "review_type": "architecture_review",
  "passed": false,
  "issues": ["缺少必需章节: 安全性设计"],
  "suggestions": ["添加安全设计方案"],
  "action_items": [
    {
      "action_id": "action_1234567890",
      "description": "修复问题: 缺少必需章节: 安全性设计",
      "priority": "high",
      "status": "pending",
      "assigned_to": "李华"
    }
  ],
  "reviewed_by": ["李华"],
  "review_time": "2026-02-16T10:30:00"
}
```

### 决策流程
- **通过**: 流程自动进入下一阶段
- **需修改**: 自动创建修改任务，指派给相关Agent

---

## 3. 复盘会（Retrospective）

### 触发条件
- 版本发布时
- 迭代结束时
- 修复关键Bug后

### 内容
收集各环节Agent的日志与度量数据：
- 任务完成时长
- Bug数量
- 构建成功率
- 返工率
- Agent协作延迟

### 分析维度

#### 瓶颈分析
- 任务平均耗时 > 1小时
- Bug数量 > 5个
- 构建成功率 < 90%

#### 模式分析
- 返工率 > 30% → 需求理解偏差
- Agent协作延迟 > 300秒 → 沟通机制待优化

### 产出
优化建议报告：
```json
{
  "retrospective_id": "retro_1234567890",
  "project_id": "proj_20260216160510",
  "duration": "版本发布",
  "metrics": {
    "avg_task_duration": 4200,
    "bug_count": 8,
    "build_success_rate": 85,
    "rework_rate": 0.35
  },
  "bottlenecks": [
    "任务平均耗时较长: 70.0分钟",
    "Bug数量较多: 8个",
    "构建成功率偏低: 85%"
  ],
  "patterns": [
    "返工率较高，可能存在需求理解偏差",
    "Agent间协作延迟较长"
  ],
  "optimization_suggestions": [
    "增加评审会议频率，加强需求对齐",
    "优化Agent间通信机制，减少等待时间",
    "加强代码审查流程"
  ],
  "report_time": "2026-02-16T18:00:00"
}
```

---

## API 接口

### 获取会议列表
```
GET /api/meetings/meetings?project_id={project_id}&status={status}&limit=20
```

### 获取会议详情
```
GET /api/meetings/meetings/{meeting_id}
```

### 获取最新站会简报
```
GET /api/meetings/projects/{project_id}/standup
```

### 获取项目评审记录
```
GET /api/meetings/projects/{project_id}/reviews
```

### 获取项目复盘报告
```
GET /api/meetings/projects/{project_id}/retrospectives
```

### 手动触发站会
```
POST /api/meetings/projects/{project_id}/trigger-standup
```

### 手动触发评审
```
POST /api/meetings/projects/{project_id}/trigger-review
Content-Type: application/json

{
  "review_type": "architecture_review"
}
```

### 手动触发复盘
```
POST /api/meetings/projects/{project_id}/trigger-retrospective
```

---

## 重要原则

### 无自由讨论
所有"会议"都是基于规则和数据的结构化信息处理，目的是：
- 同步状态
- 触发预设决策流程
- 生成优化建议

### 人机协作
你是最终决策点：
- 会议报告中的"阻塞问题"需要你确认或处理
- "优化建议"需要你评估是否采纳
- 这是人机协作的关键

### 全程可追溯
- 所有会议记录自动归档
- 与相关任务、代码提交关联
- 可在数据库中查询历史

---

## 使用示例

### 项目启动时
```python
# 自动化会议系统自动初始化
from agents.automated_meeting import AutomatedMeetingManager
from agents.meeting_trigger import MeetingTrigger

agents_dict = {
    "张明": product_manager,
    "李华": architect,
    "王伟": engineer,
    "刘芳": project_manager,
    "赵敏": code_reviewer
}

meeting_manager = AutomatedMeetingManager(agents_dict, project_id)
trigger = MeetingTrigger(meeting_manager)

# 启动每日站会调度
trigger.start_daily_standup_scheduler()
```

### 架构完成时
```python
# 自动触发架构评审
artifacts = {
    "技术架构.md": architecture_content,
    "API文档.md": api_content
}

await trigger.on_architecture_complete(artifacts)
```

### 版本发布时
```python
# 自动触发复盘
metrics = {
    "avg_task_duration": 4200,
    "bug_count": 8,
    "build_success_rate": 85
}

await trigger.on_version_release(metrics)
```

---

## 数据持久化

所有会议数据自动保存到数据库：

### 会议记录
```python
await db.create_meeting(
    project_id=project_id,
    meeting_id=meeting_id,
    topic=topic,
    status=status,
    participants=participants,
    decisions=decisions,
    summary=summary
)
```

### 站会日志
```python
await db.create_log(
    project_id=project_id,
    level="info",
    message="每日站会简报: ..."
)
```

### 评审结果
```python
await db.create_log(
    project_id=project_id,
    level="info",
    message="评审结果: 通过/未通过"
)
```

### 复盘报告
```python
await db.create_log(
    project_id=project_id,
    level="info",
    message="复盘报告: X个瓶颈"
)
```

---

## 技术架构

```
┌─────────────────────────────────────────────┐
│          retry_manager.py                 │
│  (项目执行入口)                        │
└──────────┬──────────────────────────────┘
           │
           ├──► AutomatedMeetingManager
           │    (会议管理)
           │
           ├──► MeetingTrigger
           │    (事件触发)
           │
           └──► MeetingManager
                (会议执行)
```

### 核心组件

1. **AutomatedMeetingManager**
   - 管理三种会议的执行
   - 生成简报、评审报告、复盘报告
   - 自动创建阻塞任务

2. **MeetingTrigger**
   - 监听项目事件
   - 自动触发相应会议
   - 管理会议完成后的处理

3. **MeetingManager**
   - 执行会议流程
   - 持久化会议记录
   - 管理Agent参与

---

## 扩展指南

### 添加新的评审类型
在 `AutomatedMeetingManager` 中添加：
```python
self.review_rules["new_type"] = {
    "required_sections": ["章节1", "章节2"],
    "checkers": ["Agent1", "Agent2"],
    "auto_approve": False
}
```

### 添加新的复盘触发
在 `MeetingTrigger` 中添加：
```python
async def on_new_event(self, metrics: Dict):
    """新事件发生时"""
    meeting_id = await self.meeting_manager.trigger_retrospective(
        trigger_reason="新事件",
        metrics=metrics
    )
    return meeting_id
```

### 自定义站会时间
```python
meeting_manager.standup_time = "10:00"  # 改为10点
```

---

## 注意事项

1. **只在项目运行期间有效**
   - 项目开始时：会议机制激活
   - 项目进行中：每日站会、评审会按需触发
   - 项目结束后：复盘会执行
   - 项目停止：会议机制停用

2. **避免频繁会议**
   - 最小间隔60秒
   - 站会每日一次
   - 评审会按需触发

3. **数据持久化**
   - 所有会议记录保存到数据库
   - 可通过API查询历史
   - 支持审计和追溯

4. **人工干预**
   - 可手动触发各类会议
   - 评审结果需要确认
   - 优化建议需要评估
