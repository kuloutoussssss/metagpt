"""
多技术栈代码生成器
支持 Python, Node.js, Go, Java, PHP, Ruby, .NET 等技术栈的代码生成
"""

from typing import Dict
from llm import generate_text


class TechStackGenerator:
    """技术栈代码生成器基类"""

    def __init__(self, tech_stack: str):
        self.tech_stack = tech_stack

    async def generate_files(self, requirement: str) -> Dict[str, str]:
        """生成代码文件"""
        raise NotImplementedError


class PythonGenerator(TechStackGenerator):
    """Python 代码生成器"""

    async def generate_files(self, requirement: str) -> Dict[str, str]:
        """生成 Python 项目文件"""
        import asyncio

        files = {}

        # 定义文件生成队列
        file_queue = [
            ('main.py', self._generate_main, (requirement,)),
            ('models.py', self._generate_models, (requirement,)),
            ('utils.py', self._generate_utils, ()),
            ('requirements.txt', self._generate_requirements, ()),
            ('README.md', self._generate_readme, (requirement,))
        ]

        # 按顺序生成文件
        for i, (filename, generate_method, args) in enumerate(file_queue, 1):
            print(f"[DEBUG] 开始生成 Python 文件 {i}/{len(file_queue)}: {filename}")

            try:
                files[filename] = await generate_method(*args)
                print(f"[DEBUG] 文件 {filename} 生成成功")

                if i < len(file_queue):
                    await asyncio.sleep(3)

            except Exception as e:
                print(f"[ERROR] 生成文件 {filename} 失败: {e}")
                raise

        return files

    async def _generate_main(self, requirement: str) -> str:
        prompt = f"""
请用 Python (FastAPI) 为以下需求生成完整的 main.py 主程序文件：

需求描述：{requirement}

要求：
1. 创建 FastAPI 应用
2. 配置 CORS
3. 实现用户认证（JWT）
4. 实现项目管理 CRUD 接口
5. 实现任务管理 CRUD 接口
6. 添加数据模型（使用 Pydantic）
7. 使用 uvicorn 启动
8. 代码要有注释，符合 PEP8 规范

请只返回 Python 代码，不要其他解释。
"""
        return await generate_text(prompt, "你是一位资深的 Python 工程师，精通 FastAPI 和现代 Web 开发。")

    async def _generate_models(self, requirement: str) -> str:
        prompt = f"""
请为以下需求生成完整的数据模型文件 models.py：

需求描述：{requirement}

要求：
1. 定义用户模型（User, UserCreate, UserUpdate）
2. 定义项目模型（Project, ProjectCreate, ProjectUpdate）
3. 定义任务模型（Task, TaskCreate, TaskUpdate）
4. 使用 Pydantic BaseModel
5. 所有字段都要有类型注解
6. 包含完整的字段验证规则

请只返回 Python 代码，不要其他解释。
"""
        return await generate_text(prompt, "你是一位资深的 Python 工程师，精通 Pydantic 数据验证。")

    async def _generate_utils(self) -> str:
        prompt = """
请生成一个 Python 工具函数文件 utils.py，包含以下功能：

1. generate_token(length) - 生成随机 Token
2. hash_password(password) - 密码哈希（使用 bcrypt）
3. verify_password(password, hashed) - 验证密码
4. format_datetime(dt) - 格式化日期时间
5. generate_id(prefix) - 生成唯一 ID
6. PaginatedResponse 类 - 分页响应

代码要专业、规范、有注释，符合 PEP8 标准。
请只返回 Python 代码，不要其他解释。
"""
        return await generate_text(prompt, "你是一位资深的 Python 工程师，擅长编写可复用的工具函数。")

    async def _generate_requirements(self) -> str:
        prompt = """
请为 Python 项目生成完整的 requirements.txt 依赖文件。

要求：
1. FastAPI 相关依赖
2. 数据验证依赖（Pydantic）
3. 数据库相关（SQLAlchemy, Alembic）
4. 认证相关（python-jose, passlib）
5. 工具库（python-dotenv, httpx）
6. 指定版本号
7. 按功能分组，有注释

请只返回依赖列表，不要其他解释。
"""
        return await generate_text(prompt, "你是一位资深的 Python 工程师，精通 Python 依赖管理。")

    async def _generate_readme(self, requirement: str) -> str:
        prompt = f"""
请为以下项目生成完整的 README.md 文档：

需求描述：{requirement}
技术栈：Python + FastAPI

要求：
1. 项目概述
2. 快速开始（安装、运行、访问）
3. 项目结构
4. 开发指南
5. API 文档说明
6. 测试说明
7. 使用 Markdown 格式
8. 内容要详细、易懂

请使用 Markdown 格式，专业详细。
"""
        return await generate_text(prompt, "你是一位资深的文档工程师，擅长编写技术文档。")


