"""
Agent 脚手架工具
快速创建新的 Agent
"""

import os
import shutil
from pathlib import Path
from typing import Optional, Dict, List
import re


class AgentScaffold:
    """Agent 脚手架类"""
    
    AGENT_TEMPLATE = '''"""
{description}
"""

import asyncio
import logging
from typing import Dict, List, Optional, Any
from dataclasses import dataclass

from backend.agents.base_agent import BaseAgent
from backend.agents.agent_workflow import (
    AgentWorkflowManager,
    AgentWorkflowStep,
    DocumentGenerationHelper,
    LearningHelper
)

logger = logging.getLogger(__name__)


@dataclass
class {class_name}Config:
    """{agent_name} 配置"""
    
    name: str = "{agent_name}"
    role: str = "{role}"
    description: str = "{description}"
    llm_model: str = "gpt-4"
    temperature: float = 0.7
    max_tokens: int = 2000
    
    # Agent 特定配置
    {extra_config}


class {class_name}Agent(BaseAgent):
    """
    {description}
    
    功能:
    {functions}
    
    工作流:
    {workflows}
    """
    
    def __init__(
        self,
        agent_id: str,
        project_id: str,
        config: Optional[Dict] = None,
        **kwargs
    ):
        super().__init__(
            agent_id=agent_id,
            project_id=project_id,
            config=config or {{}},
            **kwargs
        )
        
        # 加载配置
        self.agent_config = {class_name}Config(**self.config)
        
        # 初始化工作流管理器
        self.workflow_manager = AgentWorkflowManager()
        self.doc_helper = DocumentGenerationHelper()
        self.learning_helper = LearningHelper()
        
        logger.info(f"{{self.agent_config.name}} agent initialized: {{self.agent_id}}")
    
    async def analyze_task(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """
        分析任务
        
        Args:
            task: 任务字典
            
        Returns:
            分析结果
        """
        self.log_state("analyzing", {{"task_id": task.get("id")}})
        
        try:
            # 构建分析提示
            prompt = self._build_analysis_prompt(task)
            
            # 调用 LLM
            response = await self.call_llm(prompt)
            analysis = self._parse_analysis_response(response)
            
            # 记录学习
            await self.learning_helper.record_experience({{
                "task_type": task.get("type"),
                "analysis": analysis,
                "success": True
            }})
            
            self.log_state("idle")
            return analysis
            
        except Exception as e:
            logger.error(f"Task analysis failed: {{e}}")
            self.log_state("error")
            raise
    
    async def execute_task(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """
        执行任务
        
        Args:
            task: 任务字典
            
        Returns:
            执行结果
        """
        self.log_state("working", {{"task_id": task.get("id")}})
        
        try:
            # 定义工作流
            steps = self._build_workflow(task)
            
            # 执行工作流
            results = await self.workflow_manager.execute_workflow(steps)
            
            self.log_state("idle")
            return results
            
        except Exception as e:
            logger.error(f"Task execution failed: {{e}}")
            self.log_state("error")
            raise
    
    async def generate_document(
        self,
        doc_type: str,
        context: Dict[str, Any] = None
    ) -> str:
        """
        生成文档
        
        Args:
            doc_type: 文档类型
            context: 上下文信息
            
        Returns:
            文档内容
        """
        self.log_state("generating_document", {{"doc_type": doc_type}})
        
        try:
            prompt = self._build_document_prompt(doc_type, context)
            response = await self.call_llm(prompt)
            
            doc_content = self.doc_helper.generate_document(
                doc_type=doc_type,
                content=response.get("content", ""),
                use_cache=True
            )
            
            self.log_state("idle")
            return doc_content
            
        except Exception as e:
            logger.error(f"Document generation failed: {{e}}")
            self.log_state("error")
            raise
    
    def _build_analysis_prompt(self, task: Dict[str, Any]) -> str:
        """构建分析提示"""
        return f"""作为 {self.agent_config.role}，请分析以下任务：

任务描述: {{task.get('description', '')}}
任务类型: {{task.get('type', 'general')}}
优先级: {{task.get('priority', 'normal')}}

请提供:
1. 任务理解和拆解
2. 需要的资源
3. 预估工作量
4. 潜在风险
5. 建议的执行步骤
"""
    
    def _build_document_prompt(
        self,
        doc_type: str,
        context: Dict[str, Any]
    ) -> str:
        """构建文档生成提示"""
        return f"""请生成一份 {doc_type} 文档:

上下文信息:
{{context}}

请确保文档:
1. 结构清晰
2. 内容完整
3. 易于理解
"""
    
    def _parse_analysis_response(self, response: Dict[str, Any]) -> Dict[str, Any]:
        """解析分析响应"""
        content = response.get("content", "")
        # 这里添加自定义解析逻辑
        return {{
            "raw_response": content,
            "summary": "Analysis completed"
        }}
    
    def _build_workflow(self, task: Dict[str, Any]) -> List[AgentWorkflowStep]:
        """构建工作流步骤"""
        steps = [
            AgentWorkflowStep(
                name="analyze",
                execute=lambda: self.analyze_task(task)
            ),
            AgentWorkflowStep(
                name="execute",
                execute=lambda: self._execute_core(task)
            ),
            AgentWorkflowStep(
                name="review",
                execute=lambda: self._review_result(task)
            ),
        ]
        return steps
    
    async def _execute_core(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """执行核心逻辑"""
        # 添加自定义执行逻辑
        return {{"status": "completed"}}
    
    async def _review_result(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """审查结果"""
        # 添加自定义审查逻辑
        return {{"review": "passed"}}
    
    def log_state(self, state: str, data: Dict = None) -> None:
        """记录状态变更"""
        from backend.websocket.connection import connection_manager
        
        if self.websocket_manager:
            asyncio.create_task(
                self.websocket_manager.broadcast({{
                    "type": "agent_state_update",
                    "agent_id": self.agent_id,
                    "state": state,
                    "data": data or {{}}
                }})
            )
'''

    TEST_TEMPLATE = '''"""
{class_name}Agent 单元测试
"""

import pytest
from unittest.mock import Mock, AsyncMock, patch

from backend.agents.{agent_file} import {class_name}Agent, {class_name}Config


class Test{class_name}Agent:
    """测试 {class_name}Agent"""
    
    @pytest.mark.asyncio
    async def test_agent_initialization(self):
        """测试 Agent 初始化"""
        agent = {class_name}Agent(
            agent_id="test-{agent_file}",
            project_id="test-project"
        )
        
        assert agent.agent_id == "test-{agent_file}"
        assert agent.project_id == "test-project"
    
    @pytest.mark.asyncio
    async def test_analyze_task(self, mock_llm_response):
        """测试任务分析"""
        agent = {class_name}Agent(
            agent_id="test-{agent_file}",
            project_id="test-project"
        )
        
        task = {{
            "id": "task-1",
            "description": "Test task",
            "type": "general"
        }}
        
        with patch('backend.agents.{agent_file}.call_llm', return_value=mock_llm_response):
            result = await agent.analyze_task(task)
            assert result is not None
    
    @pytest.mark.asyncio
    async def test_generate_document(self, mock_llm_response):
        """测试文档生成"""
        agent = {class_name}Agent(
            agent_id="test-{agent_file}",
            project_id="test-project"
        )
        
        with patch('backend.agents.{agent_file}.call_llm', return_value=mock_llm_response):
            doc = await agent.generate_document("requirement", {{"project_id": "test"}})
            assert doc is not None
'''

    def __init__(self, agents_dir: str = "backend/agents"):
        self.agents_dir = Path(agents_dir)
    
    def create_agent(
        self,
        agent_name: str,
        description: str,
        role: str = "developer",
        extra_config: str = None,
        functions: List[str] = None,
        workflows: List[str] = None,
        create_test: bool = True
    ) -> None:
        """
        创建新的 Agent
        
        Args:
            agent_name: Agent 名称（snake_case）
            description: Agent 描述
            role: Agent 角色
            extra_config: 额外配置代码
            functions: 功能列表
            workflows: 工作流列表
            create_test: 是否创建测试文件
        """
        # 验证名称格式
        if not self._is_valid_name(agent_name):
            raise ValueError("Agent name must be snake_case (e.g., 'code_reviewer')")
        
        # 生成类名
        class_name = self._to_camel_case(agent_name)
        
        # 准备模板变量
        template_vars = {
            "agent_name": agent_name,
            "agent_file": f"{agent_name}_agent",
            "class_name": class_name,
            "description": description,
            "role": role,
            "extra_config": extra_config or "# Add agent-specific config here",
            "functions": "\n    ".join(f"- {f}" for f in functions or ["Task execution"]),
            "workflows": "\n    ".join(f"- {w}" for w in workflows or ["Analyze -> Execute -> Review"])
        }
        
        # 创建 Agent 文件
        agent_file = self.agents_dir / f"{agent_name}_agent.py"
        self._write_file_from_template(
            agent_file,
            self.AGENT_TEMPLATE,
            template_vars
        )
        
        # 创建测试文件
        if create_test:
            test_file = Path("tests/test_unit") / f"test_{agent_name}_agent.py"
            test_file.parent.mkdir(parents=True, exist_ok=True)
            self._write_file_from_template(
                test_file,
                self.TEST_TEMPLATE,
                template_vars
            )
        
        print(f"✓ Created agent: {agent_file}")
        if create_test:
            print(f"✓ Created test: {test_file}")
    
    def _is_valid_name(self, name: str) -> bool:
        """验证名称格式"""
        return bool(re.match(r'^[a-z][a-z0-9_]*$', name))
    
    def _to_camel_case(self, snake_str: str) -> str:
        """转换为 CamelCase"""
        components = snake_str.split('_')
        return ''.join(x.title() for x in components)
    
    def _write_file_from_template(
        self,
        file_path: Path,
        template: str,
        variables: Dict[str, Any]
    ) -> None:
        """从模板写入文件"""
        content = template.format(**variables)
        
        if file_path.exists():
            raise FileExistsError(f"File already exists: {file_path}")
        
        file_path.parent.mkdir(parents=True, exist_ok=True)
        file_path.write_text(content, encoding='utf-8')
    
    def list_agents(self) -> List[str]:
        """列出所有 Agent"""
        agents = []
        for file in self.agents_dir.glob("*_agent.py"):
            name = file.stem.replace("_agent", "")
            agents.append(name)
        return sorted(agents)


def create_agent_cli():
    """命令行接口"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Agent 脚手架工具")
    parser.add_argument("name", help="Agent 名称 (snake_case)")
    parser.add_argument("--description", "-d", required=True, help="Agent 描述")
    parser.add_argument("--role", "-r", default="developer", help="Agent 角色")
    parser.add_argument("--no-test", action="store_true", help="不创建测试文件")
    parser.add_argument("--list", "-l", action="store_true", help="列出所有 Agent")
    
    args = parser.parse_args()
    
    scaffold = AgentScaffold()
    
    if args.list:
        agents = scaffold.list_agents()
        print("Available agents:")
        for agent in agents:
            print(f"  - {agent}")
    else:
        scaffold.create_agent(
            agent_name=args.name,
            description=args.description,
            role=args.role,
            create_test=not args.no_test
        )


if __name__ == "__main__":
    create_agent_cli()
