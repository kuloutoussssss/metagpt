"""
代码编辑器路由
提供 Monaco 代码编辑器的后端支持
"""

import logging
from fastapi import APIRouter, HTTPException, status
from fastapi.responses import JSONResponse
from typing import Dict, List, Optional
import os
from pathlib import Path

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/code-editor", tags=["code-editor"])


# ========== 代码补全和诊断 ==========

@router.get("/languages")
async def get_supported_languages():
    """
    获取支持的编程语言列表

    Returns:
        支持的语言列表
    """
    languages = [
        {"id": "python", "label": "Python", "extensions": [".py"]},
        {"id": "javascript", "label": "JavaScript", "extensions": [".js", ".jsx"]},
        {"id": "typescript", "label": "TypeScript", "extensions": [".ts", ".tsx"]},
        {"id": "java", "label": "Java", "extensions": [".java"]},
        {"id": "go", "label": "Go", "extensions": [".go"]},
        {"id": "rust", "label": "Rust", "extensions": [".rs"]},
        {"id": "cpp", "label": "C++", "extensions": [".cpp", ".cc", ".h", ".hpp"]},
        {"id": "csharp", "label": "C#", "extensions": [".cs"]},
        {"id": "php", "label": "PHP", "extensions": [".php"]},
        {"id": "ruby", "label": "Ruby", "extensions": [".rb"]},
        {"id": "html", "label": "HTML", "extensions": [".html", ".htm"]},
        {"id": "css", "label": "CSS", "extensions": [".css", ".scss", ".sass"]},
        {"id": "json", "label": "JSON", "extensions": [".json"]},
        {"id": "yaml", "label": "YAML", "extensions": [".yaml", ".yml"]},
        {"id": "markdown", "label": "Markdown", "extensions": [".md"]},
        {"id": "sql", "label": "SQL", "extensions": [".sql"]},
        {"id": "bash", "label": "Bash", "extensions": [".sh", ".bash"]},
        {"id": "dockerfile", "label": "Dockerfile", "extensions": ["Dockerfile"]},
        {"id": "xml", "label": "XML", "extensions": [".xml"]},
    ]

    return {
        "status": "success",
        "languages": languages
    }


@router.get("/themes")
async def get_supported_themes():
    """
    获取支持的主题列表

    Returns:
        支持的主题列表
    """
    themes = [
        {"id": "vs", "label": "VS Light"},
        {"id": "vs-dark", "label": "VS Dark"},
        {"id": "hc-black", "label": "High Contrast Black"},
        {"id": "monokai", "label": "Monokai"},
        {"id": "solarized-dark", "label": "Solarized Dark"},
        {"id": "solarized-light", "label": "Solarized Light"},
        {"id": "one-dark-pro", "label": "One Dark Pro"},
        {"id": "github-light", "label": "GitHub Light"},
        {"id": "github-dark", "label": "GitHub Dark"},
    ]

    return {
        "status": "success",
        "themes": themes
    }


@router.post("/format")
async def format_code(request: dict):
    """
    格式化代码

    Args:
        request: {
            "code": str,
            "language": str,
            "options": dict (可选）
        }

    Returns:
        格式化后的代码
    """
    code = request.get("code", "")
    language = request.get("language", "text")
    options = request.get("options", {})

    if not code:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="代码不能为空"
        )

    try:
        # 这里可以集成代码格式化工具（如 black, prettier 等）
        # 简化处理，直接返回原代码
        formatted_code = code

        return {
            "status": "success",
            "formatted_code": formatted_code,
            "language": language
        }
    except Exception as e:
        logger.error(f"[代码编辑器] 格式化代码失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"格式化失败: {str(e)}"
        )


@router.post("/validate")
async def validate_code(request: dict):
    """
    验证代码语法

    Args:
        request: {
            "code": str,
            "language": str
        }

    Returns:
        验证结果和错误信息
    """
    code = request.get("code", "")
    language = request.get("language", "text")

    if not code:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="代码不能为空"
        )

    try:
        errors = []

        # 简化处理，可以集成实际的语法检查工具
        if language == "python":
            try:
                compile(code, '<string>', 'exec')
            except SyntaxError as e:
                errors.append({
                    "line": e.lineno,
                    "column": e.offset or 0,
                    "message": str(e.msg),
                    "severity": "error"
                })

        return {
            "status": "success",
            "valid": len(errors) == 0,
            "errors": errors
        }
    except Exception as e:
        logger.error(f"[代码编辑器] 验证代码失败: {e}")
        return {
            "status": "success",
            "valid": False,
            "errors": [{
                "message": f"验证失败: {str(e)}",
                "severity": "error"
            }]
        }


@router.post("/autocomplete")
async def get_code_completions(request: dict):
    """
    获取代码补全建议

    Args:
        request: {
            "code": str,
            "position": {"line": int, "column": int},
            "language": str
        }

    Returns:
        补全建议列表
    """
    code = request.get("code", "")
    position = request.get("position", {"line": 0, "column": 0})
    language = request.get("language", "text")

    try:
        # 这里可以集成 LLM 进行智能补全
        # 简化处理，返回空列表
        suggestions = []

        # Python 特定补全
        if language == "python":
            common_keywords = [
                "def ", "class ", "import ", "from ",
                "if ", "else:", "elif ", "for ",
                "while ", "try:", "except ",
                "return ", "yield ", "with ", "as "
            ]
            suggestions = [
                {
                    "label": keyword,
                    "kind": "keyword",
                    "insertText": keyword,
                    "detail": "Python keyword"
                }
                for keyword in common_keywords
            ]

        return {
            "status": "success",
            "suggestions": suggestions
        }
    except Exception as e:
        logger.error(f"[代码编辑器] 获取补全失败: {e}")
        return {
            "status": "success",
            "suggestions": []
        }


