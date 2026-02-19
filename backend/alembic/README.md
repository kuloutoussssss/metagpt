# Alembic 数据库迁移

## 概述

使用 Alembic 管理 MetaGPT 的数据库迁移。

## 安装依赖

```bash
pip install alembic sqlalchemy[asyncio] asyncpg
```

## 初始化迁移

如果还没有初始化 Alembic：

```bash
alembic init backend/alembic
```

## 创建迁移

```bash
# 创建新迁移
alembic revision --autogenerate -m "描述迁移内容"

# 创建空迁移
alembic revision -m "描述迁移内容"
```

## 运行迁移

```bash
# 升级到最新版本
alembic upgrade head

# 升级到特定版本
alembic upgrade <revision_id>

# 降级一个版本
alembic downgrade -1

# 降级到特定版本
alembic downgrade <revision_id>

# 显示当前版本
alembic current

# 显示迁移历史
alembic history
```

## 配置

在 `alembic.ini` 中配置数据库URL：

```ini
sqlalchemy.url = postgresql+asyncpg://user:password@localhost/metagpt
```

或使用环境变量：

```python
import os
from backend.config import settings

config.set_main_option("sqlalchemy.url", settings.database_url)
```

## 迁移脚本

迁移脚本位于 `versions/` 目录，命名格式：
```
<revision>_<message>.py
```

例如：`001_create_projects_table.py`

## 最佳实践

1. **迁移前备份数据库**
   ```bash
   pg_dump metagpt > backup.sql
   ```

2. **审查生成的迁移**
   - 检查 `upgrade()` 和 `downgrade()` 函数
   - 确保可以回滚

3. **测试迁移**
   ```bash
   # 在测试数据库上测试
   alembic upgrade head
   alembic downgrade -1
   ```

4. **团队协作**
   - 提交迁移脚本前通知团队
   - 按顺序应用迁移

5. **生产环境**
   - 维护窗口期间执行
   - 使用事务确保原子性

## 常见操作

### 添加新列

```python
def upgrade():
    op.add_column('projects', sa.Column('new_field', sa.String(), nullable=True))

def downgrade():
    op.drop_column('projects', 'new_field')
```

### 创建新表

```python
def upgrade():
    op.create_table(
        'new_table',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('name', sa.String(), nullable=False),
    )

def downgrade():
    op.drop_table('new_table')
```

### 添加索引

```python
def upgrade():
    op.create_index('ix_projects_name', 'projects', ['name'])

def downgrade():
    op.drop_index('ix_projects_name', table_name='projects')
```

## 故障排查

### 迁移失败

```bash
# 查看当前状态
alembic current

# 强制标记版本
alembic stamp <revision_id>

# 修复后继续
alembic upgrade head
```

### 版本冲突

```bash
# 合并冲突的迁移
alembic merge -m "merge migrations" <rev1> <rev2>
```

## 参考资料

- [Alembic 文档](https://alembic.sqlalchemy.org/)
- [SQLAlchemy 文档](https://docs.sqlalchemy.org/)