class NodeJSGenerator(TechStackGenerator):
    """Node.js 代码生成器"""

    async def generate_files(self, requirement: str) -> Dict[str, str]:
        """生成 Node.js 项目文件"""
        import asyncio

        files = {}

        file_queue = [
            ('package.json', self._generate_package_json, ()),
            ('index.js', self._generate_main, (requirement,)),
            ('models.js', self._generate_models, (requirement,)),
            ('routes.js', self._generate_routes, (requirement,)),
            ('middleware.js', self._generate_middleware, ()),
            ('README.md', self._generate_readme, (requirement,))
        ]

        for i, (filename, generate_method, args) in enumerate(file_queue, 1):
            print(f"[DEBUG] 开始生成 Node.js 文件 {i}/{len(file_queue)}: {filename}")

            try:
                files[filename] = await generate_method(*args)
                print(f"[DEBUG] 文件 {filename} 生成成功")

                if i < len(file_queue):
                    await asyncio.sleep(3)

            except Exception as e:
                print(f"[ERROR] 生成文件 {filename} 失败: {e}")
                raise

        return files

    async def _generate_package_json(self) -> str:
        prompt = """
请生成 Node.js 项目的 package.json 文件。

要求：
1. 项目基本信息（name, version, description）
2. 依赖包：express, jsonwebtoken, bcrypt, dotenv, mongoose 等
3. 开发依赖：nodemon, jest 等
4. 脚本：start, dev, test
5. Node.js 版本要求

请只返回 JSON，不要其他解释。
"""
        return await generate_text(prompt, "你是一位资深的 Node.js 工程师，精通 npm 依赖管理。")

    async def _generate_main(self, requirement: str) -> str:
        prompt = f"""
请用 Node.js (Express) 为以下需求生成完整的 src/index.js 主程序文件：

需求描述：{requirement}

要求：
1. 创建 Express 应用
2. 配置 CORS
3. 实现用户认证（JWT）
4. 实现项目管理 CRUD 接口
5. 实现任务管理 CRUD 接口
6. 连接 MongoDB
7. 错误处理中间件
8. 代码要有注释，符合最佳实践

请只返回 JavaScript 代码，不要其他解释。
"""
        return await generate_text(prompt, "你是一位资深的 Node.js 工程师，精通 Express 和现代 Web 开发。")

    async def _generate_models(self, requirement: str) -> str:
        prompt = f"""
请为以下需求生成完整的 src/models.js 数据模型文件：

需求描述：{requirement}

要求：
1. 使用 Mongoose 定义用户模型（User）
2. 使用 Mongoose 定义项目模型（Project）
3. 使用 Mongoose 定义任务模型（Task）
4. 包含完整的 Schema 定义
5. 包含字段验证规则
6. 包含时间戳

请只返回 JavaScript 代码，不要其他解释。
"""
        return await generate_text(prompt, "你是一位资深的 Node.js 工程师，精通 Mongoose 数据建模。")

    async def _generate_routes(self, requirement: str) -> str:
        prompt = f"""
请为以下需求生成完整的 src/routes.js 路由文件：

需求描述：{requirement}

要求：
1. 用户认证路由（登录、注册）
2. 项目管理 CRUD 路由
3. 任务管理 CRUD 路由
4. 所有路由都需要 JWT 认证（除了登录注册）
5. 包含请求验证
6. 代码要有注释

请只返回 JavaScript 代码，不要其他解释。
"""
        return await generate_text(prompt, "你是一位资深的 Node.js 工程师，精通 Express 路由设计。")

    async def _generate_middleware(self) -> str:
        prompt = """
请生成 Node.js 项目的 src/middleware.js 中间件文件。

要求：
1. JWT 认证中间件
2. 错误处理中间件
3. 请求日志中间件
4. 参数验证中间件
5. 代码要有注释，符合最佳实践

请只返回 JavaScript 代码，不要其他解释。
"""
        return await generate_text(prompt, "你是一位资深的 Node.js 工程师，精通 Express 中间件开发。")

    async def _generate_readme(self, requirement: str) -> str:
        prompt = f"""
请为以下项目生成完整的 README.md 文档：

需求描述：{requirement}
技术栈：Node.js + Express + MongoDB

要求：
1. 项目概述
2. 快速开始（安装、运行、访问）
3. 项目结构
4. 环境变量说明
5. API 文档说明
6. 测试说明
7. 使用 Markdown 格式
8. 内容要详细、易懂

请使用 Markdown 格式，专业详细。
"""
        return await generate_text(prompt, "你是一位资深的文档工程师，擅长编写技术文档。")


