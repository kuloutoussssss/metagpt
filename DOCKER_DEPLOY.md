# MetaGPT 单容器部署指南

## 📋 概述

本项目采用 **单容器部署架构**，将前端和后端打包到一个Docker容器中，通过外部已有的Redis容器提供缓存服务。

### 架构说明

```
┌─────────────────────────────────────┐
│        MetaGPT Container           │
│  ┌──────────────┐  ┌────────────┐ │
│  │   Frontend   │  │   Backend  │ │
│  │ (React/Nginx)│  │  (FastAPI) │ │
│  └──────────────┘  └────────────┘ │
│         ↓              ↓           │
│   /static/index.html /api/*       │
│  检查点会议系统  缓存机制         │
└─────────────────────────────────────┘
                ↓
┌─────────────────────────────────────┐
│      Redis Container (外部)         │
│         :6379                        │
└─────────────────────────────────────┘
```

### 新增功能

- ✅ **检查点会议系统** - 按项目阶段自动召开会议
- ✅ **会议缓存机制** - 减少token消耗，提升效率
- ✅ **补开会议功能** - 确保所有关键会议在项目结束前召开
- ✅ **阶段跟踪** - 智能识别项目阶段并触发相应会议

### 优势

- ✅ **简化部署**：只需一个容器
- ✅ **降低资源消耗**：共享进程空间 + 缓存优化
- ✅ **快速启动**：减少容器编排时间
- ✅ **易于管理**：单一服务，单一日志
- ✅ **减少网络开销**：前后端在同一容器内
- ✅ **智能会议**：自动按阶段召开，无需手动触发

---

## 🚀 快速开始

### 前置要求

- Docker 20.10+
- Docker Compose 1.29+
- Redis 容器（外部）
- 至少 2GB 内存，推荐 4GB

### 环境配置

创建 `.env` 文件：

```bash
# LLM 配置
OPENAI_API_KEY=your-openai-api-key
OPENAI_API_BASE=https://api.openai.com/v1
OPENAI_MODELS=gpt-3.5-turbo

# DeepSeek 配置（备用）
DEEPSEEK_API_KEY=your-deepseek-api-key
DEEPSEEK_API_BASE=https://api.deepseek.com/v1
DEEPSEEK_MODELS=deepseek-chat

# Redis 配置
REDIS_HOST=redis
REDIS_PORT=6379
REDIS_PASSWORD=

# CORS 配置
ALLOWED_ORIGINS=http://localhost:8000,http://localhost

# 会议系统配置（新增）
MEETING_INTERVAL=180              # 会议检查间隔（秒）
MEETING_CACHE_TTL=120            # 会议缓存有效期（秒）
ENABLE_MEETING_MAKEUP=true       # 是否启用补开会议
```

### 启动服务

**方式1：使用部署脚本**

Windows:
```cmd
docker-deploy.bat
```

Linux/Mac:
```bash
chmod +x docker-deploy.sh
./docker-deploy.sh
```

**方式2：直接使用docker-compose**

```bash
# 启动服务
docker-compose up -d

# 查看日志
docker-compose logs -f metagpt

# 停止服务
docker-compose down
```

### 访问应用

- **前端界面**: http://localhost:8000/static/
- **后端API**: http://localhost:8000/api/
- **API文档**: http://localhost:8000/docs
- **健康检查**: http://localhost:8000/api/health

---

## 🔧 配置说明

### 端口映射

| 服务 | 容器端口 | 宿主机端口 |
|------|---------|-----------|
| MetaGPT | 8000 | 8000 |
| Redis | 6379 | 6379 |

### 数据持久化

| 宿主机目录 | 容器目录 | 说明 |
|----------|---------|------|
| `./projects` | `/app/projects` | 生成的项目文件 |
| `./data` | `/app/data` | 数据库文件 |
| `./logs` | `/app/logs` | 应用日志 |

### 环境变量

| 变量名 | 默认值 | 说明 |
|--------|--------|------|
| `REDIS_HOST` | `redis` | Redis主机地址 |
| `REDIS_PORT` | `6379` | Redis端口 |
| `REDIS_PASSWORD` | `""` | Redis密码 |
| `OPENAI_API_KEY` | - | OpenAI API密钥 |
| `OPENAI_API_BASE` | `https://api.openai.com/v1` | OpenAI API地址 |
| `OPENAI_MODELS` | `gpt-3.5-turbo` | 使用的模型 |
| `ALLOWED_ORIGINS` | `http://localhost:8000,http://localhost` | CORS允许的源 |
| `MEETING_INTERVAL` | `180` | 会议检查间隔（秒） |
| `MEETING_CACHE_TTL` | `120` | 会议缓存有效期（秒） |
| `ENABLE_MEETING_MAKEUP` | `true` | 是否启用补开会议 |

### 会议系统配置

会议系统会自动根据项目阶段召开以下会议：

