@echo off
REM 代码质量检查脚本 (Windows版本)

echo 开始代码质量检查...

REM 检查flake8
echo 1. 运行flake8检查...
flake8 . --count --select=E9,F63,F7,F82 --show-source --statistics
if %errorlevel% neq 0 (
    echo flake8检查失败！
    exit /b 1
)

echo 2. 运行flake8复杂度检查...
flake8 . --count --max-complexity=10 --max-line-length=120 --statistics

REM 检查pylint
echo 3. 运行pylint检查...
pylint agents/ database/ routes/ --rcfile=.pylintrc --exit-zero

REM 检查mypy
echo 4. 运行mypy类型检查...
mypy agents/ database/ routes/ --config-file=mypy.ini --ignore-missing-imports

echo 代码质量检查完成！