class GoGenerator(TechStackGenerator):
    """Go 代码生成器"""

    async def generate_files(self, requirement: str) -> Dict[str, str]:
        """生成 Go 项目文件"""
        import asyncio

        files = {}

        file_queue = [
            ('go.mod', self._generate_go_mod, ()),
            ('main.go', self._generate_main, (requirement,)),
            ('models.go', self._generate_models, (requirement,)),
            ('handlers.go', self._generate_handlers, (requirement,)),
            ('middleware.go', self._generate_middleware, ()),
            ('README.md', self._generate_readme, (requirement,))
        ]

        for i, (filename, generate_method, args) in enumerate(file_queue, 1):
            print(f"[DEBUG] 开始生成 Go 文件 {i}/{len(file_queue)}: {filename}")

            try:
                files[filename] = await generate_method(*args)
                print(f"[DEBUG] 文件 {filename} 生成成功")

                if i < len(file_queue):
                    await asyncio.sleep(3)

            except Exception as e:
                print(f"[ERROR] 生成文件 {filename} 失败: {e}")
                raise

        return files

    async def _generate_go_mod(self) -> str:
        prompt = """
请生成 Go 项目的 go.mod 文件。

要求：
1. 模块名称：example.com/project
2. Go 版本：1.21
3. 依赖包：github.com/gin-gonic/gin, github.com/golang-jwt/jwt, gorm.io/gorm 等
4. 包含必要的依赖

请只返回 go.mod 内容，不要其他解释。
"""
        return await generate_text(prompt, "你是一位资深的 Go 工程师，精通 Go 模块管理。")

    async def _generate_main(self, requirement: str) -> str:
        prompt = f"""
请用 Go (Gin) 为以下需求生成完整的 main.go 主程序文件：

需求描述：{requirement}

要求：
1. 创建 Gin 应用
2. 配置 CORS
3. 实现用户认证（JWT）
4. 实现项目管理 CRUD 接口
5. 实现任务管理 CRUD 接口
6. 连接数据库（使用 GORM）
7. 错误处理
8. 代码要有注释，符合 Go 最佳实践

请只返回 Go 代码，不要其他解释。
"""
        return await generate_text(prompt, "你是一位资深的 Go 工程师，精通 Gin 和现代 Web 开发。")

    async def _generate_models(self, requirement: str) -> str:
        prompt = f"""
请为以下需求生成完整的 models/models.go 数据模型文件：

需求描述：{requirement}

要求：
1. 使用 GORM 定义用户模型（User）
2. 使用 GORM 定义项目模型（Project）
3. 使用 GORM 定义任务模型（Task）
4. 包含完整的 Struct 定义
5. 包含字段标签（gorm 标签）
6. 包含时间戳字段

请只返回 Go 代码，不要其他解释。
"""
        return await generate_text(prompt, "你是一位资深的 Go 工程师，精通 GORM 数据建模。")

    async def _generate_handlers(self, requirement: str) -> str:
        prompt = f"""
请为以下需求生成完整的 handlers/handlers.go 处理器文件：

需求描述：{requirement}

要求：
1. 用户认证处理器（登录、注册）
2. 项目管理 CRUD 处理器
3. 任务管理 CRUD 处理器
4. 所有处理器都需要 JWT 认证（除了登录注册）
5. 包含请求验证和错误处理
6. 代码要有注释

请只返回 Go 代码，不要其他解释。
"""
        return await generate_text(prompt, "你是一位资深的 Go 工程师，精通 Gin 处理器设计。")

    async def _generate_middleware(self) -> str:
        prompt = """
请生成 Go 项目的 middleware/middleware.go 中间件文件。

要求：
1. JWT 认证中间件
2. CORS 中间件
3. 请求日志中间件
4. 错误恢复中间件
5. 代码要有注释，符合 Go 最佳实践

请只返回 Go 代码，不要其他解释。
"""
        return await generate_text(prompt, "你是一位资深的 Go 工程师，精通 Gin 中间件开发。")

    async def _generate_readme(self, requirement: str) -> str:
        prompt = f"""
请为以下项目生成完整的 README.md 文档：

需求描述：{requirement}
技术栈：Go + Gin + GORM

要求：
1. 项目概述
2. 快速开始（安装、运行、访问）
3. 项目结构
4. 环境变量说明
5. API 文档说明
6. 测试说明
7. 使用 Markdown 格式
8. 内容要详细、易懂

请使用 Markdown 格式，专业详细。
"""
        return await generate_text(prompt, "你是一位资深的文档工程师，擅长编写技术文档。")