# ========== 文件操作 ==========

@router.post("/read-file")
async def read_code_file(request: dict):
    """
    读取代码文件

    Args:
        request: {
            "project_id": str,
            "file_path": str
        }

    Returns:
        文件内容和元数据
    """
    project_id = request.get("project_id")
    file_path = request.get("file_path")

    if not project_id or not file_path:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="项目ID和文件路径不能为空"
        )

    try:
        # 构建完整路径
        full_path = Path("projects") / project_id / file_path

        # 安全检查：防止路径遍历
        if not str(full_path).startswith(str(Path("projects") / project_id)):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="无效的文件路径"
            )

        if not full_path.exists():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="文件不存在"
            )

        # 读取文件
        with open(full_path, 'r', encoding='utf-8') as f:
            content = f.read()

        # 获取文件信息
        file_info = {
            "name": full_path.name,
            "path": str(file_path),
            "extension": full_path.suffix,
            "size": full_path.stat().st_size,
            "modified": full_path.stat().st_mtime
        }

        # 推断语言
        language = _infer_language(file_info["extension"])

        return {
            "status": "success",
            "content": content,
            "file_info": file_info,
            "language": language
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"[代码编辑器] 读取文件失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"读取文件失败: {str(e)}"
        )


@router.post("/write-file")
async def write_code_file(request: dict):
    """
    写入代码文件

    Args:
        request: {
            "project_id": str,
            "file_path": str,
            "content": str,
            "create_backup": bool (可选）
        }

    Returns:
        操作结果
    """
    project_id = request.get("project_id")
    file_path = request.get("file_path")
    content = request.get("content", "")
    create_backup = request.get("create_backup", False)

    if not project_id or not file_path:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="项目ID和文件路径不能为空"
        )

    try:
        # 构建完整路径
        full_path = Path("projects") / project_id / file_path

        # 安全检查：防止路径遍历
        if not str(full_path).startswith(str(Path("projects") / project_id)):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="无效的文件路径"
            )

        # 创建备份
        if create_backup and full_path.exists():
            backup_path = Path(f"{full_path}.backup")
            import shutil
            shutil.copy2(full_path, backup_path)
            logger.info(f"[代码编辑器] 创建备份: {backup_path}")

        # 创建目录（如果不存在）
        full_path.parent.mkdir(parents=True, exist_ok=True)

        # 写入文件
        with open(full_path, 'w', encoding='utf-8') as f:
            f.write(content)

        logger.info(f"[代码编辑器] 写入文件: {full_path}")

        return {
            "status": "success",
            "message": "文件保存成功",
            "file_path": str(file_path)
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"[代码编辑器] 写入文件失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"写入文件失败: {str(e)}"
        )


@router.get("/list-files/{project_id}")
async def list_project_files(project_id: str, path: str = ""):
    """
    列出项目文件

    Args:
        project_id: 项目ID
        path: 相对路径（可选）

    Returns:
        文件和目录列表
    """
    try:
        # 构建完整路径
        base_path = Path("projects") / project_id
        full_path = base_path / path if path else base_path

        # 安全检查
        if not str(full_path).startswith(str(base_path)):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="无效的路径"
            )

        if not full_path.exists():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="路径不存在"
            )

        # 获取文件列表
        files = []
        directories = []

        for item in full_path.iterdir():
            relative_path = item.relative_to(base_path)

            if item.is_dir():
                directories.append({
                    "name": item.name,
                    "path": str(relative_path),
                    "type": "directory"
                })
            elif item.is_file():
                files.append({
                    "name": item.name,
                    "path": str(relative_path),
                    "type": "file",
                    "extension": item.suffix,
                    "size": item.stat().st_size,
                    "language": _infer_language(item.suffix)
                })

        return {
            "status": "success",
            "files": sorted(files, key=lambda x: x["name"]),
            "directories": sorted(directories, key=lambda x: x["name"]),
            "current_path": path
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"[代码编辑器] 列出文件失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"列出文件失败: {str(e)}"
        )


# ========== 辅助函数 ==========

def _infer_language(extension: str) -> str:
    """根据文件扩展名推断语言"""
    language_map = {
        ".py": "python",
        ".js": "javascript",
        ".jsx": "javascript",
        ".ts": "typescript",
        ".tsx": "typescript",
        ".java": "java",
        ".go": "go",
        ".rs": "rust",
        ".cpp": "cpp",
        ".cc": "cpp",
        ".h": "cpp",
        ".hpp": "cpp",
        ".c": "c",
        ".cs": "csharp",
        ".php": "php",
        ".rb": "ruby",
        ".html": "html",
        ".htm": "html",
        ".css": "css",
        ".scss": "css",
        ".sass": "css",
        ".less": "css",
        ".json": "json",
        ".yaml": "yaml",
        ".yml": "yaml",
        ".md": "markdown",
        ".sql": "sql",
        ".sh": "bash",
        ".bash": "bash",
        ".xml": "xml",
        ".txt": "text",
        "": "text",
    }

    return language_map.get(extension.lower(), "text")
