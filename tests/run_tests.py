"""
测试运行脚本
便捷运行各种测试
"""

import subprocess
import sys
import argparse
from pathlib import Path


def run_tests(
    test_type: str = "all",
    verbose: bool = False,
    coverage: bool = False,
    parallel: bool = False,
    marker: str = None
):
    """
    运行测试
    
    Args:
        test_type: 测试类型 (all, unit, integration, e2e, performance)
        verbose: 详细输出
        coverage: 生成覆盖率报告
        parallel: 并行运行测试
        marker: pytest marker
    """
    # 基础命令
    cmd = ["python", "-m", "pytest"]
    
    # 添加参数
    if verbose:
        cmd.append("-v")
    else:
        cmd.append("-q")
    
    # 添加覆盖率
    if coverage:
        cmd.extend([
            "--cov=backend",
            "--cov-report=html",
            "--cov-report=term-missing"
        ])
    
    # 添加并行
    if parallel:
        cmd.extend(["-n", "auto"])
    
    # 添加测试类型
    if test_type == "unit":
        cmd.extend(["-m", "unit", "tests/test_*.py"])
    elif test_type == "integration":
        cmd.extend(["-m", "integration", "tests/test_integration.py"])
    elif test_type == "e2e":
        cmd.extend(["-m", "e2e", "tests/test_e2e.py"])
    elif test_type == "performance":
        cmd.extend(["-m", "performance", "tests/test_performance.py"])
    else:
        cmd.append("tests/")
    
    # 添加marker
    if marker:
        cmd.extend(["-m", marker])
    
    # 运行命令
    print(f"Running: {' '.join(cmd)}")
    result = subprocess.run(cmd, cwd=Path(__file__).parent.parent)
    return result.returncode


def main():
    parser = argparse.ArgumentParser(description="运行MetaGPT测试")
    parser.add_argument(
        "--type",
        choices=["all", "unit", "integration", "e2e", "performance"],
        default="all",
        help="测试类型"
    )
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="详细输出"
    )
    parser.add_argument(
        "-c", "--coverage",
        action="store_true",
        help="生成覆盖率报告"
    )
    parser.add_argument(
        "-p", "--parallel",
        action="store_true",
        help="并行运行测试"
    )
    parser.add_argument(
        "-m", "--marker",
        help="pytest marker"
    )
    
    args = parser.parse_args()
    
    return run_tests(
        test_type=args.type,
        verbose=args.verbose,
        coverage=args.coverage,
        parallel=args.parallel,
        marker=args.marker
    )


if __name__ == "__main__":
    sys.exit(main())