class JavaGenerator(TechStackGenerator):
    """Java 代码生成器"""

    async def generate_files(self, requirement: str) -> Dict[str, str]:
        """生成 Java 项目文件"""
        import asyncio

        files = {}

        file_queue = [
            ('pom.xml', self._generate_pom_xml, ()),
            ('main/java/com/example/Application.java', self._generate_main, (requirement,)),
            ('main/java/com/example/model/User.java', self._generate_user_model, ()),
            ('main/java/com/example/model/Project.java', self._generate_project_model, ()),
            ('main/java/com/example/controller/ProjectController.java', self._generate_controllers, (requirement,)),
            ('main/java/com/example/service/ProjectService.java', self._generate_services, (requirement,)),
            ('main/resources/application.yml', self._generate_application_yml, ()),
            ('README.md', self._generate_readme, (requirement,))
        ]

        for i, (filename, generate_method, args) in enumerate(file_queue, 1):
            print(f"[DEBUG] 开始生成 Java 文件 {i}/{len(file_queue)}: {filename}")

            try:
                files[filename] = await generate_method(*args)
                print(f"[DEBUG] 文件 {filename} 生成成功")

                if i < len(file_queue):
                    await asyncio.sleep(3)

            except Exception as e:
                print(f"[ERROR] 生成文件 {filename} 失败: {e}")
                raise

        return files

    async def _generate_pom_xml(self) -> str:
        prompt = """
请生成 Spring Boot 项目的 pom.xml 文件。

要求：
1. Spring Boot 版本：3.2.0
2. Java 版本：17
3. 依赖：spring-boot-starter-web, spring-boot-starter-data-jpa, spring-boot-starter-security, mysql-connector-j, jwt 依赖等
4. 包含必要的依赖和插件

请只返回 pom.xml 内容，不要其他解释。
"""
        return await generate_text(prompt, "你是一位资深的 Java 工程师，精通 Maven 依赖管理。")

    async def _generate_main(self, requirement: str) -> str:
        prompt = f"""
请用 Java (Spring Boot) 为以下需求生成完整的 Application.java 主程序文件：

需求描述：{requirement}

要求：
1. 创建 Spring Boot 应用
2. 配置 CORS
3. 实现用户认证（JWT）
4. 配置 JPA 和数据库连接
5. 异常处理
6. 代码要有注释，符合 Java 最佳实践

请只返回 Java 代码，不要其他解释。
"""
        return await generate_text(prompt, "你是一位资深的 Java 工程师，精通 Spring Boot 和现代 Web 开发。")

    async def _generate_user_model(self) -> str:
        prompt = """
请生成 User.java 用户模型文件。

要求：
1. 使用 JPA @Entity 注解
2. 包含字段：id, username, password, email, role, createdAt, updatedAt
3. 使用 @Table 注解指定表名
4. 包含 getters/setters 或使用 Lombok
5. 代码要有注释

请只返回 Java 代码，不要其他解释。
"""
        return await generate_text(prompt, "你是一位资深的 Java 工程师，精通 JPA 数据建模。")

    async def _generate_project_model(self) -> str:
        prompt = """
请生成 Project.java 项目模型文件。

要求：
1. 使用 JPA @Entity 注解
2. 包含字段：id, name, description, status, userId, createdAt, updatedAt
3. 与 User 的关系：@ManyToOne
4. 使用 @Table 注解指定表名
5. 包含 getters/setters 或使用 Lombok
6. 代码要有注释

请只返回 Java 代码，不要其他解释。
"""
        return await generate_text(prompt, "你是一位资深的 Java 工程师，精通 JPA 数据建模。")

    async def _generate_controllers(self, requirement: str) -> str:
        prompt = f"""
请为以下需求生成完整的 ProjectController.java 控制器文件：

需求描述：{requirement}

要求：
1. 使用 @RestController 和 @RequestMapping 注解
2. 实现 CRUD 接口（GET, POST, PUT, DELETE）
3. 所有接口都需要 JWT 认证（除了登录注册）
4. 包含请求验证和异常处理
5. 返回统一的响应格式
6. 代码要有注释

请只返回 Java 代码，不要其他解释。
"""
        return await generate_text(prompt, "你是一位资深的 Java 工程师，精通 Spring Boot 控制器设计。")

    async def _generate_services(self, requirement: str) -> str:
        prompt = f"""
请为以下需求生成完整的 ProjectService.java 服务文件：

需求描述：{requirement}

要求：
1. 使用 @Service 注解
2. 实现 CRUD 业务逻辑
3. 使用 @Transactional 管理事务
4. 包含数据验证和异常处理
5. 代码要有注释

请只返回 Java 代码，不要其他解释。
"""
        return await generate_text(prompt, "你是一位资深的 Java 工程师，精通 Spring Boot 服务层开发。")

    async def _generate_application_yml(self) -> str:
        prompt = """
请生成 Spring Boot 的 application.yml 配置文件。

要求：
1. 服务器端口配置
2. 数据库连接配置（MySQL）
3. JPA 配置
4. JWT 配置
5. 日志配置
6. CORS 配置

请只返回 YAML 配置内容，不要其他解释。
"""
        return await generate_text(prompt, "你是一位资深的 Java 工程师，精通 Spring Boot 配置。")

    async def _generate_readme(self, requirement: str) -> str:
        prompt = f"""
请为以下项目生成完整的 README.md 文档：

需求描述：{requirement}
技术栈：Java + Spring Boot + MySQL

要求：
1. 项目概述
2. 快速开始（安装、运行、访问）
3. 项目结构
4. 环境变量说明
5. API 文档说明
6. 测试说明
7. 使用 Markdown 格式
8. 内容要详细、易懂

请使用 Markdown 格式，专业详细。
"""
        return await generate_text(prompt, "你是一位资深的文档工程师，擅长编写技术文档。")


