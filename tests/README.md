# MetaGPT 测试文档

## 概述

本目录包含MetaGPT项目的所有测试代码和测试配置。

## 目录结构

```
tests/
├── conftest.py           # Pytest配置和共享fixtures
├── run_tests.py          # 测试运行脚本
├── test_base.py          # 测试基础设施和工具
├── test_integration.py   # 集成测试
├── test_e2e.py          # 端到端测试（待实现）
├── test_performance.py  # 性能测试（待实现）
├── test_unit/          # 单元测试目录
│   ├── test_agents.py
│   ├── test_websocket.py
│   ├── test_database.py
│   └── ...
├── data/               # 测试数据
└── output/             # 测试输出
```

## 运行测试

### 运行所有测试

```bash
python -m pytest tests/
```

### 使用测试脚本

```bash
# 运行所有测试
python tests/run_tests.py

# 运行单元测试
python tests/run_tests.py --type unit

# 运行集成测试
python tests/run_tests.py --type integration

# 详细输出
python tests/run_tests.py -v

# 生成覆盖率报告
python tests/run_tests.py --coverage

# 并行运行
python tests/run_tests.py --parallel
```

### 使用pytest直接运行

```bash
# 运行所有测试
pytest tests/ -v

# 运行特定文件
pytest tests/test_integration.py -v

# 运行特定测试
pytest tests/test_integration.py::TestAgentWorkflowIntegration::test_agent_full_workflow -v

# 运行带有特定marker的测试
pytest tests/ -m integration -v

# 排除慢速测试
pytest tests/ -m "not slow" -v

# 生成覆盖率报告
pytest tests/ --cov=backend --cov-report=html
```

## 测试类型

### 1. 单元测试
- 测试单个函数、类或模块
- 使用mock隔离依赖
- 快速执行

### 2. 集成测试
- 测试多个组件之间的交互
- 使用真实或模拟的数据库、WebSocket等
- 中等执行时间

### 3. 端到端测试
- 测试完整的用户工作流
- 使用真实的浏览器和API
- 较慢执行

### 4. 性能测试
- 测试系统性能指标
- 测量响应时间、吞吐量等
- 用于性能回归检测

## 测试标记

- `@pytest.mark.unit`: 单元测试
- `@pytest.mark.integration`: 集成测试
- `@pytest.mark.e2e`: 端到端测试
- `@pytest.mark.performance`: 性能测试
- `@pytest.mark.slow`: 慢速测试

## 测试工具

### AsyncTestHelper
异步测试辅助类：
- `wait_for_condition()`: 等待条件满足
- `run_with_timeout()`: 带超时运行协程
- `gather_with_exceptions()`: 收集所有结果

### MockResponseBuilder
Mock响应构建器：
- `create_llm_response()`: 创建Mock LLM响应
- `create_error_response()`: 创建Mock错误响应
- `create_document()`: 创建Mock文档

### TestDataManager
测试数据管理器：
- `load_json_test_data()`: 加载JSON测试数据
- `save_json_test_data()`: 保存JSON测试数据

### MockLLMContext
Mock LLM上下文管理器：
- 自动patch LLM调用
- 记录所有调用历史
- 支持自定义响应序列

### MockDatabaseContext
Mock数据库上下文管理器：
- 自动patch数据库操作
- 记录所有数据库操作
- 支持自定义返回数据

## 写测试

### 基本测试

```python
import pytest
from tests.test_base import MockResponseBuilder

def test_example():
    # 准备
    expected = "test"
    
    # 执行
    actual = "test"
    
    # 断言
    assert actual == expected
```

### 异步测试

```python
import pytest
from tests.test_base import AsyncTestHelper

@pytest.mark.asyncio
async def test_async_example():
    # 等待条件
    await AsyncTestHelper.wait_for_condition(
        condition=lambda: True,
        timeout=5.0
    )
```

### 使用Mock

```python
from unittest.mock import Mock, AsyncMock, patch
from tests.test_base import MockLLMContext

def test_with_mock():
    mock_response = MockResponseBuilder.create_llm_response(
        content="Mock response"
    )
    
    with MockLLMContext([mock_response]):
        # 执行测试代码
        pass
```

### 集成测试

```python
import pytest

@pytest.mark.integration
class TestExample:
    @pytest.mark.asyncio
    async def test_integration_example(self, mock_database):
        # 使用mock_database fixture
        pass
```

## 最佳实践

1. **测试隔离**: 每个测试应该独立，不依赖其他测试
2. **使用fixtures**: 复用测试设置和清理代码
3. **mock外部依赖**: 使用mock隔离外部服务（如LLM API）
4. **清晰的测试名称**: 测试名称应该描述测试的内容
5. **Arrange-Act-Assert**: 使用AAA模式组织测试代码
6. **测试边界条件**: 测试正常、边界和异常情况
7. **保持测试快速**: 单元测试应该快速执行
8. **使用描述性的断言**: 使用自定义断言使错误消息更清晰

## 覆盖率目标

- 单元测试覆盖率: ≥ 80%
- 集成测试覆盖率: ≥ 60%
- 整体覆盖率: ≥ 70%

## CI/CD集成

测试将在CI/CD流水线中自动运行：
- 每次提交运行快速测试（单元测试）
- 每次PR运行完整测试套件
- 定期运行性能测试

## 故障排查

### 测试失败

1. 查看详细的错误信息
2. 运行失败的测试并添加 `-v` 获取更多输出
3. 使用 `-s` 查看print输出
4. 使用pdb进行调试: `pytest --pdb`

### Mock问题

1. 确保patch路径正确
2. 检查mock是否正确设置
3. 查看mock调用历史: `mock.call_args_list`

### 异步测试问题

1. 确保使用 `@pytest.mark.asyncio`
2. 确保所有异步操作使用 `await`
3. 检查事件循环是否正确

## 贡献

添加新测试时：
1. 遵循现有的测试结构和命名约定
2. 添加适当的文档和注释
3. 确保测试能够独立运行
4. 更新测试文档

## 参考资料

- [pytest文档](https://docs.pytest.org/)
- [pytest-asyncio文档](https://pytest-asyncio.readthedocs.io/)
- [pytest-cov文档](https://pytest-cov.readthedocs.io/)
- [unittest.mock文档](https://docs.python.org/3/library/unittest.mock.html)
