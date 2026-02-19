@echo off
REM 测试运行脚本 (Windows版本)

echo 开始运行测试...

REM 运行单元测试
echo 1. 运行单元测试...
pytest tests/test_database_repositories.py -v

if %errorlevel% neq 0 (
    echo 单元测试失败！
    exit /b 1
)

REM 运行集成测试
echo 2. 运行集成测试...
pytest tests/test_integration.py -v

if %errorlevel% neq 0 (
    echo 集成测试失败！
    exit /b 1
)

REM 运行性能测试
echo 3. 运行性能测试...
pytest tests/test_performance.py -v -s

if %errorlevel% neq 0 (
    echo 性能测试失败！
    exit /b 1
)

REM 运行所有测试并生成覆盖率报告
echo 4. 生成测试覆盖率报告...
pytest tests/ --cov=agents --cov=database --cov=routes --cov-report=html --cov-report=term

echo 所有测试完成！
echo 覆盖率报告已生成在 htmlcov/ 目录