class PHPGenerator(TechStackGenerator):
    """PHP 代码生成器"""

    async def generate_files(self, requirement: str) -> Dict[str, str]:
        """生成 PHP 项目文件"""
        import asyncio

        files = {}

        file_queue = [
            ('composer.json', self._generate_composer_json, ()),
            ('public/index.php', self._generate_main, (requirement,)),
            ('Models/User.php', self._generate_user_model, ()),
            ('Models/Project.php', self._generate_project_model, ()),
            ('Controllers/ProjectController.php', self._generate_controllers, (requirement,)),
            ('config/database.php', self._generate_config, ()),
            ('README.md', self._generate_readme, (requirement,))
        ]

        for i, (filename, generate_method, args) in enumerate(file_queue, 1):
            print(f"[DEBUG] 开始生成 PHP 文件 {i}/{len(file_queue)}: {filename}")

            try:
                files[filename] = await generate_method(*args)
                print(f"[DEBUG] 文件 {filename} 生成成功")

                if i < len(file_queue):
                    await asyncio.sleep(3)

            except Exception as e:
                print(f"[ERROR] 生成文件 {filename} 失败: {e}")
                raise

        return files

    async def _generate_composer_json(self) -> str:
        prompt = """
请生成 PHP 项目的 composer.json 文件。

要求：
1. 项目基本信息（name, type, description）
2. 依赖包：composer/composer-installer, laravel/lumen-framework
3. 开发依赖：phpunit, phpstan
4. PHP 版本要求：>=8.0
5. 包含必要的依赖

请只返回 JSON，不要其他解释。
"""
        return await generate_text(prompt, "你是一位资深的 PHP 工程师，精通 Composer 依赖管理。")

    async def _generate_main(self, requirement: str) -> str:
        prompt = f"""
请用 PHP (Laravel) 为以下需求生成完整的 public/index.php 主程序文件：

需求描述：{requirement}

要求：
1. 创建 Laravel 应用入口
2. 配置 CORS
3. 实现路由
4. 包含异常处理
5. 代码要有注释，符合 PSR 规范

请只返回 PHP 代码，不要其他解释。
"""
        return await generate_text(prompt, "你是一位资深的 PHP 工程师，精通 Laravel 和现代 Web 开发。")

    async def _generate_user_model(self) -> str:
        prompt = """
请生成 User.php 用户模型文件。

要求：
1. 使用 Eloquent ORM
2. 包含字段：id, username, email, password, role, created_at, updated_at
3. 包含 fillable 属性
4. 包含隐藏属性
5. 代码要有注释

请只返回 PHP 代码，不要其他解释。
"""
        return await generate_text(prompt, "你是一位资深的 PHP 工程师，精通 Eloquent ORM 数据建模。")

    async def _generate_project_model(self) -> str:
        prompt = """
请生成 Project.php 项目模型文件。

要求：
1. 使用 Eloquent ORM
2. 包含字段：id, name, description, status, user_id, created_at, updated_at
3. 与 User 的关系：belongsTo
4. 包含 fillable 属性
5. 代码要有注释

请只返回 PHP 代码，不要其他解释。
"""
        return await generate_text(prompt, "你是一位资深的 PHP 工程师，精通 Eloquent ORM 数据建模。")

    async def _generate_controllers(self, requirement: str) -> str:
        prompt = f"""
请为以下需求生成完整的 ProjectController.php 控制器文件：

需求描述：{requirement}

要求：
1. 实现 CRUD 接口（index, store, show, update, destroy）
2. 所有接口都需要 JWT 认证（除了 index）
3. 包含请求验证
4. 返回 JSON 响应
5. 代码要有注释

请只返回 PHP 代码，不要其他解释。
"""
        return await generate_text(prompt, "你是一位资深的 PHP 工程师，精通 Laravel 控制器设计。")

    async def _generate_config(self) -> str:
        prompt = """
请生成 PHP 项目的 config/database.php 配置文件。

要求：
1. 数据库连接配置
2. MySQL 驱动配置
3. 包含环境变量读取
4. 代码要有注释

请只返回 PHP 代码，不要其他解释。
"""
        return await generate_text(prompt, "你是一位资深的 PHP 工程师，精通 Laravel 配置管理。")

    async def _generate_readme(self, requirement: str) -> str:
        prompt = f"""
请为以下项目生成完整的 README.md 文档：

需求描述：{requirement}
技术栈：PHP + Laravel + MySQL

要求：
1. 项目概述
2. 快速开始（安装、运行、访问）
3. 项目结构
4. 环境变量说明
5. API 文档说明
6. 测试说明
7. 使用 Markdown 格式
8. 内容要详细、易懂

请使用 Markdown 格式，专业详细。
"""
        return await generate_text(prompt, "你是一位资深的文档工程师，擅长编写技术文档。")


