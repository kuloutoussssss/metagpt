"""
文件完整性检查器
用于验证生成的文件是否完整，并在不完整时触发补充生成
"""

import os
import re
from typing import Dict, List, Optional, Tuple
from pathlib import Path


class FileIntegrityChecker:
    """文件完整性检查器"""

    def __init__(self):
        """初始化检查器"""
        # 定义不同类型文件的完整性检查规则
        self.check_rules = {
            ".py": self._check_python_file,
            ".md": self._check_markdown_file,
            ".js": self._check_javascript_file,
            ".ts": self._check_typescript_file,
            ".json": self._check_json_file,
            ".txt": self._check_text_file,
        }

    def check_file(self, file_path: str) -> Tuple[bool, List[str]]:
        """检查文件完整性
        
        Args:
            file_path: 文件路径
            
        Returns:
            (是否完整, 问题列表)
        """
        if not os.path.exists(file_path):
            return False, [f"文件不存在: {file_path}"]
        
        # 获取文件扩展名
        ext = os.path.splitext(file_path)[1].lower()
        
        # 根据文件类型选择检查方法
        check_func = self.check_rules.get(ext, self._check_text_file)
        
        # 读取文件内容
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()
        
        # 检查完整性
        is_complete, issues = check_func(content, file_path)
        
        # 检查是否有未完成的标记
        if "[待继续]" in content:
            is_complete = False
            issues.append("文件包含'[待继续]'标记，内容可能未完成")
        
        return is_complete, issues

    def _check_python_file(self, content: str, file_path: str) -> Tuple[bool, List[str]]:
        """检查Python文件完整性"""
        issues = []
        
        # 检查基本语法结构
        if not content.strip():
            issues.append("文件内容为空")
            return False, issues
        
        # 检查是否有未闭合的括号
        open_parentheses = content.count("(") - content.count(")")
        open_brackets = content.count("[") - content.count("]")
        open_braces = content.count("{") - content.count("}")
        
        if open_parentheses != 0:
            issues.append(f"未闭合的括号: 圆括号差 {open_parentheses} 个")
        if open_brackets != 0:
            issues.append(f"未闭合的括号: 方括号差 {open_brackets} 个")
        if open_braces != 0:
            issues.append(f"未闭合的括号: 花括号差 {open_braces} 个")
        
        # 检查是否有未闭合的字符串
        single_quotes = len(re.findall(r"(?<!\\)'", content))
        double_quotes = len(re.findall(r'(?<!\\)"', content))
        
        if single_quotes % 2 != 0:
            issues.append("可能存在未闭合的单引号字符串")
        if double_quotes % 2 != 0:
            issues.append("可能存在未闭合的双引号字符串")
        
        # 检查文件长度
        if len(content) < 100:
            issues.append("文件内容过短，可能不完整")
        
        return len(issues) == 0, issues

    def _check_markdown_file(self, content: str, file_path: str) -> Tuple[bool, List[str]]:
        """检查Markdown文件完整性"""
        issues = []
        
        # 检查基本结构
        if not content.strip():
            issues.append("文件内容为空")
            return False, issues
        
        # 检查标题结构
        if not re.search(r"^#+\s+", content, re.MULTILINE):
            issues.append("缺少标题结构")
        
        # 检查是否有未完成的代码块
        code_blocks = re.findall(r"```[\w]*", content)
        if len(code_blocks) % 2 != 0:
            issues.append("存在未闭合的代码块标记")
        
        # 检查文件长度
        if len(content) < 100:
            issues.append("文件内容过短，可能不完整")
        
        return len(issues) == 0, issues

    def _check_javascript_file(self, content: str, file_path: str) -> Tuple[bool, List[str]]:
        """检查JavaScript文件完整性"""
        issues = []
        
        # 检查基本语法结构
        if not content.strip():
            issues.append("文件内容为空")
            return False, issues
        
        # 检查是否有未闭合的括号
        open_parentheses = content.count("(") - content.count(")")
        open_brackets = content.count("[") - content.count("]")
        open_braces = content.count("{") - content.count("}")
        
        if open_parentheses != 0:
            issues.append(f"未闭合的括号: 圆括号差 {open_parentheses} 个")
        if open_brackets != 0:
            issues.append(f"未闭合的括号: 方括号差 {open_brackets} 个")
        if open_braces != 0:
            issues.append(f"未闭合的括号: 花括号差 {open_braces} 个")
        
        # 检查文件长度
        if len(content) < 100:
            issues.append("文件内容过短，可能不完整")
        
        return len(issues) == 0, issues

    def _check_typescript_file(self, content: str, file_path: str) -> Tuple[bool, List[str]]:
        """检查TypeScript文件完整性"""
        # TypeScript与JavaScript的检查类似
        return self._check_javascript_file(content, file_path)

    def _check_json_file(self, content: str, file_path: str) -> Tuple[bool, List[str]]:
        """检查JSON文件完整性"""
        issues = []
        
        # 检查基本结构
        if not content.strip():
            issues.append("文件内容为空")
            return False, issues
        
        # 尝试解析JSON
        try:
            import json
            json.loads(content)
        except json.JSONDecodeError as e:
            issues.append(f"JSON格式错误: {str(e)}")
        
        return len(issues) == 0, issues

    def _check_text_file(self, content: str, file_path: str) -> Tuple[bool, List[str]]:
        """检查文本文件完整性"""
        issues = []
        
        # 检查基本结构
        if not content.strip():
            issues.append("文件内容为空")
            return False, issues
        
        # 检查文件长度
        if len(content) < 50:
            issues.append("文件内容过短，可能不完整")
        
        return len(issues) == 0, issues

    def check_directory(self, directory: str) -> Dict[str, Tuple[bool, List[str]]]:
        """检查目录中所有文件的完整性
        
        Args:
            directory: 目录路径
            
        Returns:
            文件路径到完整性检查结果的映射
        """
        results = {}
        
        for root, _, files in os.walk(directory):
            for file in files:
                file_path = os.path.join(root, file)
                results[file_path] = self.check_file(file_path)
        
        return results


# 全局实例
_global_checker: Optional[FileIntegrityChecker] = None


def get_file_integrity_checker() -> FileIntegrityChecker:
    """获取全局文件完整性检查器"""
    global _global_checker
    if _global_checker is None:
        _global_checker = FileIntegrityChecker()
    return _global_checker