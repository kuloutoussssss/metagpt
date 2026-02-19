"""
分段生成管理器
处理长文档的分段生成、缓存和完整性检查
"""

import os
import json
import asyncio
from typing import Dict, List, Optional, Callable, Any
from datetime import datetime
from pathlib import Path

class ChunkedGenerator:
    """分段生成器 - 用于生成长文档"""

    def __init__(self, manager, file_id: str):
        self.manager = manager
        self.file_id = file_id
        self.temp_dir = Path(".cache") / "chunked_generation"
        self.temp_dir.mkdir(parents=True, exist_ok=True)

    def _get_temp_file_path(self, chunk_num: int = None) -> Path:
        """获取临时文件路径"""
        if chunk_num is not None:
            return self.temp_dir / f"{self.file_id}_chunk_{chunk_num}.txt"
        return self.temp_dir / f"{self.file_id}_final.txt"

    def _save_chunk(self, chunk_num: int, content: str):
        """保存分段到临时文件"""
        temp_file = self._get_temp_file_path(chunk_num)
        with open(temp_file, 'w', encoding='utf-8') as f:
            f.write(content)

    def _load_chunk(self, chunk_num: int) -> Optional[str]:
        """从临时文件加载分段"""
        temp_file = self._get_temp_file_path(chunk_num)
        if temp_file.exists():
            with open(temp_file, 'r', encoding='utf-8') as f:
                return f.read()
        return None

    def _save_final_result(self, content: str):
        """保存最终结果"""
        final_file = self._get_temp_file_path()
        with open(final_file, 'w', encoding='utf-8') as f:
            f.write(content)

    def _load_final_result(self) -> Optional[str]:
        """加载最终结果"""
        final_file = self._get_temp_file_path()
        if final_file.exists():
            with open(final_file, 'r', encoding='utf-8') as f:
                return f.read()
        return None

    async def generate_chunked_text(
        self,
        generate_func: Callable,
        prompt: str,
        system_prompt: str,
        max_chunks: int = 5,
        chunk_size: int = 2000,
        overlap: int = 100,
        progress_callback: Optional[Callable] = None
    ) -> str:
        """分段生成长文本

        Args:
            generate_func: 生成函数（如generate_text）
            prompt: 用户提示词
            system_prompt: 系统提示词
            max_chunks: 最大分段数
            chunk_size: 每段目标长度
            overlap: 段落重叠长度
            progress_callback: 进度回调函数 (chunk_num, total_chunks, content)

        Returns:
            完整的生成文本
        """
        # 检查是否已有缓存结果
        cached_result = self._load_final_result()
        if cached_result:
            print(f"[分段生成] 从缓存加载结果: {self.file_id}")
            return cached_result

        chunks = []
        context_so_far = ""

        for chunk_num in range(1, max_chunks + 1):
            # 构建当前段的prompt
            if chunk_num == 1:
                current_prompt = prompt
            else:
                current_prompt = f"""
请继续生成上面的内容。这是上下文摘要：

{context_so_far[-800:]}

请从上面的断点处继续生成，保持内容的连贯性。
如果内容已完整，请在结尾标注'[生成完成]'。
"""

            # 生成当前段
            chunk = await generate_func(current_prompt, system_prompt)

            # 移除标记
            chunk = chunk.replace("[待继续]", "").replace("[生成完成]", "").strip()

            # 保存分段
            self._save_chunk(chunk_num, chunk)
            chunks.append(chunk)

            # 更新上下文
            context_so_far = "\n".join(chunks)
            if overlap > 0:
                context_so_far = context_so_far[-overlap:] if len(context_so_far) > overlap else context_so_far

            # 调用进度回调
            if progress_callback:
                await progress_callback(chunk_num, max_chunks, chunk)

            # 检查是否完成
            if "[生成完成]" in chunk or len(chunk) < 300:
                break

        # 合并所有分段
        full_content = "\n\n".join(chunks)

        # 保存最终结果
        self._save_final_result(full_content)

        # 清理临时分段文件
        for chunk_num in range(1, len(chunks) + 1):
            temp_file = self._get_temp_file_path(chunk_num)
            if temp_file.exists():
                temp_file.unlink()

        return full_content

    async def continue_generation(
        self,
        generate_func: Callable,
        last_content: str,
        system_prompt: str,
        max_additional_chunks: int = 3
    ) -> str:
        """继续生成未完成的文档

        Args:
            generate_func: 生成函数
            last_content: 上次生成的内容
            system_prompt: 系统提示词
            max_additional_chunks: 最多补充多少段

        Returns:
            补充的内容
        """
        chunks = []
        context_so_far = last_content[-1000:]  # 取最后1000字符作为上下文

        for chunk_num in range(1, max_additional_chunks + 1):
            continue_prompt = f"""
以下是一个部分完成的文档，请继续完成：

{context_so_far}

请继续生成，保持与上面内容的连贯性。
如果内容已完整，请在结尾标注'[生成完成]'。
"""

            chunk = await generate_func(continue_prompt, system_prompt)
            chunk = chunk.replace("[待继续]", "").replace("[生成完成]", "").strip()

            chunks.append(chunk)
            context_so_far = chunk[-1000:] if len(chunk) > 1000 else chunk

            if "[生成完成]" in chunk or len(chunk) < 300:
                break

        return "\n\n".join(chunks)

    def clear_cache(self):
        """清除缓存"""
        # 删除最终结果
        final_file = self._get_temp_file_path()
        if final_file.exists():
            final_file.unlink()

        # 删除所有分段
        for chunk_file in self.temp_dir.glob(f"{self.file_id}_chunk_*.txt"):
            chunk_file.unlink()

        print(f"[分段生成] 已清除缓存: {self.file_id}")


class ChunkedGenerationManager:
    """分段生成管理器 - 管理多个分段生成器"""

    def __init__(self):
        self.generators: Dict[str, ChunkedGenerator] = {}
        self.temp_dir = Path(".cache") / "chunked_generation"
        self.temp_dir.mkdir(parents=True, exist_ok=True)

    def get_generator(self, file_id: str) -> ChunkedGenerator:
        """获取或创建分段生成器"""
        if file_id not in self.generators:
            self.generators[file_id] = ChunkedGenerator(self, file_id)
        return self.generators[file_id]

    def clear_all_cache(self):
        """清除所有缓存"""
        for generator in self.generators.values():
            generator.clear_cache()
        print("[分段生成] 已清除所有缓存")

    def clear_old_cache(self, days: int = 7):
        """清除旧缓存（超过指定天数）"""
        from datetime import datetime, timedelta

        cutoff_time = datetime.now() - timedelta(days=days)

        for file_path in self.temp_dir.glob("*_final.txt"):
            file_time = datetime.fromtimestamp(file_path.stat().st_mtime)
            if file_time < cutoff_time:
                # 删除最终结果
                file_path.unlink()

                # 删除对应的分段文件
                base_name = file_path.stem.replace("_final", "")
                for chunk_file in self.temp_dir.glob(f"{base_name}_chunk_*.txt"):
                    chunk_file.unlink()

                print(f"[分段生成] 已清除旧缓存: {file_path.name}")


# 全局实例
_manager_instance: Optional[ChunkedGenerationManager] = None


def get_chunked_manager() -> ChunkedGenerationManager:
    """获取全局分段生成管理器实例"""
    global _manager_instance
    if _manager_instance is None:
        _manager_instance = ChunkedGenerationManager()
    return _manager_instance