class RubyGenerator(TechStackGenerator):
    """Ruby 代码生成器"""

    async def generate_files(self, requirement: str) -> Dict[str, str]:
        """生成 Ruby 项目文件"""
        import asyncio

        files = {}

        file_queue = [
            ('Gemfile', self._generate_gemfile, ()),
            ('config/application.rb', self._generate_config, ()),
            ('models/user.rb', self._generate_user_model, ()),
            ('models/project.rb', self._generate_project_model, ()),
            ('controllers/projects_controller.rb', self._generate_controllers, (requirement,)),
            ('routes.rb', self._generate_routes, ()),
            ('README.md', self._generate_readme, (requirement,))
        ]

        for i, (filename, generate_method, args) in enumerate(file_queue, 1):
            print(f"[DEBUG] 开始生成 Ruby 文件 {i}/{len(file_queue)}: {filename}")

            try:
                files[filename] = await generate_method(*args)
                print(f"[DEBUG] 文件 {filename} 生成成功")

                if i < len(file_queue):
                    await asyncio.sleep(3)

            except Exception as e:
                print(f"[ERROR] 生成文件 {filename} 失败: {e}")
                raise

        return files

    async def _generate_gemfile(self) -> str:
        prompt = """
请生成 Ruby 项目的 Gemfile 文件。

要求：
1. Ruby 版本：>=3.0
2. 依赖包：rails, pg, puma, bcrypt, jwt
3. 开发依赖：rspec, rubocop
4. 包含必要的依赖

请只返回 Gemfile 内容，不要其他解释。
"""
        return await generate_text(prompt, "你是一位资深的 Ruby 工程师，精通 Bundler 依赖管理。")

    async def _generate_config(self) -> str:
        prompt = """
请生成 Ruby 项目的 config/application.rb 配置文件。

要求：
1. 应用基本配置
2. 时区配置
3. 中间件配置（CORS, JWT）
4. 数据库配置
5. 代码要有注释

请只返回 Ruby 代码，不要其他解释。
"""
        return await generate_text(prompt, "你是一位资深的 Ruby 工程师，精通 Rails 配置管理。")

    async def _generate_user_model(self) -> str:
        prompt = """
请生成 user.rb 用户模型文件。

要求：
1. 使用 ActiveRecord ORM
2. 包含字段：id, username, email, password_digest, role, created_at, updated_at
3. 包含 has_secure_password 方法
4. 包含关联关系
5. 代码要有注释

请只返回 Ruby 代码，不要其他解释。
"""
        return await generate_text(prompt, "你是一位资深的 Ruby 工程师，精通 ActiveRecord 数据建模。")

    async def _generate_project_model(self) -> str:
        prompt = """
请生成 project.rb 项目模型文件。

要求：
1. 使用 ActiveRecord ORM
2. 包含字段：id, name, description, status, user_id, created_at, updated_at
3. 与 User 的关系：belongs_to
4. 包含验证规则
5. 代码要有注释

请只返回 Ruby 代码，不要其他解释。
"""
        return await generate_text(prompt, "你是一位资深的 Ruby 工程师，精通 ActiveRecord 数据建模。")

    async def _generate_controllers(self, requirement: str) -> str:
        prompt = f"""
请为以下需求生成完整的 projects_controller.rb 控制器文件：

需求描述：{requirement}

要求：
1. 实现 CRUD 接口（index, show, create, update, destroy）
2. 所有接口都需要 JWT 认证（除了 index, show）
3. 包含请求验证
4. 返回 JSON 响应
5. 使用 before_action 验证
6. 代码要有注释

请只返回 Ruby 代码，不要其他解释。
"""
        return await generate_text(prompt, "你是一位资深的 Ruby 工程师，精通 Rails 控制器设计。")

    async def _generate_routes(self) -> str:
        prompt = """
请生成 Ruby 项目的 config/routes.rb 路由文件。

要求：
1. RESTful 路由配置
2. API 版本控制
3. 包含 JWT 认证路由
4. 代码要有注释

请只返回 Ruby 代码，不要其他解释。
"""
        return await generate_text(prompt, "你是一位资深的 Ruby 工程师，精通 Rails 路由设计。")

    async def _generate_readme(self, requirement: str) -> str:
        prompt = f"""
请为以下项目生成完整的 README.md 文档：

需求描述：{requirement}
技术栈：Ruby on Rails + PostgreSQL

要求：
1. 项目概述
2. 快速开始（安装、运行、访问）
3. 项目结构
4. 环境变量说明
5. API 文档说明
6. 测试说明
7. 使用 Markdown 格式
8. 内容要详细、易懂

请使用 Markdown 格式，专业详细。
"""
        return await generate_text(prompt, "你是一位资深的文档工程师，擅长编写技术文档。")