| 阶段 | 会议类型 | 冷却时间 | 说明 |
|------|---------|---------|------|
| 需求阶段 | requirement_review | 120秒 | 需求确认与对齐 |
| 架构阶段 | architecture_review | 120秒 | 技术架构评审 |
| 开发阶段 | development_sync | 120秒 | 开发进度同步 |
| 测试阶段 | testing_review | 120秒 | 测试结果评审 |
| 项目结束 | final | - | 项目最终复盘 |

---

## 📊 部署脚本说明

### Windows (docker-deploy.bat)

| 选项 | 功能 |
|------|------|
| 1 | 启动服务 |
| 2 | 停止服务 |
| 3 | 重启服务 |
| 4 | 查看日志 |
| 5 | 查看服务状态 |
| 6 | 进入容器 shell |
| 7 | 重新构建镜像 |
| 8 | 清理所有数据 |

### Linux/Mac (docker-deploy.sh)

功能与Windows脚本相同。

---

## 🔍 故障排查

### 容器无法启动

```bash
# 查看容器日志
docker-compose logs metagpt

# 检查容器状态
docker-compose ps

# 查看详细信息
docker inspect metagpt-app
```

### 无法访问前端

```bash
# 检查前端构建产物
docker-compose exec metagpt ls -la /app/frontend/dist

# 重新构建镜像
docker-compose build --no-cache
docker-compose up -d
```

### Redis连接失败

```bash
# 测试Redis连接
docker-compose exec metagpt python -c "
import redis
r = redis.Redis(host='redis', port=6379, decode_responses=True)
print(r.ping())
"

# 检查Redis状态
docker-compose logs redis
```

### 健康检查失败

```bash
# 手动健康检查
docker-compose exec metagpt python -c "
import requests
r = requests.get('http://localhost:8000/api/health')
print(r.json())
"

# 查看后端日志
docker-compose logs metagpt | grep -i error
```

### 会议系统问题

```bash
# 查看会议日志
docker-compose logs metagpt | grep -i "checkpoint\|meeting"

# 检查缓存使用
docker-compose exec metagpt python -c "
from backend.websocket.connection import _status_summary_cache, _artifacts_cache
print(f'Status cache items: {len(_status_summary_cache)}')
print(f'Artifacts cache items: {len(_artifacts_cache)}')
"
```

---

## 📈 性能优化

### 1. 减小镜像大小

```dockerfile
# 使用多阶段构建
FROM node:18-alpine AS frontend-builder
FROM python:3.11-slim AS backend

# 清理缓存
RUN apt-get clean && rm -rf /var/lib/apt/lists/*
```

### 2. 优化构建速度

```bash
# 使用BuildKit
export DOCKER_BUILDKIT=1

# 并行构建层
docker-compose build --parallel
```

### 3. 资源限制

`docker-compose.yml` 已配置默认资源限制：

```yaml
deploy:
  resources:
    limits:
      cpus: '2.0'
      memory: 4G
    reservations:
      cpus: '1.0'
      memory: 2G
```

### 4. 会议系统优化

调整 `.env` 中的会议参数：

```bash
# 减少会议频率（增加间隔）
MEETING_INTERVAL=300  # 5分钟

# 延长缓存时间（减少token消耗）
MEETING_CACHE_TTL=300  # 5分钟

# 禁用补开会议（节省资源）
ENABLE_MEETING_MAKEUP=false
```

---

## 🔒 安全建议

### 1. 使用非root用户

```dockerfile
# 创建应用用户
RUN useradd -m -u 1000 appuser && \
    chown -R appuser:appuser /app
USER appuser
```

### 2. 限制网络访问

```yaml
networks:
  metagpt-network:
    driver: bridge
    internal: true  # 禁止访问外网（如需要）
```

### 3. 设置Redis密码

```bash
REDIS_PASSWORD=your-strong-password
```

### 4. 使用HTTPS

使用反向代理（如Nginx）启用SSL：

```nginx
server {
    listen 443 ssl;
    ssl_certificate /path/to/cert.pem;
    ssl_certificate_key /path/to/key.pem;

    location / {
        proxy_pass http://localhost:8000;
    }
}
```

---

## 🔄 更新与升级

### 更新镜像

```bash
# 拉取最新代码
git pull

# 重新构建
docker-compose build --no-cache

# 重启服务
docker-compose up -d
```

### 数据备份

```bash
# 备份项目文件
tar -czf projects-backup-$(date +%Y%m%d).tar.gz ./projects

# 备份数据库
docker-compose exec redis redis-cli --rdb /data/backup.rdb
docker cp metagpt-redis:/data/backup.rdb ./redis-backup-$(date +%Y%m%d).rdb
```

---

## 📚 更多信息

- [Docker官方文档](https://docs.docker.com/)
- [Docker Compose文档](https://docs.docker.com/compose/)
- [FastAPI文档](https://fastapi.tiangolo.com/)
- [项目README](./README.md)
- [会议系统说明](./AUTOMATED_MEETINGS.md)

---

## 🆘 获取帮助

如遇到问题，请：

1. 查看日志: `docker-compose logs metagpt`
2. 检查配置: `docker-compose config`
3. 提交Issue: [项目GitHub](https://github.com/your-org/metagpt)

---

**Happy Coding! 🚀**
