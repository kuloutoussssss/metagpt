#!/usr/bin/env python3
"""测试技术栈生成器是否正确工作"""

import asyncio
import sys
from pathlib import Path

# 添加backend目录到路径
sys.path.insert(0, str(Path(__file__).parent))

from agents.tech_stack_generators import get_generator, PythonGenerator, GoGenerator, NodeJSGenerator


async def test_generator(tech_stack: str):
    """测试指定技术栈的生成器"""
    print(f"\n{'='*60}")
    print(f"测试技术栈: {tech_stack}")
    print(f"{'='*60}")

    generator = get_generator(tech_stack)
    print(f"生成器类型: {generator.__class__.__name__}")
    print(f"技术栈: {generator.tech_stack}")

    # 测试生成文件（只生成README，避免大量API调用）
    files = {}
    try:
        # 只生成README文件来测试
        readme_content = await generator._generate_readme("测试项目需求")
        files['README.md'] = readme_content
        print(f"✓ 成功生成 README.md (长度: {len(readme_content)} 字符)")
    except Exception as e:
        print(f"✗ 生成失败: {e}")
        return False

    return True


async def main():
    """主测试函数"""
    tech_stacks = ["Python", "Go", "Node.js", "Java", ".NET"]

    results = {}
    for stack in tech_stacks:
        try:
            success = await test_generator(stack)
            results[stack] = success
        except Exception as e:
            print(f"✗ 测试 {stack} 时出错: {e}")
            results[stack] = False

    # 打印结果汇总
    print(f"\n{'='*60}")
    print("测试结果汇总:")
    print(f"{'='*60}")
    for stack, success in results.items():
        status = "✓ 成功" if success else "✗ 失败"
        print(f"{stack:15} : {status}")


if __name__ == "__main__":
    asyncio.run(main())
