"""
项目模板库
预设常见项目类型（博客、电商、CRM 等），提高生成质量和速度
"""

from typing import Dict, List, Optional
from pathlib import Path
import json


class ProjectTemplate:
    """项目模板基类"""

    def __init__(
        self,
        id: str,
        name: str,
        description: str,
        tech_stack: str,
        category: str,
        features: List[str],
        requirement_template: str,
        structure: Dict[str, List[str]]
    ):
        self.id = id
        self.name = name
        self.description = description
        self.tech_stack = tech_stack
        self.category = category
        self.features = features
        self.requirement_template = requirement_template
        self.structure = structure

    def to_dict(self) -> Dict:
        """转换为字典"""
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "tech_stack": self.tech_stack,
            "category": self.category,
            "features": self.features,
            "requirement_template": self.requirement_template,
            "structure": self.structure
        }


class ProjectTemplateLibrary:
    """项目模板库"""

    def __init__(self):
        """初始化模板库"""
        self.templates: Dict[str, ProjectTemplate] = {}
        self._init_templates()

    def _init_templates(self):
        """初始化预定义模板"""
        # ==================== Web 应用模板 ====================

        # 博客系统模板
        self.templates["blog"] = ProjectTemplate(
            id="blog",
            name="博客系统",
            description="功能完整的博客平台，支持文章发布、评论、分类、标签等功能",
            tech_stack="Python",
            category="Web应用",
            features=[
                "用户注册和登录",
                "文章发布和编辑",
                "Markdown 编辑器",
                "文章分类和标签",
                "评论系统",
                "搜索功能",
                "用户个人主页",
                "文章点赞和收藏"
            ],
            requirement_template="""请开发一个博客系统，主要功能包括：
1. 用户管理：注册、登录、个人资料管理
2. 文章管理：发布、编辑、删除文章
3. 内容展示：文章列表、详情页、分类页、标签页
4. 互动功能：评论、点赞、收藏
5. 搜索功能：按标题、内容搜索文章
6. 后台管理：文章管理、用户管理、评论管理

需要使用 Markdown 编辑器编写文章内容。""",
            structure={
                "frontend": [
                    "首页 - 展示最新文章列表",
                    "文章详情页 - 文章内容和评论",
                    "文章编辑页 - Markdown 编辑器",
                    "用户登录/注册页",
                    "用户中心 - 个人信息和我的文章",
                    "搜索页 - 搜索结果展示",
                    "分类页 - 按分类浏览文章",
                    "标签页 - 按标签浏览文章"
                ],
                "backend": [
                    "用户认证模块 - JWT 认证",
                    "文章管理模块 - CRUD 接口",
                    "评论模块 - 评论管理",
                    "分类模块 - 分类管理",
                    "标签模块 - 标签管理",
                    "搜索模块 - 全文搜索",
                    "统计模块 - 阅读量、点赞数统计"
                ],
                "database": [
                    "用户表",
                    "文章表",
                    "评论表",
                    "分类表",
                    "标签表",
                    "文章-分类关联表",
                    "文章-标签关联表",
                    "点赞表",
                    "收藏表"
                ]
            }
        )

        # 电商系统模板
        self.templates["ecommerce"] = ProjectTemplate(
            id="ecommerce",
            name="电商平台",
            description="功能完善的电商平台，支持商品管理、购物车、订单、支付等功能",
            tech_stack="Node.js",
            category="Web应用",
            features=[
                "商品管理：上架、分类、库存",
                "购物车：添加、修改、删除商品",
                "订单系统：下单、支付、发货",
                "支付集成：支付宝、微信支付",
                "用户中心：订单查询、地址管理",
                "商品搜索和筛选",
                "评价系统",
                "优惠券和促销活动"
            ],
            requirement_template="""请开发一个电商平台，主要功能包括：
1. 商品管理：商品上架、分类管理、库存管理
2. 用户功能：注册登录、购物车、收藏夹
3. 订单系统：创建订单、订单支付、订单查询、订单发货
4. 支付功能：集成支付宝和微信支付
5. 商品展示：商品列表、详情页、分类筛选、搜索
6. 用户中心：个人信息、订单管理、收货地址
7. 评价系统：商品评价和评分
8. 营销功能：优惠券、限时折扣、满减活动

需要实现完整的订单流程，从浏览商品到支付完成。""",
            structure={
                "frontend": [
                    "首页 - 轮播图、热门商品",
                    "商品列表页 - 筛选、排序、分页",
                    "商品详情页 - 商品信息、评价、推荐",
                    "购物车页 - 商品列表、结算",
                    "订单确认页 - 地址、支付方式",
                    "订单列表页 - 我的订单",
                    "订单详情页 - 订单信息、物流",
                    "用户中心 - 个人信息、地址管理",
                    "分类页 - 商品分类浏览",
                    "搜索页 - 商品搜索结果"
                ],
                "backend": [
                    "用户服务 - 认证、用户信息",
                    "商品服务 - 商品、分类、库存",
                    "订单服务 - 订单创建、支付、发货",
                    "支付服务 - 支付宝、微信支付",
                    "购物车服务 - 购物车操作",
                    "评价服务 - 评价管理",
                    "搜索服务 - 商品搜索",
                    "优惠券服务 - 优惠券、活动"
                ],
                "database": [
                    "用户表",
                    "商品表",
                    "分类表",
                    "商品图片表",
                    "购物车表",
                    "订单表",
                    "订单商品表",
                    "收货地址表",
                    "评价表",
                    "优惠券表",
                    "优惠券使用记录表",
                    "促销活动表"
                ]
            }
        )

        # CRM 系统模板
        self.templates["crm"] = ProjectTemplate(
            id="crm",
            name="CRM 客户管理系统",
            description="专业的客户关系管理系统，支持客户管理、销售机会、合同管理等功能",
            tech_stack="Java",
            category="Web应用",
            features=[
                "客户管理：客户信息、联系记录",
                "销售机会：商机跟进、销售漏斗",
                "合同管理：合同创建、审批、归档",
                "任务管理：任务分配、提醒",
                "日程管理：日程安排、提醒",
                "数据分析：客户分析、销售报表",
                "权限管理：角色权限、数据权限",
                "邮件集成：邮件发送、邮件记录"
            ],
            requirement_template="""请开发一个 CRM 客户管理系统，主要功能包括：
1. 客户管理：客户信息管理、联系人管理、跟进记录
2. 销售机会：商机创建、跟进阶段、商机统计
3. 合同管理：合同创建、审批流程、合同归档、合同提醒
4. 任务管理：任务创建、分配、执行、完成
5. 日程管理：日程安排、提醒、日历视图
6. 数据统计：客户分析、销售报表、漏斗分析
7. 权限管理：用户角色、数据权限、操作权限
8. 通知系统：任务提醒、合同到期提醒、商机跟进提醒

需要实现完善的权限控制，不同角色的用户看到不同的数据。""",
            structure={
                "frontend": [
                    "仪表板 - 数据概览、待办事项",
                    "客户列表 - 客户管理、搜索、筛选",
                    "客户详情 - 客户信息、联系人、跟进记录",
                    "销售机会 - 商机列表、销售漏斗",
                    "商机详情 - 商机信息、跟进记录、阶段流转",
                    "合同管理 - 合同列表、审批流程",
                    "合同详情 - 合同信息、附件、审批记录",
                    "任务管理 - 任务列表、任务分配",
                    "日程管理 - 日历视图、日程列表",
                    "数据统计 - 客户分析、销售报表",
                    "用户管理 - 用户列表、角色管理"
                ],
                "backend": [
                    "客户服务 - 客户CRUD、联系人管理",
                    "销售机会服务 - 商机管理、阶段流转",
                    "合同服务 - 合同管理、审批流程",
                    "任务服务 - 任务管理、提醒",
                    "日程服务 - 日程管理、日历",
                    "数据服务 - 统计分析、报表生成",
                    "用户服务 - 用户管理、权限控制",
                    "通知服务 - 消息提醒、邮件通知"
                ],
                "database": [
                    "用户表",
                    "角色表",
                    "客户表",
                    "联系人表",
                    "跟进记录表",
                    "销售机会表",
                    "合同表",
                    "合同审批记录表",
                    "任务表",
                    "日程表",
                    "客户分类表",
                    "销售阶段表"
                ]
            }
        )

        # ==================== API 服务模板 ====================

        # RESTful API 模板
        self.templates["rest_api"] = ProjectTemplate(
            id="rest_api",
            name="RESTful API 服务",
            description="标准的 RESTful API 服务，支持 CRUD 操作、认证、权限管理",
            tech_stack="Python",
            category="API服务",
            features=[
                "RESTful API 设计",
                "JWT 认证",
                "权限控制",
                "请求参数验证",
                "API 文档（Swagger）",
                "日志记录",
                "错误处理",
                "限流保护"
            ],
            requirement_template="""请开发一个 RESTful API 服务，主要功能包括：
1. 用户认证：JWT Token 认证机制
2. 资源管理：标准的 CRUD 接口（创建、读取、更新、删除）
3. 权限控制：基于角色的访问控制（RBAC）
4. 参数验证：请求参数验证和错误提示
5. API 文档：自动生成 API 文档（Swagger）
6. 日志记录：请求日志、错误日志
7. 错误处理：统一的错误响应格式
8. 限流保护：防止 API 滥用

需要遵循 RESTful 设计规范，返回统一的响应格式。""",
            structure={
                "controllers": [
                    "用户控制器 - 注册、登录、用户信息",
                    "资源控制器 - 通用 CRUD 接口",
                    "权限控制器 - 权限检查"
                ],
                "models": [
                    "用户模型",
                    "角色模型",
                    "权限模型",
                    "资源模型"
                ],
                "services": [
                    "认证服务 - JWT Token 生成和验证",
                    "权限服务 - 权限检查",
                    "资源服务 - 业务逻辑"
                ],
                "middleware": [
                    "认证中间件 - Token 验证",
                    "权限中间件 - 权限检查",
                    "限流中间件 - 请求限流",
                    "日志中间件 - 请求日志"
                ]
            }
        )

        # ==================== 数据分析模板 ====================

        # 数据分析平台模板
        self.templates["data_analysis"] = ProjectTemplate(
            id="data_analysis",
            name="数据分析平台",
            description="数据可视化和分析平台，支持数据导入、图表展示、报表生成",
            tech_stack="Python",
            category="数据分析",
            features=[
                "数据导入：Excel、CSV、数据库",
                "数据清洗：数据预处理",
                "可视化：多种图表类型",
                "分析工具：统计分析、趋势分析",
                "报表生成：定时生成、邮件发送",
                "数据导出：Excel、PDF",
                "权限管理：数据权限控制",
                "数据看板：实时数据展示"
            ],
            requirement_template="""请开发一个数据分析平台，主要功能包括：
1. 数据导入：支持 Excel、CSV、数据库连接
2. 数据清洗：数据预处理、缺失值处理、异常值检测
3. 数据可视化：支持多种图表类型（折线图、柱状图、饼图、散点图等）
4. 统计分析：描述性统计、相关性分析、回归分析
5. 报表生成：自定义报表、定时生成、邮件发送
6. 数据看板：实时数据展示、图表组合
7. 权限管理：数据权限控制，不同用户看到不同数据
8. 数据导出：支持导出为 Excel、PDF 格式

需要提供直观的用户界面，让非技术人员也能使用。""",
            structure={
                "frontend": [
                    "数据管理页 - 数据导入、数据列表",
                    "数据清洗页 - 数据预处理工具",
                    "可视化页 - 图表创建和编辑",
                    "分析页 - 统计分析工具",
                    "报表页 - 报表列表、报表生成",
                    "看板页 - 数据看板、实时展示",
                    "权限管理页 - 权限设置"
                ],
                "backend": [
                    "数据服务 - 数据导入、导出",
                    "清洗服务 - 数据预处理",
                    "可视化服务 - 图表生成",
                    "分析服务 - 统计分析",
                    "报表服务 - 报表生成、定时任务",
                    "权限服务 - 数据权限控制"
                ],
                "database": [
                    "数据集表",
                    "数据列表",
                    "图表配置表",
                    "报表配置表",
                    "报表任务表",
                    "数据权限表"
                ]
            }
        )

        # ==================== 工具软件模板 ====================

        # 任务管理工具模板
        self.templates["task_manager"] = ProjectTemplate(
            id="task_manager",
            name="任务管理系统",
            description="个人和团队任务管理工具，支持任务创建、分配、追踪、提醒",
            tech_stack="Go",
            category="工具软件",
            features=[
                "任务管理：创建、编辑、删除任务",
                "任务分配：分配给团队成员",
                "任务追踪：进度跟踪、状态更新",
                "优先级设置：高、中、低",
                "截止日期：任务提醒",
                "标签系统：任务分类",
                "评论功能：任务讨论",
                "统计报表：任务统计、团队绩效"
            ],
            requirement_template="""请开发一个任务管理系统，主要功能包括：
1. 任务管理：创建、编辑、删除、标记完成
2. 任务分配：分配给团队成员，查看分配给我的任务
3. 任务追踪：进度跟踪、状态更新（待办、进行中、已完成）
4. 优先级设置：高、中、低优先级
5. 截止日期：设置截止日期，到期提醒
6. 标签系统：自定义标签，按标签筛选
7. 评论功能：任务讨论，@提及成员
8. 统计报表：任务统计、团队绩效分析

需要提供清晰的界面和良好的用户体验，支持实时更新。""",
            structure={
                "frontend": [
                    "任务看板 - 拖拽式看板视图",
                    "任务列表 - 列表视图、筛选排序",
                    "任务详情 - 任务信息、评论",
                    "日历视图 - 按日期查看任务",
                    "统计页 - 任务统计、团队绩效",
                    "团队页 - 成员列表、任务分配"
                ],
                "backend": [
                    "任务服务 - 任务 CRUD、状态管理",
                    "分配服务 - 任务分配、权限控制",
                    "提醒服务 - 截止日期提醒",
                    "评论服务 - 评论管理、通知",
                    "统计服务 - 任务统计、绩效分析",
                    "通知服务 - 消息推送"
                ],
                "database": [
                    "用户表",
                    "任务表",
                    "任务标签关联表",
                    "评论表",
                    "提醒表",
                    "团队表"
                ]
            }
        )

        # ==================== 新增模板 ====================

        # 企业门户模板
        self.templates["enterprise_portal"] = ProjectTemplate(
            id="enterprise_portal",
            name="企业门户",
            description="企业内部信息门户，包含新闻、公告、文档、考勤等功能",
            tech_stack="PHP",
            category="Web应用",
            features=[
                "新闻公告管理",
                "企业文档库",
                "员工考勤打卡",
                "工作日程管理",
                "通讯录管理",
                "审批流程",
                "公告通知",
                "数据统计报表"
            ],
            requirement_template="""请开发一个企业门户系统，主要功能包括：
1. 新闻公告：新闻发布、编辑、删除，置顶功能
2. 文档管理：文档上传、分类、版本管理、权限控制
3. 考勤系统：打卡签到、签退、外勤申请、考勤统计
4. 日程管理：个人日程、会议安排、待办事项
5. 通讯录：部门管理、员工信息、组织架构
6. 审批流程：请假审批、报销审批、出差审批、用印审批
7. 公告通知：系统公告、即时消息、邮件通知
8. 数据报表：考勤报表、工作统计、部门绩效

需要支持多租户，不同企业数据隔离。""",
            structure={
                "frontend": [
                    "首页 - 企业概况、最新公告",
                    "新闻中心 - 新闻列表、新闻详情",
                    "文档中心 - 文档分类、文档库",
                    "考勤打卡 - 打卡界面、考勤记录",
                    "日程管理 - 日历视图、任务列表",
                    "通讯录 - 部门列表、员工列表",
                    "审批中心 - 待办审批、审批记录",
                    "个人中心 - 个人信息、我的申请"
                ],
                "backend": [
                    "用户服务 - 员工管理、部门管理",
                    "新闻服务 - 新闻发布、分类管理",
                    "文档服务 - 文档上传、版本控制",
                    "考勤服务 - 打卡记录、考勤统计",
                    "日程服务 - 日程管理、会议安排",
                    "审批服务 - 审批流程、审批记录",
                    "通知服务 - 消息推送、邮件发送"
                ],
                "database": [
                    "用户表",
                    "部门表",
                    "新闻表",
                    "文档表",
                    "文档版本表",
                    "考勤记录表",
                    "日程表",
                    "审批记录表",
                    "通知表"
                ]
            }
        )

        # 在线教育平台模板
        self.templates["education_platform"] = ProjectTemplate(
            id="education_platform",
            name="在线教育平台",
            description="完整的在线教育系统，包含课程、直播、作业、考试等功能",
            tech_stack=".NET",
            category="在线教育",
            features=[
                "课程管理",
                "直播课堂",
                "在线作业",
                "在线考试",
                "学员管理",
                "教师管理",
                "学习进度跟踪",
                "成绩管理"
            ],
            requirement_template="""请开发一个在线教育平台，主要功能包括：
1. 课程管理：课程创建、分类、上架、下架
2. 直播功能：支持直播授课、实时互动、直播回放
3. 作业系统：作业发布、提交、批改、评分
4. 在线考试：题库管理、试卷生成、在线考试、自动阅卷
5. 学员功能：课程学习、作业提交、参加考试、查看成绩
6. 教师功能：课程管理、作业批改、成绩录入
7. 学习统计：学习时长、完成率、成绩分析
8. 社区功能：课程讨论、问答互动、学习笔记

需要支持高并发，确保直播和考试流畅。""",
            structure={
                "frontend": [
                    "首页 - 课程推荐、热门课程",
                    "课程列表 - 课程分类、搜索、筛选",
                    "课程详情 - 课程介绍、章节目录、报名",
                    "直播课堂 - 直播视频、实时聊天",
                    "学习中心 - 我的课程、学习进度",
                    "作业中心 - 作业列表、作业提交",
                    "考试中心 - 在线考试、成绩查看",
                    "个人中心 - 个人信息、学习记录"
                ],
                "backend": [
                    "课程服务 - 课程管理、章节管理",
                    "直播服务 - 直播推流、录制",
                    "作业服务 - 作业发布、批改管理",
                    "考试服务 - 题库管理、在线考试",
                    "学员服务 - 学习进度、成绩统计",
                    "教师服务 - 课程管理、成绩录入"
                ],
                "database": [
                    "课程表",
                    "章节表",
                    "直播记录表",
                    "作业表",
                    "题库表",
                    "试卷表",
                    "考试记录表",
                    "用户表",
                    "学习进度表"
                ]
            }
        )

        # 物联网平台模板
        self.templates["iot_platform"] = ProjectTemplate(
            id="iot_platform",
            name="物联网管理平台",
            description="物联网设备管理平台，支持设备接入、数据采集、规则引擎、告警系统",
            tech_stack="Node.js",
            category="物联网",
            features=[
                "设备管理",
                "数据采集",
                "实时监控",
                "规则引擎",
                "告警通知",
                "数据可视化",
                "远程控制",
                "设备OTA升级"
            ],
            requirement_template="""请开发一个物联网管理平台，主要功能包括：
1. 设备管理：设备注册、分组管理、在线状态、设备信息
2. 数据采集：MQTT/HTTP 数据上报、数据解析、数据存储
3. 实时监控：设备状态监控、数据曲线展示、地图定位
4. 规则引擎：自定义规则、条件触发、自动化执行
5. 告警系统：告警规则、告警通知（短信、邮件、推送）
6. 数据可视化：历史数据图表、实时数据面板、统计报表
7. 远程控制：远程下发指令、参数配置、设备升级（OTA）
8. 权限管理：设备权限、数据权限、操作日志

需要支持MQTT协议，支持大量设备连接。""",
            structure={
                "frontend": [
                    "设备管理 - 设备列表、设备注册、设备分组",
                    "监控看板 - 实时数据、设备状态、告警信息",
                    "数据中心 - 历史数据、图表分析、数据导出",
                    "规则配置 - 规则列表、规则编辑、触发历史",
                    "告警中心 - 告警列表、告警统计、告警配置",
                    "设备控制 - 远程控制、参数配置、固件升级",
                    "系统管理 - 用户管理、权限设置"
                ],
                "backend": [
                    "设备服务 - 设备管理、状态监控",
                    "数据服务 - 数据采集、数据存储",
                    "规则服务 - 规则引擎、触发执行",
                    "告警服务 - 告警检测、告警通知",
                    "控制服务 - 远程控制、参数下发",
                    "升级服务 - OTA升级、版本管理"
                ],
                "database": [
                    "设备表",
                    "设备分组表",
                    "设备数据表",
                    "规则表",
                    "规则触发记录表",
                    "告警记录表",
                    "控制指令表",
                    "固件版本表"
                ]
            }
        )

        # 区块链应用模板
        self.templates["blockchain"] = ProjectTemplate(
            id="blockchain",
            name="区块链应用",
            description="基于区块链的去中心化应用，包含钱包、交易、智能合约、NFT等功能",
            tech_stack="Go",
            category="区块链",
            features=[
                "钱包管理",
                "资产管理",
                "交易查询",
                "智能合约",
                "NFT市场",
                "链上数据",
                "跨链桥接",
                "Gas费用估算"
            ],
            requirement_template="""请开发一个区块链应用，主要功能包括：
1. 钱包管理：创建钱包、导入钱包、多签支持、助记词
2. 资产管理：代币管理、NFT管理、资产转账
3. 交易功能：交易查询、交易记录、交易签名、广播交易
4. 智能合约：合约部署、合约调用、合约交互
5. NFT市场：NFT铸造、NFT展示、NFT交易、NFT拍卖
6. 链上数据：数据上链、数据查询、数据验证
7. 跨链功能：跨链桥接、资产跨链、跨链查询
8. Gas管理：Gas费用估算、Gas优化、Gas设置

需要支持多链（以太坊、BSC、Polygon等）。""",
            structure={
                "frontend": [
                    "钱包页 - 钱包管理、资产总览",
                    "资产页 - 代币列表、NFT收藏、资产转移",
                    "交易页 - 交易记录、交易详情、交易查询",
                    "合约页 - 智能合约列表、合约交互、合约部署",
                    "NFT市场 - NFT浏览、NFT详情、NFT交易",
                    "跨链页 - 跨链桥接、资产跨链",
                    "设置页 - Gas设置、节点选择、语言设置"
                ],
                "backend": [
                    "钱包服务 - 钱包创建、签名服务",
                    "资产服务 - 资产管理、余额查询",
                    "交易服务 - 交易广播、交易查询",
                    "合约服务 - 合约部署、合约调用",
                    "NFT服务 - NFT铸造、NFT交易",
                    "跨链服务 - 跨链桥接、资产锁定"
                ],
                "database": [
                    "用户表",
                    "钱包表",
                    "资产表",
                    "NFT表",
                    "交易记录表",
                    "合约记录表",
                    "跨链记录表"
                ]
            }
        )

        # ==================== 爬虫采集模板 ====================

        # 今日头条爬虫模板
        self.templates["toutiao_crawler"] = ProjectTemplate(
            id="toutiao_crawler",
            name="今日头条爬虫",
            description="爬取今日头条文章、评论、用户数据等，支持数据存储和分析",
            tech_stack="Python",
            category="爬虫采集",
            features=[
                "文章数据爬取",
                "评论数据爬取",
                "用户数据爬取",
                "反爬虫处理",
                "数据去重",
                "增量更新",
                "数据导出",
                "定时任务"
            ],
            requirement_template="""请开发一个今日头条爬虫系统，主要功能包括：
1. 文章爬取：爬取文章标题、内容、作者、发布时间、阅读量、点赞数
2. 评论爬取：爬取文章评论、评论者信息、点赞数、回复数
3. 用户爬取：爬取用户基本信息、粉丝数、关注数、文章列表
4. 反爬虫处理：代理IP池、请求频率限制、User-Agent轮换、Cookie管理
5. 数据去重：基于URL和内容的去重机制
6. 增量更新：只爬取新发布的内容，避免重复爬取
7. 数据存储：保存到数据库（MySQL/MongoDB），支持数据导出（CSV/Excel）
8. 定时任务：支持定时自动爬取，可配置时间间隔

需要遵守robots协议，控制请求频率，避免对目标网站造成压力。""",
            structure={
                "crawler": [
                    "文章爬虫 - 文章列表页、文章详情页",
                    "评论爬虫 - 评论列表、评论加载",
                    "用户爬虫 - 用户主页、用户文章",
                    "搜索爬虫 - 搜索结果页爬取"
                ],
                "utils": [
                    "代理管理 - 代理IP池、代理验证",
                    "请求工具 - 封装requests、重试机制",
                    "反爬模块 - User-Agent池、Cookie管理",
                    "解析工具 - HTML解析、JSON解析",
                    "去重工具 - URL去重、内容去重"
                ],
                "storage": [
                    "数据库模块 - MySQL/MongoDB操作",
                    "数据模型 - 文章、评论、用户表结构",
                    "导出模块 - CSV/Excel导出"
                ],
                "scheduler": [
                    "任务调度 - 定时任务管理",
                    "任务队列 - 异步任务处理",
                    "日志记录 - 爬取日志、错误日志"
                ]
            }
        )

        # 通用电商爬虫模板
        self.templates["ecommerce_crawler"] = ProjectTemplate(
            id="ecommerce_crawler",
            name="电商商品爬虫",
            description="爬取电商平台商品数据，包括价格、销量、评价等信息",
            tech_stack="Python",
            category="爬虫采集",
            features=[
                "商品信息爬取",
                "价格监控",
                "销量数据统计",
                "评价数据爬取",
                "店铺信息爬取",
                "价格变化追踪",
                "数据可视化",
                "预警通知"
            ],
            requirement_template="""请开发一个电商商品爬虫系统，主要功能包括：
1. 商品爬取：爬取商品标题、价格、销量、评价数、商品详情、图片
2. 评价爬取：爬取商品评价内容、评分、评价时间、购买信息
3. 店铺爬取：爬取店铺名称、店铺评分、发货地、商品数量
4. 价格监控：定时监控商品价格变化，记录价格历史
5. 销量分析：统计商品销量变化趋势
6. 数据存储：保存到数据库，支持数据查询和导出
7. 数据可视化：价格趋势图、销量柱状图、评分分布图
8. 预警通知：价格跌破阈值时发送邮件/短信通知

需要处理登录验证、验证码识别、异步加载等问题。""",
            structure={
                "crawler": [
                    "商品爬虫 - 商品列表、商品详情",
                    "评价爬虫 - 评价列表、追评",
                    "店铺爬虫 - 店铺信息、店铺商品",
                    "搜索爬虫 - 关键词搜索"
                ],
                "parser": [
                    "商品解析 - 提取商品信息",
                    "价格解析 - 提取价格数据",
                    "评价解析 - 提取评价内容",
                    "图片下载 - 商品图片下载"
                ],
                "monitor": [
                    "价格监控 - 价格变化检测",
                    "销量监控 - 销量数据统计",
                    "预警模块 - 阈值设置、通知发送"
                ],
                "storage": [
                    "数据库模块 - 数据存储",
                    "缓存模块 - Redis缓存",
                    "导出模块 - 数据导出"
                ]
            }
        )

        # ==================== AI应用模板 ====================

        # AI对话助手模板
        self.templates["ai_chatbot"] = ProjectTemplate(
            id="ai_chatbot",
            name="AI对话助手",
            description="基于大语言模型的智能对话助手，支持多轮对话、知识库检索、角色扮演",
            tech_stack="Python",
            category="AI应用",
            features=[
                "多轮对话",
                "上下文记忆",
                "知识库检索",
                "流式响应",
                "角色扮演",
                "提示词管理",
                "对话历史",
                "多模型支持"
            ],
            requirement_template="""请开发一个AI对话助手系统，主要功能包括：
1. 对话功能：支持多轮对话，保持上下文记忆
2. 知识库：集成文档知识库，支持RAG（检索增强生成）
3. 流式输出：实时流式返回AI响应，提升用户体验
4. 角色扮演：预设多个角色助手（客服、助手、老师等）
5. 提示词管理：支持自定义系统提示词，调整AI行为
6. 对话历史：保存用户对话历史，支持历史回顾
7. 多模型支持：支持接入多个大模型（GPT、Claude、通义千问等）
8. 敏感词过滤：过滤不当内容，确保回复安全

需要控制API调用成本，实现合理的并发控制。""",
            structure={
                "frontend": [
                    "对话界面 - 聊天窗口、消息列表",
                    "设置页 - 模型选择、参数配置",
                    "历史记录 - 对话历史查看",
                    "角色选择 - 选择不同角色助手"
                ],
                "backend": [
                    "对话服务 - 对话管理、上下文维护",
                    "LLM服务 - 多模型接口封装",
                    "向量服务 - 文档向量化、相似度检索",
                    "知识库服务 - 文档管理、RAG实现",
                    "流式服务 - SSE流式响应"
                ],
                "database": [
                    "对话记录表",
                    "消息表",
                    "知识库表",
                    "向量库",
                    "用户设置表"
                ]
            }
        )

        # AI图像生成模板
        self.templates["ai_image_generator"] = ProjectTemplate(
            id="ai_image_generator",
            name="AI图像生成平台",
            description="基于AI的图像生成平台，支持文字生成图片、图片编辑、风格转换",
            tech_stack="Python",
            category="AI应用",
            features=[
                "文字生图",
                "图片编辑",
                "风格转换",
                "图片放大",
                "提示词优化",
                "作品画廊",
                "模型管理",
                "批量生成"
            ],
            requirement_template="""请开发一个AI图像生成平台，主要功能包括：
1. 文字生图：输入文字描述，生成对应的图片
2. 图片编辑：支持图片扩展、重绘、局部编辑
3. 风格转换：将图片转换为不同艺术风格
4. 图片放大：AI超分辨率放大，提升图片清晰度
5. 提示词优化：提供提示词建议，优化生成效果
6. 作品画廊：展示用户生成的作品，支持点赞收藏
7. 模型管理：支持切换不同的生成模型（SD、MJ、DALL-E等）
8. 批量生成：支持批量生成多张图片

需要控制API成本，实现合理的任务队列和进度显示。""",
            structure={
                "frontend": [
                    "生成页 - 提示词输入、参数设置",
                    "编辑页 - 图片编辑工具",
                    "画廊页 - 作品展示、作品详情",
                    "模型页 - 模型选择、模型信息"
                ],
                "backend": [
                    "生成服务 - 调用AI模型生成图片",
                    "编辑服务 - 图片处理、风格转换",
                    "任务服务 - 异步任务管理、进度跟踪",
                    "存储服务 - 图片存储、CDN加速",
                    "提示词服务 - 提示词优化建议"
                ],
                "database": [
                    "生成记录表",
                    "作品表",
                    "模型表",
                    "用户配额表",
                    "提示词模板表"
                ]
            }
        )

        # AI智能客服模板
        self.templates["ai_customer_service"] = ProjectTemplate(
            id="ai_customer_service",
            name="AI智能客服",
            description="基于大模型的智能客服系统，支持自动问答、意图识别、工单转接",
            tech_stack="Python",
            category="AI应用",
            features=[
                "自动问答",
                "意图识别",
                "多轮对话",
                "知识库检索",
                "工单系统",
                "人工转接",
                "对话分析",
                "情感分析"
            ],
            requirement_template="""请开发一个AI智能客服系统，主要功能包括：
1. 自动问答：基于知识库自动回答用户问题
2. 意图识别：识别用户意图，分类处理请求
3. 多轮对话：支持复杂场景的多轮对话交互
4. 知识库：管理产品文档、FAQ、常见问题
5. 工单系统：无法处理的问题自动创建工单
6. 人工转接：支持转接人工客服，对话历史同步
7. 对话分析：统计常见问题、满意度分析
8. 情感分析：识别用户情绪，及时安抚

需要保证回复准确性，建立完善的知识库更新机制。""",
            structure={
                "frontend": [
                    "对话界面 - 聊天窗口、快捷回复",
                    "后台管理 - 知识库管理、对话管理",
                    "工单中心 - 工单列表、工单处理",
                    "数据统计 - 对话统计、问题分析"
                ],
                "backend": [
                    "对话服务 - 对话管理、意图识别",
                    "知识库服务 - 文档管理、向量检索",
                    "工单服务 - 工单创建、工单流转",
                    "分析服务 - 对话分析、情感分析",
                    "转接服务 - 人工客服对接"
                ],
                "database": [
                    "对话记录表",
                    "消息表",
                    "知识库表",
                    "工单表",
                    "意图分类表",
                    "FAQ表"
                ]
            }
        )

        # 羊了个羊游戏模板
        self.templates["sheep_game"] = ProjectTemplate(
            id="sheep_game",
            name="羊了个羊",
            description="类似羊了个羊的消除类小游戏，支持关卡系统、排行榜、道具功能",
            tech_stack="React",
            category="小游戏",
            features=[
                "方块消除：点击消除相同图案的方块",
                "关卡系统：多个难度递增的关卡",
                "槽位系统：7个槽位的临时存放区",
                "道具系统：撤回、洗牌、撤销、移出",
                "排行榜：日榜、周榜、总榜",
                "每日挑战：每天限定挑战次数",
                "皮肤系统：方块主题皮肤切换",
                "社交分享：邀请好友、分享战绩"
            ],
            requirement_template="""请开发一个类似羊了个羊的消除类小游戏，主要功能包括：

1. 核心玩法：
   - 点击选择方块，选中后放入槽位
   - 槽位中有3个相同方块时自动消除
   - 槽位满7个时游戏结束
   - 方块堆叠遮挡，点击上层才能选下层
   - 方块层级关系随机生成

2. 关卡系统：
   - 多个关卡，难度逐渐递增
   - 关卡解锁机制，完成前置关卡解锁
   - 每关独立的方块布局
   - 关卡星级评价（1-3星）

3. 道具系统：
   - 撤回：将槽位中最近的3个方块放回棋盘
   - 洗牌：重新排列棋盘上剩余的方块
   - 撤销：撤回一步操作
   - 移出：将槽位中的任意方块移出棋盘
   - 道具有使用次数限制，可通过观看广告获得

4. 排行榜：
   - 日榜：当日通关玩家排名
   - 周榜：本周通关玩家排名
   - 总榜：历史通关玩家排名
   - 排行榜显示玩家昵称、通关时间、星级

5. 每日挑战：
   - 每天限定3次挑战机会
   - 挑战失败不消耗机会
   - 挑战成功获得额外奖励
   - 可通过邀请好友获得额外机会

6. 皮肤系统：
   - 多套方块主题皮肤
   - 可通过游戏积分或付费解锁
   - 皮肤包含方块图案、背景、音效

7. 社交分享：
   - 分享战绩到朋友圈
   - 邀请好友获得道具
   - 好友排行榜

8. 数据统计：
   - 游戏次数、通关次数
   - 最快通关时间、最高星级
   - 方块消除总数、道具使用次数

需要实现流畅的动画效果和音效反馈。支持移动端和PC端自适应。""",
            structure={
                "frontend": [
                    "游戏主页面 - 游戏棋盘、槽位区、道具栏",
                    "关卡选择页 - 关卡列表、关卡预览、解锁状态",
                    "排行榜页 - 日榜、周榜、总榜切换",
                    "商店页 - 皮肤商店、道具购买",
                    "个人中心 - 游戏数据、成就、皮肤收藏",
                    "设置页 - 音效、音乐、震动开关",
                    "结算弹窗 - 通关/失败结算、星级评价",
                    "分享弹窗 - 分享战绩、邀请好友"
                ],
                "backend": [
                    "用户服务 - 用户认证、用户数据",
                    "关卡服务 - 关卡配置、关卡解锁",
                    "游戏服务 - 游戏状态、进度保存",
                    "排行榜服务 - 排行榜计算、排名更新",
                    "道具服务 - 道具管理、道具使用",
                    "皮肤服务 - 皮肤管理、皮肤解锁",
                    "统计服务 - 游戏数据统计",
                    "社交服务 - 邀请好友、分享奖励"
                ],
                "database": [
                    "用户表",
                    "用户进度表",
                    "关卡配置表",
                    "用户关卡表",
                    "游戏记录表",
                    "排行榜表",
                    "道具表",
                    "用户道具表",
                    "皮肤表",
                    "用户皮肤表",
                    "邀请记录表",
                    "分享记录表"
                ]
            }
        )

        # ==================== 自动化工具模板 ====================

        # 微信公众号自动发布模板
        self.templates["wechat_publisher"] = ProjectTemplate(
            id="wechat_publisher",
            name="微信公众号自动发布",
            description="自动爬取GitHub趋势项目，AI撰写文章并发布到微信公众号草稿箱",
            tech_stack="Python",
            category="自动化工具",
            features=[
                "自动爬取GitHub趋势项目",
                "AI自动生成项目介绍文章",
                "自动下载文章内配图",
                "微信公众号格式化排版",
                "自动发布到草稿箱",
                "支持多语言/分类筛选",
                "定时任务支持",
                "文章内容审核"
            ],
            requirement_template="""请开发一个微信公众号自动发布系统，主要功能包括：

1. GitHub数据爬取：
   - 爬取GitHub今日趋势项目（支持按语言/分类筛选）
   - 获取项目详细信息（名称、描述、Stars、链接）
   - 支持GitHub API认证提高请求限制

2. 文章生成：
   - 使用LLM AI自动生成项目介绍文章
   - 文章字数控制在800-1000字
   - 包含项目介绍、核心功能、使用方法、适用场景
   - 标题吸引人，不超过30字

3. 图片处理：
   - 自动下载文章内配图（从README或项目页面）
   - 支持自定义配图样式（尺寸、背景、字体）
   - 支持添加水印
   - 图片大小优化（2MB以内）

4. 微信公众号集成：
   - 获取公众号access_token
   - 上传图片素材
   - 创建草稿文章
   - 支持图文消息（多篇）

5. 格式化排版：
   - 微信公众号样式适配
   - 自动分段和排版
   - 添加分隔线和装饰元素
   - 移动端自适应

6. 定时任务：
   - 支持定时执行（每天固定时间）
   - 配置发布语言和数量
   - 发布历史记录
   - 错误重试机制

7. 配置管理：
   - 环境变量配置
   - 支持多个LLM提供商
   - 多公众号账号管理
   - 自定义文章模板

技术要求：
- 使用异步IO提高爬取效率
- 错误处理和日志记录完善
- 支持断点续传
- 图片大小优化（2MB以内）
- API调用频率控制

配置需求：
- GitHub Token（可选）
- LLM API配置
- 微信公众号AppID和AppSecret
- 图片保存目录
- 定时任务配置（crontab）""",
            structure={
                "frontend": [
                    "配置页面 - 设置API密钥、微信公众号配置",
                    "任务列表页 - 查看发布历史",
                    "预览页面 - 预览生成的文章",
                    "日志页面 - 查看执行日志",
                    "调度配置页 - 配置定时任务",
                    "文章模板编辑页 - 自定义文章模板"
                ],
                "backend": [
                    "GitHub爬虫服务 - 趋势项目爬取",
                    "文章生成服务 - LLM集成和文章生成",
                    "图片处理服务 - 图片下载、裁剪、封面生成",
                    "微信公众号服务 - API调用、素材上传、草稿创建",
                    "定时任务服务 - 任务调度和执行",
                    "配置管理服务 - 配置存储和读取",
                    "日志服务 - 日志记录和查询"
                ],
                "database": [
                    "配置表 - API配置、公众号配置",
                    "任务记录表 - 发布历史",
                    "文章草稿表 - 文章内容",
                    "图片记录表 - 图片文件路径",
                    "日志表 - 执行日志"
                ]
            }
        )

    def get_template(self, template_id: str) -> Optional[ProjectTemplate]:
        """根据 ID 获取模板

        Args:
            template_id: 模板 ID

        Returns:
            模板对象，如果不存在则返回 None
        """
        return self.templates.get(template_id)

    def get_templates_by_category(self, category: str) -> List[ProjectTemplate]:
        """根据分类获取模板列表

        Args:
            category: 分类名称

        Returns:
            模板列表
        """
        return [
            template for template in self.templates.values()
            if template.category == category
        ]

    def get_templates_by_tech_stack(self, tech_stack: str) -> List[ProjectTemplate]:
        """根据技术栈获取模板列表

        Args:
            tech_stack: 技术栈名称

        Returns:
            模板列表
        """
        return [
            template for template in self.templates.values()
            if template.tech_stack == tech_stack
        ]

    def search_templates(self, keyword: str) -> List[ProjectTemplate]:
        """搜索模板

        Args:
            keyword: 搜索关键词

        Returns:
            匹配的模板列表
        """
        keyword = keyword.lower()
        return [
            template for template in self.templates.values()
            if keyword in template.name.lower() or
               keyword in template.description.lower() or
               any(keyword in feature.lower() for feature in template.features)
        ]

    def list_all_templates(self) -> List[ProjectTemplate]:
        """列出所有模板

        Returns:
            所有模板列表
        """
        return list(self.templates.values())

    def list_categories(self) -> List[str]:
        """列出所有分类

        Returns:
            分类列表
        """
        categories = set(template.category for template in self.templates.values())
        return sorted(list(categories))

    def list_tech_stacks(self) -> List[str]:
        """列出所有技术栈

        Returns:
            技术栈列表
        """
        tech_stacks = set(template.tech_stack for template in self.templates.values())
        return sorted(list(tech_stacks))


# 全局模板库实例
_template_library: Optional[ProjectTemplateLibrary] = None


def get_template_library() -> ProjectTemplateLibrary:
    """获取全局模板库实例"""
    global _template_library
    if _template_library is None:
        _template_library = ProjectTemplateLibrary()
    return _template_library


# 便捷函数
def get_template(template_id: str) -> Optional[Dict]:
    """获取模板（便捷函数）

    Args:
        template_id: 模板 ID

    Returns:
        模板字典
    """
    template_library = get_template_library()
    template = template_library.get_template(template_id)
    return template.to_dict() if template else None


def list_templates() -> List[Dict]:
    """列出所有模板（便捷函数）

    Returns:
        模板字典列表
    """
    template_library = get_template_library()
    return [template.to_dict() for template in template_library.list_all_templates()]


def search_templates(keyword: str) -> List[Dict]:
    """搜索模板（便捷函数）

    Args:
        keyword: 搜索关键词

    Returns:
        匹配的模板字典列表
    """
    template_library = get_template_library()
    return [template.to_dict() for template in template_library.search_templates(keyword)]