class DotNetGenerator(TechStackGenerator):
    """.NET 代码生成器"""

    async def generate_files(self, requirement: str) -> Dict[str, str]:
        """生成 .NET 项目文件"""
        import asyncio

        files = {}

        file_queue = [
            ('Program.csproj', self._generate_project_file, ()),
            ('Program.cs', self._generate_main, (requirement,)),
            ('User.cs', self._generate_user_model, ()),
            ('Project.cs', self._generate_project_model, ()),
            ('ProjectsController.cs', self._generate_controllers, (requirement,)),
            ('appsettings.json', self._generate_appsettings, ()),
            ('README.md', self._generate_readme, (requirement,))
        ]

        for i, (filename, generate_method, args) in enumerate(file_queue, 1):
            print(f"[DEBUG] 开始生成 .NET 文件 {i}/{len(file_queue)}: {filename}")

            try:
                files[filename] = await generate_method(*args)
                print(f"[DEBUG] 文件 {filename} 生成成功")

                if i < len(file_queue):
                    await asyncio.sleep(3)

            except Exception as e:
                print(f"[ERROR] 生成文件 {filename} 失败: {e}")
                raise

        return files

    async def _generate_project_file(self) -> str:
        prompt = """
请生成 .NET (C#) 项目的 Program.csproj 文件。

要求：
1. .NET 版本：net8.0
2. 依赖包：Microsoft.AspNetCore.Mvc, Microsoft.EntityFrameworkCore, Microsoft.AspNetCore.Authentication.JwtBearer, Npgsql.EntityFrameworkCore
3. 包含必要的依赖和引用

请只返回 XML，不要其他解释。
"""
        return await generate_text(prompt, "你是一位资深的 .NET 工程师，精通项目文件管理。")

    async def _generate_main(self, requirement: str) -> str:
        prompt = f"""
请用 .NET (ASP.NET Core) 为以下需求生成完整的 Program.cs 主程序文件：

需求描述：{requirement}

要求：
1. 创建 Web 应用 builder
2. 配置 CORS
3. 配置 JWT 认证
4. 配置 Entity Framework
5. 使用 PostgreSQL 数据库
6. 代码要有注释，符合 C# 最佳实践

请只返回 C# 代码，不要其他解释。
"""
        return await generate_text(prompt, "你是一位资深的 .NET 工程师，精通 ASP.NET Core 和现代 Web 开发。")

    async def _generate_user_model(self) -> str:
        prompt = """
请生成 User.cs 用户模型文件。

要求：
1. 使用 Entity Framework Core
2. 包含字段：Id, Username, Email, PasswordHash, Role, CreatedAt, UpdatedAt
3. 使用 [Table] 注解指定表名
4. 包含 [Required] 验证特性
5. 包含导航属性
6. 代码要有注释

请只返回 C# 代码，不要其他解释。
"""
        return await generate_text(prompt, "你是一位资深的 .NET 工程师，精通 Entity Framework 数据建模。")

    async def _generate_project_model(self) -> str:
        prompt = """
请生成 Project.cs 项目模型文件。

要求：
1. 使用 Entity Framework Core
2. 包含字段：Id, Name, Description, Status, UserId, CreatedAt, UpdatedAt
3. 与 User 的关系：[Required] public User User
4. 使用 [Table] 注解指定表名
5. 包含验证特性
6. 代码要有注释

请只返回 C# 代码，不要其他解释。
"""
        return await generate_text(prompt, "你是一位资深的 .NET 工程师，精通 Entity Framework 数据建模。")

    async def _generate_controllers(self, requirement: str) -> str:
        prompt = f"""
请为以下需求生成完整的 ProjectsController.cs 控制器文件：

需求描述：{requirement}

要求：
1. 使用 [ApiController] 注解
2. 实现 CRUD 接口（HttpGet, HttpPost, HttpPut, HttpDelete）
3. 所有接口都需要 JWT 认证（除了 HttpGet 列表）
4. 返回 ActionResult 响应
5. 包含请求验证和异常处理
6. 代码要有注释，符合 C# 最佳实践

请只返回 C# 代码，不要其他解释。
"""
        return await generate_text(prompt, "你是一位资深的 .NET 工程师，精通 ASP.NET Core 控制器设计。")

    async def _generate_appsettings(self) -> str:
        prompt = """
请生成 .NET 项目的 appsettings.json 配置文件。

要求：
1. 数据库连接字符串（PostgreSQL）
2. JWT 配置（密钥、过期时间）
3. 日志配置
4. CORS 配置
5. 服务器配置

请只返回 JSON 配置内容，不要其他解释。
"""
        return await generate_text(prompt, "你是一位资深的 .NET 工程师，精通配置管理。")

    async def _generate_readme(self, requirement: str) -> str:
        prompt = f"""
请为以下项目生成完整的 README.md 文档：

需求描述：{requirement}
技术栈：ASP.NET Core + Entity Framework + PostgreSQL

要求：
1. 项目概述
2. 快速开始（安装、运行、访问）
3. 项目结构
4. 环境变量说明
5. API 文档说明
6. 测试说明
7. 使用 Markdown 格式
8. 内容要详细、易懂

请使用 Markdown 格式，专业详细。
"""
        return await generate_text(prompt, "你是一位资深的文档工程师，擅长编写技术文档。")


def get_generator(tech_stack: str) -> TechStackGenerator:
    """根据技术栈获取对应的生成器"""
    generators = {
        "Python": PythonGenerator,
        "Node.js": NodeJSGenerator,
        "Go": GoGenerator,
        "Java": JavaGenerator,
        "PHP": PHPGenerator,
        "Ruby": RubyGenerator,
        ".NET": DotNetGenerator
    }

    generator_class = generators.get(tech_stack, PythonGenerator)
    return generator_class(tech_stack)
