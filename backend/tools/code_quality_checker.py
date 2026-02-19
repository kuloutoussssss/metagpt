"""
代码质量检查工具
集成 ESLint, Pylint, SonarQube 等代码质量工具
"""

import subprocess
import json
import os
from pathlib import Path
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from enum import Enum


class Severity(Enum):
    """问题严重程度"""
    ERROR = "error"
    WARNING = "warning"
    INFO = "info"
    SUGGESTION = "suggestion"


@dataclass
class CodeIssue:
    """代码问题"""
    file_path: str
    line: int
    column: int
    severity: Severity
    rule_id: str
    message: str
    source: str  # eslint, pylint, etc.


@dataclass
class QualityReport:
    """质量报告"""
    total_issues: int = 0
    error_count: int = 0
    warning_count: int = 0
    info_count: int = 0
    issues: List[CodeIssue] = field(default_factory=list)
    summary: Dict[str, Any] = field(default_factory=dict)
    
    def add_issue(self, issue: CodeIssue) -> None:
        """添加问题"""
        self.issues.append(issue)
        self.total_issues += 1
        
        if issue.severity == Severity.ERROR:
            self.error_count += 1
        elif issue.severity == Severity.WARNING:
            self.warning_count += 1
        else:
            self.info_count += 1


class CodeQualityChecker:
    """代码质量检查器"""
    
    def __init__(
        self,
        project_root: str = ".",
        python_files: List[str] = None,
        javascript_files: List[str] = None
    ):
        self.project_root = Path(project_root)
        self.python_files = python_files or ["backend/**/*.py"]
        self.javascript_files = javascript_files or ["frontend/**/*.{js,jsx,ts,tsx}"]
    
    def check_all(self) -> QualityReport:
        """运行所有检查"""
        report = QualityReport()
        
        # Python 检查
        py_report = self.check_python()
        report.issues.extend(py_report.issues)
        report.error_count += py_report.error_count
        report.warning_count += py_report.warning_count
        report.info_count += py_report.info_count
        
        # JavaScript 检查
        js_report = self.check_javascript()
        report.issues.extend(js_report.issues)
        report.error_count += js_report.error_count
        report.warning_count += js_report.warning_count
        report.info_count += js_report.info_count
        
        # 计算总数
        report.total_issues = len(report.issues)
        
        # 生成摘要
        report.summary = self._generate_summary(report)
        
        return report
    
    def check_python(self) -> QualityReport:
        """检查 Python 代码"""
        report = QualityReport()
        
        # 运行 Pylint
        pylint_issues = self._run_pylint()
        for issue in pylint_issues:
            report.add_issue(issue)
        
        # 运行 flake8 (如果可用)
        flake8_issues = self._run_flake8()
        for issue in flake8_issues:
            report.add_issue(issue)
        
        return report
    
    def check_javascript(self) -> QualityReport:
        """检查 JavaScript/TypeScript 代码"""
        report = QualityReport()
        
        # 运行 ESLint
        eslint_issues = self._run_eslint()
        for issue in eslint_issues:
            report.add_issue(issue)
        
        return report
    
    def _run_pylint(self) -> List[CodeIssue]:
        """运行 Pylint"""
        issues = []
        
        try:
            cmd = ["pylint", "--output-format=json", *self.python_files]
            result = subprocess.run(
                cmd,
                cwd=self.project_root,
                capture_output=True,
                text=True,
                timeout=300
            )
            
            if result.stdout:
                data = json.loads(result.stdout)
                for item in data:
                    severity = self._map_pylint_severity(item["type"])
                    issues.append(CodeIssue(
                        file_path=item["path"],
                        line=item["line"],
                        column=item["column"],
                        severity=severity,
                        rule_id=item["message-id"],
                        message=item["message"],
                        source="pylint"
                    ))
        except FileNotFoundError:
            print("Pylint not found. Install with: pip install pylint")
        except subprocess.TimeoutExpired:
            print("Pylint timed out")
        except Exception as e:
            print(f"Pylint error: {e}")
        
        return issues
    
    def _run_flake8(self) -> List[CodeIssue]:
        """运行 flake8"""
        issues = []
        
        try:
            cmd = ["flake8", "--format=json", *self.python_files]
            result = subprocess.run(
                cmd,
                cwd=self.project_root,
                capture_output=True,
                text=True,
                timeout=300
            )
            
            if result.stdout:
                data = json.loads(result.stdout)
                for item in data:
                    severity = Severity.WARNING if item.get("text", "").startswith("W") else Severity.ERROR
                    issues.append(CodeIssue(
                        file_path=item["filename"],
                        line=item["line_number"],
                        column=item["column_number"],
                        severity=severity,
                        rule_id=item.get("code", "FLAKE8"),
                        message=item.get("text", ""),
                        source="flake8"
                    ))
        except FileNotFoundError:
            pass  # flake8 可选
        except Exception as e:
            print(f"Flake8 error: {e}")
        
        return issues
    
    def _run_eslint(self) -> List[CodeIssue]:
        """运行 ESLint"""
        issues = []
        
        try:
            # 检查 ESLint 是否在 node_modules 中
            eslint_path = self.project_root / "frontend" / "node_modules" / ".bin" / "eslint"
            if not eslint_path.exists():
                eslint_path = Path("npx").resolve()
            
            cmd = [str(eslint_path), "--format=json", *self.javascript_files]
            result = subprocess.run(
                cmd,
                cwd=self.project_root,
                capture_output=True,
                text=True,
                timeout=300,
                env={**os.environ, "NODE_OPTIONS": "--max-old-space-size=4096"}
            )
            
            if result.stdout:
                data = json.loads(result.stdout)
                for item in data:
                    for msg in item.get("messages", []):
                        severity = self._map_eslint_severity(msg.get("severity", 1))
                        issues.append(CodeIssue(
                            file_path=item["filePath"],
                            line=msg.get("line", 0),
                            column=msg.get("column", 0),
                            severity=severity,
                            rule_id=msg.get("ruleId", "unknown"),
                            message=msg.get("message", ""),
                            source="eslint"
                        ))
        except FileNotFoundError:
            print("ESLint not found. Run: cd frontend && npm install")
        except subprocess.TimeoutExpired:
            print("ESLint timed out")
        except Exception as e:
            print(f"ESLint error: {e}")
        
        return issues
    
    def _map_pylint_severity(self, pylint_type: str) -> Severity:
        """映射 Pylint 严重程度"""
        if pylint_type in ["error", "fatal"]:
            return Severity.ERROR
        elif pylint_type == "warning":
            return Severity.WARNING
        elif pylint_type == "convention":
            return Severity.INFO
        else:
            return Severity.SUGGESTION
    
    def _map_eslint_severity(self, eslint_severity: int) -> Severity:
        """映射 ESLint 严重程度"""
        if eslint_severity == 2:
            return Severity.ERROR
        elif eslint_severity == 1:
            return Severity.WARNING
        else:
            return Severity.INFO
    
    def _generate_summary(self, report: QualityReport) -> Dict[str, Any]:
        """生成摘要"""
        # 按文件统计
        files = {}
        for issue in report.issues:
            file_path = issue.file_path
            if file_path not in files:
                files[file_path] = {
                    "errors": 0,
                    "warnings": 0,
                    "info": 0,
                    "total": 0
                }
            
            files[file_path]["total"] += 1
            if issue.severity == Severity.ERROR:
                files[file_path]["errors"] += 1
            elif issue.severity == Severity.WARNING:
                files[file_path]["warnings"] += 1
            else:
                files[file_path]["info"] += 1
        
        # 按规则统计
        rules = {}
        for issue in report.issues:
            rule_id = issue.rule_id
            if rule_id not in rules:
                rules[rule_id] = {
                    "count": 0,
                    "severity": issue.severity.value,
                    "files": set()
                }
            rules[rule_id]["count"] += 1
            rules[rule_id]["files"].add(issue.file_path)
        
        # 转换 set 为 list
        for rule in rules.values():
            rule["files"] = list(rule["files"])
        
        return {
            "total_files": len(files),
            "files": files,
            "top_rules": sorted(
                rules.items(),
                key=lambda x: x[1]["count"],
                reverse=True
            )[:10],
            "severity_distribution": {
                "error": report.error_count,
                "warning": report.warning_count,
                "info": report.info_count
            }
        }
    
    def print_report(self, report: QualityReport) -> None:
        """打印报告"""
        print("\n" + "=" * 60)
        print("Code Quality Report")
        print("=" * 60)
        print(f"\nTotal Issues: {report.total_issues}")
        print(f"  Errors:   {report.error_count}")
        print(f"  Warnings: {report.warning_count}")
        print(f"  Info:     {report.info_count}")
        
        print(f"\nFiles with Issues: {len(report.summary.get('files', {}))}")
        
        print("\nTop Issues by Rule:")
        for rule_id, info in report.summary.get("top_rules", [])[:5]:
            print(f"  {rule_id}: {info['count']} ({info['severity']})")
        
        if report.error_count > 0:
            print("\n🔴 Critical Errors:")
            for issue in report.issues[:10]:
                if issue.severity == Severity.ERROR:
                    print(f"  {issue.file_path}:{issue.line}:{issue.column}")
                    print(f"    {issue.message} ({issue.rule_id})")


def check_quality(project_root: str = ".", fix: bool = False) -> None:
    """
    检查代码质量
    
    Args:
        project_root: 项目根目录
        fix: 是否自动修复
    """
    checker = CodeQualityChecker(project_root)
    report = checker.check_all()
    checker.print_report(report)
    
    # 尝试自动修复
    if fix:
        print("\nAttempting auto-fix...")
        try:
            subprocess.run(["npm", "run", "lint:fix"], cwd=f"{project_root}/frontend")
            subprocess.run(["black", "."], cwd=project_root)
            print("Auto-fix completed. Run again to see updated results.")
        except Exception as e:
            print(f"Auto-fix failed: {e}")


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="代码质量检查工具")
    parser.add_argument("--path", "-p", default=".", help="项目路径")
    parser.add_argument("--fix", "-f", action="store_true", help="自动修复")
    
    args = parser.parse_args()
    
    check_quality(args.path, args.fix)
