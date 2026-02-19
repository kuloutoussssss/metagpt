#!/bin/bash
# 测试运行脚本

echo "开始运行测试..."

# 运行单元测试
echo "1. 运行单元测试..."
pytest tests/test_database_repositories.py -v

if [ $? -ne 0 ]; then
    echo "单元测试失败！"
    exit 1
fi

# 运行集成测试
echo "2. 运行集成测试..."
pytest tests/test_integration.py -v

if [ $? -ne 0 ]; then
    echo "集成测试失败！"
    exit 1
fi

# 运行性能测试
echo "3. 运行性能测试..."
pytest tests/test_performance.py -v -s

if [ $? -ne 0 ]; then
    echo "性能测试失败！"
    exit 1
fi

# 运行所有测试并生成覆盖率报告
echo "4. 生成测试覆盖率报告..."
pytest tests/ --cov=agents --cov=database --cov=routes --cov-report=html --cov-report=term

echo "所有测试完成！"
echo "覆盖率报告已生成在 htmlcov/ 目录"
